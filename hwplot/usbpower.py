"""Switching the Pi's USB power off between prints.

The Pi's USB ports carry 5 V as well as data, and that 5 V keeps the printer's
board, screen light and LEDs on even with the printer's own switch off. On a
Pi 3 Model B, uhubctl can cut that power: all four USB ports and the wired
network port go together, which is fine on a Pi that uses Wi-Fi.

Off by default; the Pi's service turns it on with HWPLOT_USB_POWER=1. pi-setup.sh
installs uhubctl and lets the service run it through sudo without a password.
"""
from __future__ import annotations

import os
import subprocess

# Hub 1-1, port 2 switches every USB port on a Pi B+, 2B and 3B (ganged).
CMD = ["sudo", "-n", "uhubctl", "-l", "1-1", "-p", "2", "-a"]


def enabled() -> bool:
    return os.environ.get("HWPLOT_USB_POWER") == "1"


def set_power(on: bool) -> bool:
    """True if the switch was made (or not needed); never raises."""
    if not enabled():
        return True
    try:
        r = subprocess.run(CMD + ["1" if on else "0"], capture_output=True, timeout=20)
        return r.returncode == 0
    except Exception:
        return False
