Import("env")
import os

# NeoPixelBus 2.8.x lacks ESP32-P4 guards in two places (legacy I2S driver, VSPI_HOST).
# Patch the installed copy in place. On a fresh checkout the library is only
# downloaded after this script ran, so run the build a second time if it fails there.
PATCHES = {
    os.path.join("src", "internal", "methods", "Esp32_i2s.c"): (
        "!defined(CONFIG_IDF_TARGET_ESP32H2)\n",
        "!defined(CONFIG_IDF_TARGET_ESP32H2) && !defined(CONFIG_IDF_TARGET_ESP32P4)\n",
    ),
    os.path.join("src", "internal", "methods", "DotStarEsp32DmaSpiMethod.h"): (
        "!defined(CONFIG_IDF_TARGET_ESP32S3)\n        if (T_SPIBUS::SpiHostDevice == VSPI_HOST)",
        "!defined(CONFIG_IDF_TARGET_ESP32S3) && !defined(CONFIG_IDF_TARGET_ESP32P4)\n        if (T_SPIBUS::SpiHostDevice == VSPI_HOST)",
    ),
}

libdeps_dir = env.subst("$PROJECT_LIBDEPS_DIR/$PIOENV")
for name in ("NeoPixelBus", "NeoPixelBus-esp32"):
    base = os.path.join(libdeps_dir, name)
    if not os.path.isdir(base):
        continue
    for rel, (old, new) in PATCHES.items():
        path = os.path.join(base, rel)
        if not os.path.exists(path):
            continue
        with open(path, "r", newline="") as f:
            text = f.read()
        if "CONFIG_IDF_TARGET_ESP32P4" in text or old not in text:
            continue
        with open(path, "w", newline="") as f:
            f.write(text.replace(old, new, 1))
        print("patched NeoPixelBus for ESP32-P4:", rel)
