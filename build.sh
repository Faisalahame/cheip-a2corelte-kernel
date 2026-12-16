#!/bin/bash
# Build script run by the workflow. Edit this file (not the workflow) to change the build.
# usage: build.sh VERSION DTS
set -euo pipefail
V="${1:-7.3.8}"
DTS="${2:-exynos7870-a2corelte-cheip}"
ROOT="$PWD"

curl -fsSL -o linux.tar.xz "https://cdn.kernel.org/pub/linux/kernel/v${V%%.*}.x/linux-$V.tar.xz"
tar xf linux.tar.xz && mv "linux-$V" linux
cd linux

for p in "$ROOT"/patches/*.patch; do [ -e "$p" ] || continue; echo "== patch $p"; patch -p1 < "$p"; done

cp "$ROOT"/dts/*.dts arch/arm64/boot/dts/exynos/
for f in "$ROOT"/dts/*.dts; do
  b=$(basename "$f" .dts)
  grep -q "$b.dtb" arch/arm64/boot/dts/exynos/Makefile || echo "dtb-\$(CONFIG_ARCH_EXYNOS) += $b.dtb" >> arch/arm64/boot/dts/exynos/Makefile
done

cp "$ROOT/a2corelte.config" .config
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
for o in CONFIG_DRM_PANEL_SYNAPTICS_TDDI CONFIG_RMI4_I2C CONFIG_DRM_EXYNOS_DSI CONFIG_ARCH_EXYNOS; do
  grep -q "^$o=y" .config || { echo "MISSING $o"; exit 1; }
done

make -j"$(nproc)" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- Image "exynos/$DTS.dtb"

mkdir -p "$ROOT/out"
cp arch/arm64/boot/Image "$ROOT/out/"
cp "arch/arm64/boot/dts/exynos/$DTS.dtb" "$ROOT/out/"
cp .config "$ROOT/out/config-used"
cd "$ROOT/out" && sha256sum * > SHA256SUMS && ls -l
