#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
base="$PWD"
test ! -e src
test ! -e xtensa-esp32s3-elf
sha256sum --check SHA256SUMS
tar -xzf source.tar.gz
tar -xzf xtensa-gcc.tar.gz
export PATH="$base/xtensa-esp32s3-elf/bin:$PATH"
xtensa-esp32s3-elf-gcc -dumpfullversion
cd src/nuttx
tools/configure.sh -l -a ../apps ../vendor/espressif/boards/esp32s3/esp32s3-eye/configs/openvela
# 比较生效配置，忽略配置来源路径。
diff -u <(grep '^CONFIG_' "$base/firmware/candidate-40-patched.config" | grep -v '^CONFIG_BASE_DEFCONFIG=' | LC_ALL=C sort) <(grep '^CONFIG_' .config | grep -v '^CONFIG_BASE_DEFCONFIG=' | LC_ALL=C sort)
