import time
import signal
import traceback
import logging

#from threading import Thread
import queue
#import threading

from multiprocessing import Process

from . import constants
from .worker_init import configure_worker_logging

from .devices import generic as indi_allsky_gpios
from .devices import dew_heaters
from .devices import fans
from .devices import shutters as indi_allsky_shutters
from .devices import sensors as indi_allsky_sensors
from .devices.exceptions import SensorException
from .devices.exceptions import SensorReadException
from .devices.exceptions import DeviceControlException

logger = logging.getLogger('indi_allsky')


def _map_sensor_readings(sensor, sensor_data, values):
    """Write sensor readings while the caller holds the shared values lock."""
    if sensor_data.get('dew_point') is not None:
        values[constants.SENSOR_USER_DEW_POINT] = float(sensor_data['dew_point'])

    if sensor_data.get('frost_point') is not None:
        values[constants.SENSOR_USER_FROST_POINT] = float(sensor_data['frost_point'])

    if sensor_data.get('heat_index') is not None:
        values[constants.SENSOR_USER_HEAT_INDEX] = float(sensor_data['heat_index'])

    if sensor_data.get('wind_degrees') is not None:
        values[constants.SENSOR_USER_WIND_DIR] = float(sensor_data['wind_degrees'])

    if sensor_data.get('sqm_mag') is not None:
        values[constants.SENSOR_USER_SENSOR_SQM_MAG] = float(sensor_data['sqm_mag'])

    if sensor_data.get('rain') is not None:
        values[constants.SENSOR_USER_RAIN] = float(sensor_data['rain'])

    for i, v in enumerate(sensor_data['data']):
        if v is None:
            values[sensor.slot + i] = float('nan')
        else:
            try:
                values[sensor.slot + i] = float(v)
            except (TypeError, ValueError):
                values[sensor.slot + i] = float('nan')


def _safe_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_fan_config(fan_cfg):
    """Return a fan config dictionary with defaults and normalized types."""
    cfg = fan_cfg if isinstance(fan_cfg, dict) else {}
    return {
        'CLASSNAME': str(cfg.get('CLASSNAME') or ''),
        'ENABLE_NIGHT': bool(cfg.get('ENABLE_NIGHT', False)),
        'I2C_ADDRESS': str(cfg.get('I2C_ADDRESS') or '0x11'),
        'PIN_1': str(cfg.get('PIN_1') or 'D13'),
        'INVERT_OUTPUT': bool(cfg.get('INVERT_OUTPUT', False)),
        'LEVEL_DEF': _safe_int(cfg.get('LEVEL_DEF'), 0),
        'THOLD_ENABLE': bool(cfg.get('THOLD_ENABLE', False)),
        'TARGET': _safe_float(cfg.get('TARGET'), 30.0),
        'TEMP_USER_VAR_SLOT': str(cfg.get('TEMP_USER_VAR_SLOT') or 'sensor_user_10'),
        'LEVEL_LOW': _safe_int(cfg.get('LEVEL_LOW'), 33),
        'LEVEL_MED': _safe_int(cfg.get('LEVEL_MED'), 66),
        'LEVEL_HIGH': _safe_int(cfg.get('LEVEL_HIGH'), 100),
        'THOLD_DIFF_LOW': _safe_int(cfg.get('THOLD_DIFF_LOW'), -10),
        'THOLD_DIFF_MED': _safe_int(cfg.get('THOLD_DIFF_MED'), -5),
        'THOLD_DIFF_HIGH': _safe_int(cfg.get('THOLD_DIFF_HIGH'), 0),
        'HOLD_SECONDS': _safe_int(cfg.get('HOLD_SECONDS'), 0),
        'PWM_FREQUENCY': _safe_int(cfg.get('PWM_FREQUENCY'), 500),
    }


def get_fan_configs(config):
    """Return all configured fans (primary FAN plus any additional FANS entries)."""
    fan_configs = []
    if 'FAN' in config and isinstance(config['FAN'], dict):
        fan_configs.append(config['FAN'])

    extra_fans = config.get('FANS')
    if isinstance(extra_fans, list):
        for entry in extra_fans:
            if isinstance(entry, dict):
                fan_configs.append(entry)

    if not fan_configs:
        fan_configs.append({})

    return fan_configs


def _record_sensor_read_times(read_times, sensor, read_count):
    # Caller must hold the sensor values lock.
    if read_times is None:
        return

    read_time = time.monotonic()
    for offset in range(sensor.METADATA['count']):
        index = sensor.slot + offset
        if 0 <= index < len(read_times):
            read_times[index] = read_time if offset < read_count else 0.0

### lgpio module appears to not be thread safe when using with multiprocessing

class SensorWorker(Process):
    def __init__(
        self,
        idx,
        config,
        sensor_q,
        error_q,
        sensors_temp_av,
        sensors_user_av,
        night_av,
        astro_av,
        sensors_user_read_time_av=None,
    ):
        super(SensorWorker, self).__init__()

        self.name = 'Sensor-{0:d}'.format(idx)

        self.config = config
        self.sensor_q = sensor_q
        self.error_q = error_q

        self.sensors_temp_av = sensors_temp_av
        self.sensors_user_av = sensors_user_av
        self.sensors_user_read_time_av = sensors_user_read_time_av
        self.astro_av = astro_av
        self.night_av = night_av
        self.night = None  # None forces day/night change at startup

        self.gpio = None
        self.dew_heater = None
        self.fans = []
        self.shutter = None
        self._shutter_enabled = False
        self._shutter_rain_last_ts = 0
        self._last_shutter_state = None
        self.sensors = [None, None, None, None, None, None]

        self.next_run = time.time()  # run immediately
        self.next_run_offset = 15

        # dew heater
        self.dh_temp_slot = self.config.get('DEW_HEATER', {}).get('TEMP_USER_VAR_SLOT', 'sensor_user_10')
        self.dh_dewpoint_slot = self.config.get('DEW_HEATER', {}).get('DEWPOINT_USER_VAR_SLOT', 'sensor_user_2')
        self.dh_hold_seconds = self.config.get('DEW_HEATER', {}).get('HOLD_SECONDS', 0)
        self.dh_last_change_time = 0

        self.dh_level_default = self.config.get('DEW_HEATER', {}).get('LEVEL_DEF', 0)
        self.dh_level_low = self.config.get('DEW_HEATER', {}).get('LEVEL_LOW', 33)
        self.dh_level_med = self.config.get('DEW_HEATER', {}).get('LEVEL_MED', 66)
        self.dh_level_high = self.config.get('DEW_HEATER', {}).get('LEVEL_HIGH', 100)

        self.dh_thold_diff_low = self.config.get('DEW_HEATER', {}).get('THOLD_DIFF_LOW', 15)
        self.dh_thold_diff_med = self.config.get('DEW_HEATER', {}).get('THOLD_DIFF_MED', 10)
        self.dh_thold_diff_high = self.config.get('DEW_HEATER', {}).get('THOLD_DIFF_HIGH', 5)


        # fan configs are loaded into self.fans by init_fans()
        self.fan_configs = [normalize_fan_config(cfg) for cfg in get_fan_configs(self.config)]

        self._shutdown = False
        #self._stopper = threading.Event()


    #def stop(self):
    #    self._stopper.set()


    #def stopped(self):
    #    return self._stopper.is_set()


    def sighup_handler_worker(self, signum, frame):
        logger.warning('Caught HUP signal')

        # set flag for program to stop processes
        self._shutdown = True


    def sigterm_handler_worker(self, signum, frame):
        logger.warning('Caught TERM signal')

        # set flag for program to stop processes
        self._shutdown = True


    def sigint_handler_worker(self, signum, frame):
        logger.warning('Caught INT signal')

        # set flag for program to stop processes
        self._shutdown = True


    def run(self):
        configure_worker_logging()

        # setup signal handling after detaching from the main process
        signal.signal(signal.SIGHUP, self.sighup_handler_worker)
        signal.signal(signal.SIGTERM, self.sigterm_handler_worker)
        signal.signal(signal.SIGINT, self.sigint_handler_worker)
        #signal.signal(signal.SIGALRM, self.sigalarm_handler_worker)

        from .otel import init_otel
        init_otel(service_name='indi-allsky', component='sensor-worker', loggers=[logger])


        ### use this as a method to log uncaught exceptions
        try:
            self.saferun()
        except Exception as e:
            tb = traceback.format_exc()
            self.error_q.put((str(e), tb))
            raise e


    def saferun(self):
        #raise Exception('Test exception handling in worker')

        self.init_sensors()  # sensors before dew heater and fan
        self.update_sensors()

        self.init_gpio()
        self.init_dew_heater()
        self.init_fans()
        self.init_shutter()


        while True:
            time.sleep(3)

            try:
                s_dict = self.sensor_q.get(False)

                if s_dict.get('stop'):
                    self._shutdown = True
                else:
                    logger.error('Unknown action: %s', str(s_dict))

            except queue.Empty:
                pass


            if self._shutdown:
                logger.warning('Goodbye')

                # deinit devices
                self.gpio.deinit()
                for fan_entry in self.fans:
                    try:
                        fan_entry['device'].deinit()
                    except Exception as e:
                        logger.error('Error deinitializing fan %d: %s', fan_entry['index'] + 1, str(e))
                self.dew_heater.deinit()
                if self.shutter is not None:
                    self.shutter.deinit()

                for sensor in self.sensors:
                    sensor.deinit()

                return


            now = time.time()
            if not now >= self.next_run:
                continue


            # set next run
            self.next_run = now + self.next_run_offset

            #############################
            ### do interesting stuff here
            #############################


            if self.night != bool(self.night_av[constants.NIGHT_NIGHT]):
                self.night = bool(self.night_av[constants.NIGHT_NIGHT])
                self.night_day_change()


            self.update_sensors()


            if self.sensors_user_av[constants.SENSOR_USER_DEW_POINT]:
                logger.info(
                    'Dew Point: %0.1f, Frost Point: %0.1f, Heat Index: %0.1f',
                    self.sensors_user_av[constants.SENSOR_USER_DEW_POINT],
                    self.sensors_user_av[constants.SENSOR_USER_FROST_POINT],
                    self.sensors_user_av[constants.SENSOR_USER_HEAT_INDEX],
                )


            if self.sensors_user_av[constants.SENSOR_USER_SENSOR_SQM_MAG]:
                logger.info('Sensor SQM Magnitude: %0.5f', self.sensors_user_av[constants.SENSOR_USER_SENSOR_SQM_MAG])


            self.check_dew_heater_thresholds()
            self.check_fan_thresholds()
            self.check_shutter_policy()


    def night_day_change(self):
        logger.warning('Day/Night change')

        # changing modes here
        if self.night:
            ### night

            # gpio
            self.set_gpio(1)


            # dew heater
            if not self.dew_heater.state:
                self.set_dew_heater(self.dh_level_default, force=True)


            # fan
            for fan_entry in self.fans:
                if fan_entry['config'].get('ENABLE_NIGHT'):
                    if not fan_entry['device'].state:
                        self.set_fan(fan_entry, fan_entry['level_default'], force=True)
                else:
                    self.set_fan(fan_entry, 0)

        else:
            ### day

            # gpio
            self.set_gpio(0)


            # dew heater
            if self.config.get('DEW_HEATER', {}).get('ENABLE_DAY'):
                if not self.dew_heater.state:
                    self.set_dew_heater(self.dh_level_default, force=True)
            else:
                self.set_dew_heater(0)


            # fan
            for fan_entry in self.fans:
                if not fan_entry['device'].state:
                    self.set_fan(fan_entry, fan_entry['level_default'], force=True)


    def init_gpio(self):
        a_gpio__classname = self.config.get('GENERIC_GPIO', {}).get('A_CLASSNAME')
        if a_gpio__classname:
            a_gpio_class = getattr(indi_allsky_gpios, a_gpio__classname)

            a_gpio_i2c_address = self.config.get('GENERIC_GPIO', {}).get('A_I2C_ADDRESS', '0x12')
            a_gpio_pin_1 = self.config.get('GENERIC_GPIO', {}).get('A_PIN_1', 'notdefined')
            a_gpio_invert_output = self.config.get('GENERIC_GPIO', {}).get('A_INVERT_OUTPUT', False)

            try:
                self.gpio = a_gpio_class(
                    self.config,
                    i2c_address=a_gpio_i2c_address,
                    pin_1_name=a_gpio_pin_1,
                    invert_output=a_gpio_invert_output,
                )
            except (OSError, ValueError) as e:
                logger.error('Error initializing gpio controller: %s', str(e))
                self.gpio = indi_allsky_gpios.gpio_simulator(self.config)
            except DeviceControlException as e:
                logger.error('Error initializing gpio controller: %s', str(e))
                self.gpio = indi_allsky_gpios.gpio_simulator(self.config)

        else:
            self.gpio = indi_allsky_gpios.gpio_simulator(self.config)


        # set initial state
        self.gpio.state = 0


    def init_shutter(self):
        shutter_cfg = self.config.get('SHUTTER', {})
        shutter_classname = shutter_cfg.get('CLASSNAME')
        if shutter_classname:
            shutter_class = getattr(indi_allsky_shutters, shutter_classname)
            try:
                self.shutter = shutter_class(
                    self.config,
                    pin_open=shutter_cfg.get('PIN_OPEN', 'D5'),
                    pin_close=shutter_cfg.get('PIN_CLOSE', 'D6'),
                    pin_limit_open=shutter_cfg.get('PIN_LIMIT_OPEN', ''),
                    pin_limit_close=shutter_cfg.get('PIN_LIMIT_CLOSE', ''),
                    open_seconds=shutter_cfg.get('OPEN_SECONDS', 5.0),
                    close_seconds=shutter_cfg.get('CLOSE_SECONDS', 5.0),
                    deadtime_seconds=shutter_cfg.get('DEADTIME_SECONDS', 0.25),
                    open_duty=shutter_cfg.get('OPEN_DUTY', 2.5),
                    close_duty=shutter_cfg.get('CLOSE_DUTY', 12.5),
                    invert_output=shutter_cfg.get('INVERT_OUTPUT', False),
                    i2c_address=shutter_cfg.get('I2C_ADDRESS', '0x60'),
                    motor_channel=shutter_cfg.get('MOTOR_CHANNEL', 'motor1'),
                    motor_throttle=shutter_cfg.get('MOTOR_THROTTLE', 1.0),
                    mqtt_topic=shutter_cfg.get('MQTT_TOPIC', 'indi-allsky/shutter/set'),
                    mqtt_open_payload=shutter_cfg.get('MQTT_OPEN_PAYLOAD', 'OPEN'),
                    mqtt_close_payload=shutter_cfg.get('MQTT_CLOSE_PAYLOAD', 'CLOSE'),
                    script_path=shutter_cfg.get('SCRIPT_PATH', ''),
                )
                self._shutter_enabled = True
            except (OSError, ValueError, DeviceControlException) as e:
                logger.error('Error initializing shutter controller: %s', str(e))
                self.shutter = indi_allsky_shutters.shutter_simulator(self.config)
                self._shutter_enabled = False
        else:
            self.shutter = indi_allsky_shutters.shutter_simulator(self.config)
            self._shutter_enabled = False


    def _evaluate_shutter_target(self, mode='auto', now=None):
        shutter_cfg = self.config.get('SHUTTER', {})
        if mode == 'open':
            return 'open'
        if mode == 'closed':
            return 'closed'

        now_ts = time.time() if now is None else now
        if shutter_cfg.get('CLOSE_ON_RAIN', False):
            rain_val = float(self.sensors_user_av[constants.SENSOR_USER_RAIN])
            if rain_val > 0:
                self._shutter_rain_last_ts = now_ts
                return 'closed'
            hold_secs = float(shutter_cfg.get('RAIN_DRY_HOLD_SECONDS', 600))
            if self._shutter_rain_last_ts and (now_ts - self._shutter_rain_last_ts) < hold_secs:
                return 'closed'

        sun_alt = float(self.astro_av[constants.ASTRO_SUN_ALT])
        sun_threshold = float(shutter_cfg.get('SUN_ALT_THRESHOLD', -1.0))
        return 'open' if sun_alt <= sun_threshold else 'closed'


    def check_shutter_policy(self):
        if not self._shutter_enabled or self.shutter is None:
            return

        current_state = str(self.shutter.state)
        mode = 'auto'
        m_db = None
        app_ctx = None

        try:
            from .flask import create_app
            from .flask.miscDb import miscDb
            app = create_app()
            ctx = app.app_context()
            ctx.push()
            app_ctx = ctx
            m_db = miscDb(self.config)
            if current_state != self._last_shutter_state:
                m_db.setState('SHUTTER_STATE', current_state)
                self._last_shutter_state = current_state
            mode = str(m_db.getState('SHUTTER_MODE', default='auto')).lower()
        except Exception as e:
            logger.error('Shutter DB read/sync exception: %s', str(e))
            mode = 'auto'

        try:
            if current_state == self.shutter.STATE_MOVING:
                return

            target = self._evaluate_shutter_target(mode=mode)
            if current_state != target:
                if target == 'open':
                    self.shutter.open()
                else:
                    self.shutter.close()

                new_state = str(self.shutter.state)
                if m_db is not None:
                    try:
                        m_db.setState('SHUTTER_STATE', new_state)
                        self._last_shutter_state = new_state
                    except Exception as e:
                        logger.error('Shutter DB write exception: %s', str(e))
        finally:
            if app_ctx is not None:
                app_ctx.pop()


    def set_gpio(self, new_state):
        if self.gpio.state != new_state:
            try:
                self.gpio.state = new_state
            except DeviceControlException as e:
                logger.error('GPIO exception: %s', str(e))
                return
            except OSError as e:
                logger.error('GPIO OSError: %s', str(e))
                return
            except IOError as e:
                logger.error('GPIO IOError: %s', str(e))
                return


    def init_dew_heater(self):
        dew_heater_classname = self.config.get('DEW_HEATER', {}).get('CLASSNAME')
        if dew_heater_classname:
            dh_class = getattr(dew_heaters, dew_heater_classname)

            dh_i2c_address = self.config.get('DEW_HEATER', {}).get('I2C_ADDRESS', '0x10')
            dh_pin_1 = self.config.get('DEW_HEATER', {}).get('PIN_1', 'notdefined')
            dh_invert_output = self.config.get('DEW_HEATER', {}).get('INVERT_OUTPUT', False)
            dh_pwm_frequency = self.config.get('DEW_HEATER', {}).get('PWM_FREQUENCY', 500)

            try:
                self.dew_heater = dh_class(
                    self.config,
                    i2c_address=dh_i2c_address,
                    pin_1_name=dh_pin_1,
                    invert_output=dh_invert_output,
                    pwm_frequency=dh_pwm_frequency,
                )
            except (OSError, ValueError) as e:
                logger.error('Error initializing dew heater controller: %s', str(e))
                self.dew_heater = dew_heaters.dew_heater_simulator(self.config)
            except DeviceControlException as e:
                logger.error('Error initializing dew heater controller: %s', str(e))
                self.dew_heater = dew_heaters.dew_heater_simulator(self.config)

        else:
            self.dew_heater = dew_heaters.dew_heater_simulator(self.config)


        # set initial state
        self.dew_heater.state = 0


    def set_dew_heater(self, new_state, force=False):
        if self.dew_heater.state != new_state:
            now_time = time.time()

            if not force:
                if self.dh_last_change_time > (now_time - self.dh_hold_seconds):
                    logger.info('Dew Heater will hold for an additional %ds', int(self.dh_last_change_time - (now_time - self.dh_hold_seconds)))
                    return


            try:
                self.dew_heater.state = new_state
            except DeviceControlException as e:
                logger.error('Dew heater exception: %s', str(e))
                return
            except OSError as e:
                logger.error('Dew heater OSError: %s', str(e))
                return
            except IOError as e:
                logger.error('Dew heater IOError: %s', str(e))
                return


            self.dh_last_change_time = now_time

            with self.sensors_user_av.get_lock():
                self.sensors_user_av[constants.SENSOR_USER_DEW_HEATER_LEVEL] = float(self.dew_heater.state)


    def init_fans(self):
        self.fans = []

        for idx, fan_cfg in enumerate(self.fan_configs):
            fan_classname = fan_cfg.get('CLASSNAME')
            if fan_classname:
                fan_i2c_address = fan_cfg.get('I2C_ADDRESS', '0x11')
                fan_pin_1 = fan_cfg.get('PIN_1', 'notdefined')
                fan_invert_output = fan_cfg.get('INVERT_OUTPUT', False)
                fan_pwm_frequency = fan_cfg.get('PWM_FREQUENCY', 500)

                try:
                    fan_class = getattr(fans, fan_classname)
                    fan_device = fan_class(
                        self.config,
                        i2c_address=fan_i2c_address,
                        pin_1_name=fan_pin_1,
                        invert_output=fan_invert_output,
                        pwm_frequency=fan_pwm_frequency,
                    )
                except (AttributeError, OSError, ValueError) as e:
                    logger.error('Error initializing fan %d controller: %s', idx + 1, str(e))
                    fan_device = fans.fan_simulator(self.config)
                except DeviceControlException as e:
                    logger.error('Error initializing fan %d controller: %s', idx + 1, str(e))
                    fan_device = fans.fan_simulator(self.config)
            else:
                fan_device = fans.fan_simulator(self.config)

            # set initial state
            fan_device.state = 0

            self.fans.append({
                'index': idx,
                'config': fan_cfg,
                'device': fan_device,
                'target': float(fan_cfg.get('TARGET', 30.0)),
                'temp_slot': fan_cfg.get('TEMP_USER_VAR_SLOT', 'sensor_user_10'),
                'hold_seconds': int(fan_cfg.get('HOLD_SECONDS', 0)),
                'last_change_time': 0,
                'level_default': int(fan_cfg.get('LEVEL_DEF', 0)),
                'level_low': int(fan_cfg.get('LEVEL_LOW', 33)),
                'level_med': int(fan_cfg.get('LEVEL_MED', 66)),
                'level_high': int(fan_cfg.get('LEVEL_HIGH', 100)),
                'thold_diff_low': int(fan_cfg.get('THOLD_DIFF_LOW', -10)),
                'thold_diff_med': int(fan_cfg.get('THOLD_DIFF_MED', -5)),
                'thold_diff_high': int(fan_cfg.get('THOLD_DIFF_HIGH', 0)),
            })


    def set_fan(self, fan_entry, new_state, force=False):
        fan_device = fan_entry['device']
        if fan_device.state != new_state:
            now_time = time.time()

            if not force:
                if fan_entry['last_change_time'] > (now_time - fan_entry['hold_seconds']):
                    logger.info('Fan %d will hold for an additional %ds', fan_entry['index'] + 1, int(fan_entry['last_change_time'] - (now_time - fan_entry['hold_seconds'])))
                    return


            try:
                fan_device.state = new_state
            except DeviceControlException as e:
                logger.error('Fan %d exception: %s', fan_entry['index'] + 1, str(e))
                return
            except OSError as e:
                logger.error('Fan %d OSError: %s', fan_entry['index'] + 1, str(e))
                return
            except IOError as e:
                logger.error('Fan %d IOError: %s', fan_entry['index'] + 1, str(e))
                return


            fan_entry['last_change_time'] = now_time

            if fan_entry['index'] == 0:
                with self.sensors_user_av.get_lock():
                    self.sensors_user_av[constants.SENSOR_USER_FAN_LEVEL] = float(fan_device.state)


    def init_sensors(self):
        from .sensor_slots import initialize_sensors

        self.sensors = initialize_sensors(self.config, self.night_av, self.astro_av)


    def update_sensors(self):
        from .otel import get_pipeline_instruments, get_tracer
        tracer = get_tracer('indi_allsky.sensor')
        otel_inst = get_pipeline_instruments()

        # update sensor readings
        with tracer.start_as_current_span('sensor.update'):
            for sensor in self.sensors:
                read_times_recorded = False
                try:
                    sensor_data = sensor.update()

                    with self.sensors_user_av.get_lock():
                        read_count = 0
                        try:
                            if not isinstance(sensor_data.get('wind_speed'), type(None)):
                                self.sensors_user_av[constants.SENSOR_USER_WIND_SPEED] = float(sensor_data['wind_speed'])

                            if sensor_data.get('rain_rate') is not None:
                                self.sensors_user_av[constants.SENSOR_USER_RAIN_RATE] = float(sensor_data['rain_rate'])

                            if sensor_data.get('rain_24h') is not None:
                                self.sensors_user_av[constants.SENSOR_USER_RAIN_24H] = float(sensor_data['rain_24h'])

                            _map_sensor_readings(sensor, {**sensor_data, 'data': []}, self.sensors_user_av)

                            for i, v in enumerate(sensor_data['data']):
                                if v is None:
                                    self.sensors_user_av[sensor.slot + i] = float('nan')
                                else:
                                    try:
                                        val_f = float(v)
                                        self.sensors_user_av[sensor.slot + i] = val_f
                                        otel_inst['sensor_value'].set(
                                            val_f,
                                            {'sensor.name': sensor.__class__.__name__, 'sensor.slot': str(sensor.slot + i)},
                                        )
                                    except (TypeError, ValueError):
                                        self.sensors_user_av[sensor.slot + i] = float('nan')

                            read_count = len(sensor_data['data'])
                        finally:
                            if self.sensors_user_read_time_av is not None:
                                _record_sensor_read_times(self.sensors_user_read_time_av, sensor, read_count)
                                read_times_recorded = True
                except SensorReadException as e:
                    logger.error('SensorReadException: {0:s}'.format(str(e)))
                    with self.sensors_user_av.get_lock():
                        slot_count = sensor.METADATA.get('count', 1)
                        for i in range(slot_count):
                            self.sensors_user_av[sensor.slot + i] = float('nan')
                except OSError as e:
                    logger.error('Sensor OSError: {0:s}'.format(str(e)))
                except IOError as e:
                    logger.error('Sensor IOError: {0:s}'.format(str(e)))
                except IndexError as e:
                    logger.error('Sensor slot error: {0:s}'.format(str(e)))
                except Exception as e:
                    logger.exception('Sensor update exception on %s: %s', getattr(sensor, 'name', 'unknown'), str(e))
                finally:
                    if not read_times_recorded and self.sensors_user_read_time_av is not None:
                        with self.sensors_user_av.get_lock():
                            _record_sensor_read_times(self.sensors_user_read_time_av, sensor, 0)


    def check_dew_heater_thresholds(self):
        # dew heater threshold processing
        if not self.config.get('DEW_HEATER', {}).get('THOLD_ENABLE'):
            return


        if not self.night and not self.config.get('DEW_HEATER', {}).get('ENABLE_DAY'):
            return


        manual_target = self.config.get('DEW_HEATER', {}).get('MANUAL_TARGET', 0.0)
        if manual_target:
            target_val = manual_target
        else:
            if str(self.dh_dewpoint_slot).startswith('sensor_temp'):
                target_val = self.sensors_temp_av[constants.SENSOR_INDEX_MAP[self.dh_dewpoint_slot]]  # dew point
            else:
                target_val = self.sensors_user_av[constants.SENSOR_INDEX_MAP[self.dh_dewpoint_slot]]  # dew point

        if not target_val:
            logger.warning('Dew heater target dew point is 0, possible misconfiguration')


        if str(self.dh_temp_slot).startswith('sensor_temp'):
            current_temp = self.sensors_temp_av[constants.SENSOR_INDEX_MAP[self.dh_temp_slot]]

            if self.config.get('TEMP_DISPLAY') == 'f':
                current_temp = (current_temp * 9.0 / 5.0) + 32
            elif self.config.get('TEMP_DISPLAY') == 'k':
                current_temp = current_temp + 273.15
            else:
                pass
        else:
            current_temp = self.sensors_user_av[constants.SENSOR_INDEX_MAP[self.dh_temp_slot]]


        dh_temp_delta = current_temp - target_val


        if dh_temp_delta <= self.dh_thold_diff_high:
            # set dew heater to high
            self.set_dew_heater(self.dh_level_high)
        elif dh_temp_delta <= self.dh_thold_diff_med:
            # set dew heater to medium
            self.set_dew_heater(self.dh_level_med)
        elif dh_temp_delta <= self.dh_thold_diff_low:
            # set dew heater to low
            self.set_dew_heater(self.dh_level_low)
        else:
            self.set_dew_heater(self.dh_level_default)
            #self.set_dew_heater(0)


        logger.info('Dew Heater threshold current: %0.1f, target: %0.1f, delta: %0.1f (%0.0f%%)', current_temp, target_val, dh_temp_delta, self.dew_heater.state)


    def check_fan_thresholds(self):
        # fan threshold processing
        for fan_entry in self.fans:
            fan_cfg = fan_entry['config']
            if not fan_cfg.get('THOLD_ENABLE'):
                continue

            if self.night and not fan_cfg.get('ENABLE_NIGHT'):
                continue

            temp_slot = fan_entry['temp_slot']
            if str(temp_slot).startswith('sensor_temp'):
                current_temp = self.sensors_temp_av[constants.SENSOR_INDEX_MAP[temp_slot]]

                if self.config.get('TEMP_DISPLAY') == 'f':
                    current_temp = (current_temp * 9.0 / 5.0) + 32
                elif self.config.get('TEMP_DISPLAY') == 'k':
                    current_temp = current_temp + 273.15
            else:
                current_temp = self.sensors_user_av[constants.SENSOR_INDEX_MAP[temp_slot]]

            fan_temp_delta = current_temp - fan_entry['target']

            if fan_temp_delta > fan_entry['thold_diff_high']:
                self.set_fan(fan_entry, fan_entry['level_high'])
            elif fan_temp_delta > fan_entry['thold_diff_med']:
                self.set_fan(fan_entry, fan_entry['level_med'])
            elif fan_temp_delta > fan_entry['thold_diff_low']:
                self.set_fan(fan_entry, fan_entry['level_low'])
            else:
                self.set_fan(fan_entry, fan_entry['level_default'])

            logger.info('Fan %d threshold current: %0.1f, target: %0.1f, delta: %0.1f (%0.0f%%)', fan_entry['index'] + 1, current_temp, fan_entry['target'], fan_temp_delta, fan_entry['device'].state)
