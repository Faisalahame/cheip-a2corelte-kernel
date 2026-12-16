Cheip OS kernel for Samsung Galaxy A2 Core (SM-A260G, a2corelte)
Linux 7.3.8 (stable, 6 Dec 2026), arm64, trimmed config, everything built in (no modules).

Status on real hardware (cheip-test-safe.img and later):
  works: screen, GPU node (panfrost), Wi-Fi (BCM43430/36 B0 firmware from your vendor image), Bluetooth hci0, USB device mode
  not working: touch (see below). Not in mainline DT: battery, audio, modem, camera.

Touch findings
  - In mainline boots the TD4101 chip answers reads with a fixed byte script in Samsung's own read order
    (PDT entry, F34 query, PDT entry, F01 status, PDT entry...). Random access returns the next bytes of that script,
    so mainline's RMI4 scan sees F34 twice and no F01 and gives up.
  - Under Samsung's kernel (TWRP) the same chip returns live finger data.
  - Tried without effect: panel reset/bias in DT, Samsung's 36 panel-init commands, page select before every read,
    removing the I2C SDA delay, re-probing 12-15 s after boot, touch power cycle (LDO35).
  - cheip-test-blank.img (display off/on + rebind): kernel ran to the end, report saved, touch reads unchanged; screen stayed dark.
  - Open question: what Samsung's boot does (or the mainline boot undoes) in the first ~0.5 s so the chip is in normal mode.

Note: the kernel patches used for the earlier test images (Samsung panel init, blank hook, page-select) are NOT in this repo yet.
Vendor firmware is not included; do not publish images that contain it.
