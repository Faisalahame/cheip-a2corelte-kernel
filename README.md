# cheip-a2corelte-kernel
Mainline Linux build for Samsung Galaxy A2 Core (SM-A260G) for Cheip OS.

Run the *build-cheip-a2corelte-kernel* workflow (Actions tab). It outputs `Image` + `.dtb`.
Kernel patches go in `patches/` (applied in order). Keep vendor firmware and packed boot images out of this repo.
See README-findings.txt for the touch (TD4101) investigation so far.
