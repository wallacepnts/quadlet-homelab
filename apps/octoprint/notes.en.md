**First access: finish the setup wizard right away.** It creates the administrator, and until it is done anyone who reaches the address can claim the instance. Then follow it through the printer profile and the other steps.

**The printer**: connect it by USB to this machine and hand the device to the container: add `AddDevice=/dev/ttyACM0` (or `/dev/ttyUSB0`; the name appears in `dmesg` when you plug it in) to the app's own Quadlet lines (*Customize → Advanced* in the panel), restart, and choose it in *Connection*. The user that runs the containers must be allowed to use the serial port (the `dialout` group on most systems).

**The webcam**: hand its device over the same way (`AddDevice=/dev/video0`) and uncomment `ENABLE_MJPG_STREAMER` in the app's variables; the stream is at `/webcam/?action=stream`.

**Plugins and settings** are kept in the app's `data` folder, which the panel's backup stops the app to copy, together with your G-code files and time-lapses.
