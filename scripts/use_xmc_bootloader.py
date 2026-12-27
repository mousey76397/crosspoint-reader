# Replaces the stock Arduino bootloader with a patched ESP-IDF v5.5.5 bootloader
# that accepts XMC flash JEDEC ID 0x207018 (clone ESP32-S3 boards; see scripts/xmc_bootloader/xmc-207018.patch).
# Change BOOTLOADER_FILE to the _40m version if the 80m one doesn't boot.
import os

Import("env")  # noqa: F821  (provided by PlatformIO)

BOOTLOADER_FILE = "bootloader_xmc_dio_80m.bin"

patched = os.path.join(env.subst("$PROJECT_DIR"), "scripts", "xmc_bootloader", BOOTLOADER_FILE)
if not os.path.isfile(patched):
    raise SystemExit("Patched bootloader not found: " + patched)

images = []
for offset, path in env.get("FLASH_EXTRA_IMAGES", []):
    if os.path.basename(str(path)).startswith("bootloader"):
        images.append((offset, patched))
        print("XMC fix: flashing patched bootloader at %s -> %s" % (offset, patched))
    else:
        images.append((offset, path))
env.Replace(FLASH_EXTRA_IMAGES=images)

# The platform builds the esptool upload command (UPLOADERFLAGS) before post
# scripts run, so the stock bootloader path is already baked in there too.
flags = []
swapped = False
for flag in env.get("UPLOADERFLAGS", []):
    name = os.path.basename(env.subst(str(flag)).strip('"'))
    if name.startswith("bootloader") and name.endswith(".bin"):
        flags.append(patched)
        swapped = True
    else:
        flags.append(flag)
env.Replace(UPLOADERFLAGS=flags)
print("XMC fix: upload command %s" % ("uses patched bootloader" if swapped else "NOT changed - tell Claude!"))
