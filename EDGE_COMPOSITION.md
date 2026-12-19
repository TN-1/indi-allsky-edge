## `indi-allsky-edge` Build Composition

This release is an automated bleeding edge distribution aggregating pending pull requests on top of the official upstream repository. It is mainly for testing purposes, and previewing upcoming features. Please do not report issues with this build on aaronwmorris/indi-allsky.

### Base Upstream Reference
* **Repository**: [aaronwmorris/indi-allsky](https://github.com/aaronwmorris/indi-allsky)
* **Branch**: `main`
* **Base Commit**: [`5fd1a046`](https://github.com/aaronwmorris/indi-allsky/commit/5fd1a046c14d8490037dffb2449b30be820bbdd2) – *"Merge pull request #3418 from aaronwmorris/TN-1-patch-3"* (2026-12-19)

### Integrated Pull Requests (71)

| PR | Title | Author | Status |
|:---|:---|:---|:---|
| [#3009](https://github.com/aaronwmorris/indi-allsky/pull/3009) | fix: don't crash charts endpoint when detection mask size doesn't match image | [@DeepakJaggupalli](https://github.com/DeepakJaggupalli) | Clean merge |
| [#3049](https://github.com/aaronwmorris/indi-allsky/pull/3049) | Feature: Adds script to generate screenshots + includes new (not great) screenshots | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3112](https://github.com/aaronwmorris/indi-allsky/pull/3112) | Feature: Dark library builder and dark management in the UI | [@321MathiasS123](https://github.com/321MathiasS123) | Clean merge |
| [#3134](https://github.com/aaronwmorris/indi-allsky/pull/3134) | Feature: Docker Stack Rewrite | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3201](https://github.com/aaronwmorris/indi-allsky/pull/3201) | Support automatic VirtualSky mirroring | [@321MathiasS123](https://github.com/321MathiasS123) | Clean merge |
| [#3225](https://github.com/aaronwmorris/indi-allsky/pull/3225) | Feature: Gallery panorama overlay | [@321MathiasS123](https://github.com/321MathiasS123) | Clean merge |
| [#3231](https://github.com/aaronwmorris/indi-allsky/pull/3231) | Feature: Add Model Context Protocol (MCP) server for AI agent integration | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3243](https://github.com/aaronwmorris/indi-allsky/pull/3243) | WH-SP-WS01 - Cup anemometer wind speed sensor | [@ikeysolomon](https://github.com/ikeysolomon) | Clean merge |
| [#3251](https://github.com/aaronwmorris/indi-allsky/pull/3251) | FC-37 inverse control and help text stay hidden until FC-37 is selected | [@ikeysolomon](https://github.com/ikeysolomon) | Clean merge |
| [#3257](https://github.com/aaronwmorris/indi-allsky/pull/3257) | Feature: Chart tab enhancement, adds overlaid configurable charts | [@ikeysolomon](https://github.com/ikeysolomon) | Clean merge |
| [#3265](https://github.com/aaronwmorris/indi-allsky/pull/3265) | Support sensor devices A-Z with a progressive Add sensor UI | [@ikeysolomon](https://github.com/ikeysolomon) | Resolved via rerere |
| [#3267](https://github.com/aaronwmorris/indi-allsky/pull/3267) | Feature: add incremental Archive sync with availability scheduling to SyncAPI | [@321MathiasS123](https://github.com/321MathiasS123) | Resolved via rerere |
| [#3272](https://github.com/aaronwmorris/indi-allsky/pull/3272) | Send *_complete events once the file is written | [@chrisramsay](https://github.com/chrisramsay) | Clean merge |
| [#3280](https://github.com/aaronwmorris/indi-allsky/pull/3280) | Add setting to disable smoke data checking and reporting | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3283](https://github.com/aaronwmorris/indi-allsky/pull/3283) | Add allsky-map.com integration section and screenshot to README | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3289](https://github.com/aaronwmorris/indi-allsky/pull/3289) | feat(github): add structured issue forms | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3290](https://github.com/aaronwmorris/indi-allsky/pull/3290) | WH-SP-RG - Tipping bucket rain gauge | [@ikeysolomon](https://github.com/ikeysolomon) | Resolved via rerere |
| [#3292](https://github.com/aaronwmorris/indi-allsky/pull/3292) | Bilateral controls and help text stay hidden until Bilateral is selected | [@ikeysolomon](https://github.com/ikeysolomon) | Clean merge |
| [#3298](https://github.com/aaronwmorris/indi-allsky/pull/3298) | Fix: chart resizing at fractional browser zoom | [@321MathiasS123](https://github.com/321MathiasS123) | Clean merge |
| [#3302](https://github.com/aaronwmorris/indi-allsky/pull/3302) | fix(mdns): Harden mDNS hostname's and certificate SAN's | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3305](https://github.com/aaronwmorris/indi-allsky/pull/3305) | Fix: Logging in darks.py | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3316](https://github.com/aaronwmorris/indi-allsky/pull/3316) | fix: respect configured image file type in allsky-map ping | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3317](https://github.com/aaronwmorris/indi-allsky/pull/3317) | fix: prevent SensorWorker crash on missing Ecowitt outdoor data | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3318](https://github.com/aaronwmorris/indi-allsky/pull/3318) | refactor: streamline stylesheet architecture | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3320](https://github.com/aaronwmorris/indi-allsky/pull/3320) | Add simple/expert mode toggle to config, Add auto config settings based on system specs | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3321](https://github.com/aaronwmorris/indi-allsky/pull/3321) | fix(sensors): handle TSL2561 and TSL2591 out-of-range readings | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3323](https://github.com/aaronwmorris/indi-allsky/pull/3323) | fix(WTForms 3.3) testing: harden qa script: verify authenticated web route rendering and live WSGI socket binding | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3337](https://github.com/aaronwmorris/indi-allsky/pull/3337) | refactor(requirements): modernise requirements and isolate legacy requirements files | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3338](https://github.com/aaronwmorris/indi-allsky/pull/3338) | feat: implement OIDC back-channel logout and fix premature session termination | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3340](https://github.com/aaronwmorris/indi-allsky/pull/3340) | Document h264_v4l2m2m firmware stalls, dropped frames and width corruption; add width-safe scaling options | [@ennui2342](https://github.com/ennui2342) | Clean merge |
| [#3342](https://github.com/aaronwmorris/indi-allsky/pull/3342) | Add an Astrophotography Companion to the live view | [@Rob0xFF](https://github.com/Rob0xFF) | Resolved via rerere |
| [#3345](https://github.com/aaronwmorris/indi-allsky/pull/3345) | Align portable all-sky cameras and their sky products from the stars | [@Rob0xFF](https://github.com/Rob0xFF) | Resolved via rerere |
| [#3346](https://github.com/aaronwmorris/indi-allsky/pull/3346) | Keep TSL2591 light readings usable through twilight | [@Rob0xFF](https://github.com/Rob0xFF) | Resolved via rerere |
| [#3349](https://github.com/aaronwmorris/indi-allsky/pull/3349) | SyncAPI: don't fail uploads when two requests create the same folder | [@ennui2342](https://github.com/ennui2342) | Clean merge |
| [#3351](https://github.com/aaronwmorris/indi-allsky/pull/3351) | Allsky Map - add "Share Images for Research" opt-out setting | [@jerryfmedeiros](https://github.com/jerryfmedeiros) | Clean merge |
| [#3354](https://github.com/aaronwmorris/indi-allsky/pull/3354) | Fix SyncAPI setup documentation and prioritize web-only prompt in .deb installer | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3355](https://github.com/aaronwmorris/indi-allsky/pull/3355) | Add WeatherFlow Tempest REST API and local UDP sensor support | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3356](https://github.com/aaronwmorris/indi-allsky/pull/3356) | Add automated edge PR labelling and stale issue/PR management workflows | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3357](https://github.com/aaronwmorris/indi-allsky/pull/3357) | Add Aurora probability filter to Gallery and Image Viewer | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3358](https://github.com/aaronwmorris/indi-allsky/pull/3358) | Add Open-Drain GPIO support for generic GPIO, fans, and dew heaters | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3359](https://github.com/aaronwmorris/indi-allsky/pull/3359) | Add GPS Info diagnostic page to Tools menu | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3360](https://github.com/aaronwmorris/indi-allsky/pull/3360) | Support list-based multi-fan instantiation and control | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3361](https://github.com/aaronwmorris/indi-allsky/pull/3361) | Add ADS-B aircraft and satellite reticle overlays for saved images and VirtualSky Web UI | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3363](https://github.com/aaronwmorris/indi-allsky/pull/3363) | Hardening across web UI, APIs, and service configurations | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3364](https://github.com/aaronwmorris/indi-allsky/pull/3364) | Fix User page save failing silently due to read-only IDP choice validation | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3365](https://github.com/aaronwmorris/indi-allsky/pull/3365) | Switch multiprocessing start method to forkserver and lazy-import rawpy | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3366](https://github.com/aaronwmorris/indi-allsky/pull/3366) | Deduplicate queued VideoWorker tasks and run periodic network jobs on non-blocking misc queue | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3367](https://github.com/aaronwmorris/indi-allsky/pull/3367) | feat: add custom time-range timelapse generator to Web UI and /ws/control | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3368](https://github.com/aaronwmorris/indi-allsky/pull/3368) | feat: add frame navigation, exact-second timestamp lookup, and export feedback to VirtualSky | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3369](https://github.com/aaronwmorris/indi-allsky/pull/3369) | feat: add option to purge non-detection images older than X days | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3370](https://github.com/aaronwmorris/indi-allsky/pull/3370) | feat: add descriptions, tags, and tag filtering for night/day timelapses | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3371](https://github.com/aaronwmorris/indi-allsky/pull/3371) | feat: add all-night sky quality (stars and SQM) charts to timelapses | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3372](https://github.com/aaronwmorris/indi-allsky/pull/3372) | Add a night report with keogram, sensor plots and CSV export | [@Rob0xFF](https://github.com/Rob0xFF) | Resolved via rerere |
| [#3374](https://github.com/aaronwmorris/indi-allsky/pull/3374) | Ignore a stale "ready" read right after submitting an exposure | [@jaxzin](https://github.com/jaxzin) | Clean merge |
| [#3375](https://github.com/aaronwmorris/indi-allsky/pull/3375) | Skip CCD_BINNING for indi_v4l2_ccd (does not support binning) | [@jaxzin](https://github.com/jaxzin) | Clean merge |
| [#3376](https://github.com/aaronwmorris/indi-allsky/pull/3376) | Skip setup.sh notice boxes when the camera interface is preset | [@jaxzin](https://github.com/jaxzin) | Already upstream |
| [#3377](https://github.com/aaronwmorris/indi-allsky/pull/3377) | Live focus page and autofocus | [@jaxzin](https://github.com/jaxzin) | Resolved via rerere |
| [#3378](https://github.com/aaronwmorris/indi-allsky/pull/3378) | Add AllskyTeam Map integration | [@trevornicholls](https://github.com/trevornicholls) | Resolved via rerere |
| [#3379](https://github.com/aaronwmorris/indi-allsky/pull/3379) | fix: replace scalar src2=0 addWeighted with cv2.multiply in auto white balance | [@TN-1](https://github.com/TN-1) | Already upstream |
| [#3380](https://github.com/aaronwmorris/indi-allsky/pull/3380) | fix(ui): improve accessibility, daisyUI v5 hygiene, navigation, and mobile states | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3382](https://github.com/aaronwmorris/indi-allsky/pull/3382) | feat(telemetry): add OpenTelemetry OTLP/HTTP traces, metrics, and logs | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3383](https://github.com/aaronwmorris/indi-allsky/pull/3383) | feat(docs): embed offline wiki viewer in Web UI and generate .deb man pages | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3384](https://github.com/aaronwmorris/indi-allsky/pull/3384) | feat(focuser): add DRV8825 driver for 28BYJ-48 and NEMA17 | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3387](https://github.com/aaronwmorris/indi-allsky/pull/3387) | Add generic mechanical shutter and cover control | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3393](https://github.com/aaronwmorris/indi-allsky/pull/3393) | Bump the npm-dependencies group across 1 directory with 5 updates | [@dependabot[bot]](https://github.com/dependabot[bot]) | Already upstream |
| [#3395](https://github.com/aaronwmorris/indi-allsky/pull/3395) | Fix night/day shared state and STATUS updates when daytime capture is disabled | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3396](https://github.com/aaronwmorris/indi-allsky/pull/3396) | Add local Ecowitt HTTP API sensor support | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3408](https://github.com/aaronwmorris/indi-allsky/pull/3408) | Reduce log noise from missing libcamera metadata and paho-mqtt 2.2.0 | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3409](https://github.com/aaronwmorris/indi-allsky/pull/3409) | Add libcamera IMX585 mono and color sensor profiles | [@TN-1](https://github.com/TN-1) | Clean merge |
| [#3116](https://github.com/aaronwmorris/indi-allsky/pull/3116) | Feature: Test Suite | [@TN-1](https://github.com/TN-1) | Resolved via rerere |
| [#3109](https://github.com/aaronwmorris/indi-allsky/pull/3109) | MLX sky temp sensor expanded functions- cloudiness index | [@ikeysolomon](https://github.com/ikeysolomon) | Resolved via rerere |

### Applied Reconciliation Patches (4)

| Patch | Description |
|:---|:---|
| `patches/01-edge-packaging.patch` | Configure indi-allsky-edge package identity and packaging workflow |
| `patches/02-reconcile-3345-3201.patch` | Reconcile VirtualSky flip_h/flip_v mirroring (#3201) with fisheye projection (#3345) |
| `patches/03-reconcile-3342-3257.patch` | Remove hidden attribute from #latest-image in index_img.html when using #3257 inline script |
| `patches/04-disable-docker-publish.patch` | Disable publish-docker job on edge |

### Excluded Items (3)

| Item |
|:---|
| PR #3343: Recover automatically from capture, Wi-Fi, sensor and web service failures (47 conflict blocks across 16 files (primarily against PR #3342)) |
| PR #3392: Bump python from 3.13-slim to 3.15-slim in /docker in the docker-images group (Excluded in manifest) |
| PR #3394: Bump the python-dependencies group across 1 directory with 38 updates (Redundant due to PR #3337) |
