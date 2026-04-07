import time
import sys
import os
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config.settings import PTT_GPIO_PIN, PTT_SAFETY_TIMEOUT

# gpiozero is only available on the Pi — fail gracefully for dev
try:
    from gpiozero import OutputDevice
    _HAS_GPIO = True
except (ImportError, Exception):
    _HAS_GPIO = False


class PTT:
    def __init__(self, pin=PTT_GPIO_PIN, safety_timeout=PTT_SAFETY_TIMEOUT):
        self.pin = pin
        self.safety_timeout = safety_timeout
        self._timer = None
        self._active = False

        if _HAS_GPIO:
            self._device = OutputDevice(pin)
        else:
            self._device = None
            print(f"[PTT] GPIO not available — running in mock mode (pin {pin})")

    def activate(self):
        """Turn PTT on. Starts a safety timer to auto-release."""
        if self._active:
            return
        self._active = True
        if self._device:
            self._device.on()
        print(f"[PTT] ON (pin {self.pin})")

        # Safety timer: auto-release after timeout
        self._timer = threading.Timer(self.safety_timeout, self._safety_release)
        self._timer.start()

    def deactivate(self):
        """Turn PTT off."""
        if not self._active:
            return
        self._active = False
        if self._timer:
            self._timer.cancel()
            self._timer = None
        if self._device:
            self._device.off()
        print(f"[PTT] OFF (pin {self.pin})")

    def _safety_release(self):
        """Auto-release PTT after safety timeout."""
        if self._active:
            print(f"[PTT] SAFETY TIMEOUT — auto-releasing after {self.safety_timeout}s")
            self.deactivate()

    @property
    def is_active(self):
        return self._active

    def cleanup(self):
        """Release GPIO resources."""
        self.deactivate()
        if self._device:
            self._device.close()


# --- CLI test mode ---
if __name__ == "__main__":
    ptt = PTT()
    print(f"PTT test on GPIO pin {PTT_GPIO_PIN}")
    print("Commands: 'on', 'off', 'toggle', 'quit'")
    print(f"Safety timeout: {PTT_SAFETY_TIMEOUT}s")
    print()

    try:
        while True:
            cmd = input("> ").strip().lower()
            if cmd == "on":
                ptt.activate()
            elif cmd == "off":
                ptt.deactivate()
            elif cmd == "toggle":
                if ptt.is_active:
                    ptt.deactivate()
                else:
                    ptt.activate()
            elif cmd in ("quit", "exit", "q"):
                break
            else:
                print("Unknown command. Use: on, off, toggle, quit")
    except KeyboardInterrupt:
        pass
    finally:
        ptt.cleanup()
        print("\nCleaned up.")
