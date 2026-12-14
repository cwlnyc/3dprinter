#!/usr/bin/env bash
# Run ON the Raspberry Pi (pi-push.sh does that for you). Installs everything
# and makes the connector start by itself whenever the Pi powers on.
# Needs 64-bit Raspberry Pi OS (Lite is fine): the image libraries only come
# ready-built for 64-bit, and building them on a Pi 3 takes hours.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR=$(pwd)

if [ "$(uname -m)" != "aarch64" ]; then
  echo "This Pi is running 32-bit Raspberry Pi OS. Reflash it with the 64-bit version (Raspberry Pi Imager:"
  echo "'Raspberry Pi OS Lite (64-bit)') and run this again."
  exit 1
fi

sudo apt-get update -q
sudo apt-get install -y -q python3-venv python3-dev libglib2.0-0 curl

python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

# The tunnel program, for Linux on ARM.
if [ ! -x "$HOME/cloudflared" ]; then
  curl -sSL -o "$HOME/cloudflared" https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64
  chmod +x "$HOME/cloudflared"
fi

# Talking to the printer over USB needs the 'dialout' group.
sudo usermod -aG dialout "$USER"

# Cut the USB power between prints, so the Pi's 5 V doesn't keep the printer's
# board lights and fan on while its switch is off. Only on a Pi 3 Model B,
# where uhubctl switches all USB ports together (taking wired Ethernet with
# them, which is why it needs the Pi on Wi-Fi).
USB_POWER=0
if tr -d '\0' </proc/device-tree/model 2>/dev/null | grep -q '^Raspberry Pi 3 Model B Rev'; then
  sudo apt-get install -y -q uhubctl
  echo "$USER ALL=(root) NOPASSWD: /usr/sbin/uhubctl" | sudo tee /etc/sudoers.d/hwplot-uhubctl >/dev/null
  sudo chmod 440 /etc/sudoers.d/hwplot-uhubctl
  sudo visudo -cf /etc/sudoers.d/hwplot-uhubctl >/dev/null
  USB_POWER=1
fi

# The Pi's own red and green lights off (the user asked, Dec 2026). The
# config.txt lines keep them off after a reboot; the sysfs writes do it now.
CFG=/boot/firmware/config.txt; [ -f "$CFG" ] || CFG=/boot/config.txt
if [ -f "$CFG" ] && ! grep -q '^# hwplot: Pi lights off' "$CFG"; then
  printf '\n# hwplot: Pi lights off\ndtparam=act_led_trigger=none\ndtparam=act_led_activelow=off\ndtparam=pwr_led_trigger=none\ndtparam=pwr_led_activelow=off\n' \
    | sudo tee -a "$CFG" >/dev/null
fi
for led in /sys/class/leds/ACT /sys/class/leds/PWR /sys/class/leds/led0 /sys/class/leds/led1; do
  if [ -d "$led" ]; then
    echo none | sudo tee "$led/trigger" >/dev/null || true
    echo 0 | sudo tee "$led/brightness" >/dev/null || true
  fi
done

sudo tee /etc/systemd/system/hwplot.service >/dev/null <<UNIT
[Unit]
Description=Homework Plotter connector
After=network-online.target
Wants=network-online.target

[Service]
User=$USER
WorkingDirectory=$DIR
Environment=PYTHONUNBUFFERED=1
Environment=HWPLOT_USB_POWER=$USB_POWER
ExecStart=$DIR/.venv/bin/python -m hwplot mcp
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable hwplot.service
sudo systemctl restart hwplot.service  # picks up updated code on a re-run
sleep 20
echo
echo "Connector status (look for 'Connected'):"
journalctl -u hwplot.service -n 10 --no-pager | sed -E 's#/[A-Za-z0-9_-]{30,}/mcp#/<secret>/mcp#'
echo
echo "Done. It starts by itself whenever the Pi is on. Plug the printer into one of the Pi's USB ports."
