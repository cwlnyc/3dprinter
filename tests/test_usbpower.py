from hwplot import usbprint, usbpower


def _fake(monkeypatch, appears_after_on: bool):
    calls, state = [], {"on": False}
    monkeypatch.setenv("HWPLOT_USB_POWER", "1")
    monkeypatch.setattr(usbpower, "set_power", lambda on: (calls.append(on), state.update(on=on)))
    monkeypatch.setattr(usbprint, "_present", lambda pref="": "/dev/fake" if state["on"] and appears_after_on else None)
    monkeypatch.setattr(usbprint.os.path, "exists", lambda p: True)
    monkeypatch.setattr(usbprint.time, "sleep", lambda s: None)
    return calls


def test_finding_the_printer_switches_usb_power_on(monkeypatch):
    calls = _fake(monkeypatch, appears_after_on=True)
    assert usbprint.find_port() == "/dev/fake"
    assert calls == [True]


def test_no_printer_switches_usb_power_back_off(monkeypatch):
    calls = _fake(monkeypatch, appears_after_on=False)
    assert usbprint.find_port(wait=0.01) is None
    assert calls == [True, False]


def test_switch_does_nothing_unless_enabled(monkeypatch):
    monkeypatch.delenv("HWPLOT_USB_POWER", raising=False)
    ran = []
    monkeypatch.setattr(usbpower.subprocess, "run", lambda *a, **k: ran.append(a))
    assert usbpower.set_power(False) and ran == []
