"""Remap the Mac keyboard's microphone (dictation) key to F18.

Talon cannot see the microphone key (consumer usage 0xCF, normally F5 on
recent Apple keyboards) because macOS handles it as the dictation key. This
module remaps it to F18 with hidutil so keyboard_shortcuts.talon can bind it.
hidutil mappings reset on reboot, so this is reapplied whenever Talon loads.
"""

import json
import subprocess

from talon import app

# hidutil usage IDs are (usage page << 32) | usage.
MICROPHONE_KEY = 0xC000000CF  # Consumer page, Voice Command (dictation).
F18_KEY = 0x70000006D  # Keyboard page, F18.

MAPPING = {
    "HIDKeyboardModifierMappingSrc": MICROPHONE_KEY,
    "HIDKeyboardModifierMappingDst": F18_KEY,
}


def remap_microphone_key():
    try:
        current = subprocess.run(
            ["hidutil", "property", "--get", "UserKeyMapping"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout.strip()
    except Exception as e:
        print(f"mac_microphone_key: could not read hidutil mapping: {e}")
        return
    if current not in ("", "(null)"):
        if hex(MICROPHONE_KEY) in current.lower() or str(MICROPHONE_KEY) in current:
            return
        print(
            "mac_microphone_key: hidutil UserKeyMapping already set; not overriding: "
            + current
        )
        return
    try:
        subprocess.run(
            [
                "hidutil",
                "property",
                "--set",
                json.dumps({"UserKeyMapping": [MAPPING]}),
            ],
            capture_output=True,
            timeout=5,
            check=True,
        )
    except Exception as e:
        print(f"mac_microphone_key: could not set hidutil mapping: {e}")


if app.platform == "mac":
    remap_microphone_key()
