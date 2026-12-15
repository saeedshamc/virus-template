#!/usr/bin/env python3
# Input Lock for Linux (X11, Python) - for education only.
# Disables all pointer and keyboard devices via `xinput` for a fixed
# duration, then automatically re-enables them.
#
# Safety features:
#   - Never persists: nothing touches autostart or system config.
#   - Auto-releases after DURATION seconds.
#   - `--restore` re-enables devices saved by a previous run that was
#     killed hard (for example with `kill -9`).
#
# Requires: python3, xinput, and an X11 session.
# Run it only in a VM or a test machine.

import os
import subprocess
import sys
import time

# ============================================================================
#  DURATION: lock time in seconds.
#  Examples: 60 = 1 minute | 5 * 60 = 5 minutes | 10 * 60 = 10 minutes
# ============================================================================
DURATION = 10 * 60
# ============================================================================

STATE_FILE = "/tmp/input-lock-disabled-devices.txt"


def list_devices() -> list:
    out = subprocess.check_output(["xinput", "list", "--id-only"], text=True)
    devices = []
    for line in out.splitlines():
        dev_id = line.strip()
        if not dev_id:
            continue
        name = subprocess.check_output(
            ["xinput", "list", "--name-only", dev_id], text=True
        ).strip()
        devices.append((dev_id, name))
    return devices


def is_input_device(name: str) -> bool:
    lowered = name.lower()
    return any(
        key in lowered
        for key in ("pointer", "keyboard", "mouse", "touchpad", "trackpoint", "tablet")
    )


def set_devices(enabled: bool) -> None:
    action = "enable" if enabled else "disable"
    for dev_id, name in list_devices():
        if not is_input_device(name):
            continue
        try:
            subprocess.run(["xinput", action, dev_id], check=True)
        except subprocess.CalledProcessError:
            print(f"Warning: could not {action} device {dev_id} ({name})")


def duration_text(seconds: int) -> str:
    if seconds >= 60 and seconds % 60 == 0:
        return f"{seconds // 60} minutes"
    return f"{seconds} seconds"


def restore() -> None:
    """Re-enable devices recorded in STATE_FILE by a previous run."""
    if not os.path.exists(STATE_FILE):
        print("No saved state file found.")
        return

    restored = 0
    with open(STATE_FILE) as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 1)
            if not parts or not parts[0]:
                continue
            try:
                subprocess.run(["xinput", "enable", parts[0]], check=True)
                restored += 1
            except subprocess.CalledProcessError:
                print(f"Warning: could not enable device {parts[0]}")
            except FileNotFoundError:
                print("xinput not found. Install it: sudo apt install xinput")
                sys.exit(1)

    os.remove(STATE_FILE)
    print(f"Re-enabled {restored} devices.")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--restore":
        restore()
        return

    try:
        devices = [d for d in list_devices() if is_input_device(d[1])]
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("xinput not found. Install it: sudo apt install xinput")
        sys.exit(1)

    if not devices:
        print("No input devices found.")
        sys.exit(1)

    with open(STATE_FILE, "w") as f:
        for dev_id, name in devices:
            f.write(f"{dev_id}\t{name}\n")

    set_devices(enabled=False)
    print(f"Input blocked for {duration_text(DURATION)} on {len(devices)} devices.")

    try:
        time.sleep(DURATION)
    finally:
        set_devices(enabled=True)
        print("Input released.")
        try:
            os.remove(STATE_FILE)
        except OSError:
            pass


if __name__ == "__main__":
    main()
