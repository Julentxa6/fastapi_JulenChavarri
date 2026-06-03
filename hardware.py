import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger("fastapi_led_api.hardware")

try:
    from gpiozero import Device, LED, Button
except Exception as exc:
    LED = None
    Button = None
    logger.warning("No se pudo importar gpiozero: %s", exc)

try:
    import Adafruit_ADS1x15
except Exception as exc:
    Adafruit_ADS1x15 = None
    logger.warning("No se pudo importar Adafruit_ADS1x15: %s", exc)

if "GPIOZERO_PIN_FACTORY" not in os.environ:
    try:
        if Device.pin_factory is None:
            from gpiozero.pins.rpigpio import RPiGPIOFactory

            Device.pin_factory = RPiGPIOFactory()
            logger.info("GPIOZERO pin factory configurado a RPiGPIOFactory")
    except Exception as exc:
        logger.warning("No se pudo configurar RPiGPIOFactory para gpiozero: %s", exc)
# Pines del hardware
GREEN_LED_PIN = 12
RED_LED_PIN = 13
GREEN_BUTTON_PIN = 14
RED_BUTTON_PIN = 15
ADS1115_AIN0 = 0  # NTC
ADS1115_AIN1 = 1  # LDR
I2C_SCL_PIN = 3
I2C_SDA_PIN = 2


class MockLED:
    def __init__(self, pin: int):
        self.pin = pin
        self._is_lit = False

    @property
    def is_lit(self) -> bool:
        return self._is_lit

    def on(self) -> None:
        self._is_lit = True

    def off(self) -> None:
        self._is_lit = False

    def toggle(self) -> None:
        self._is_lit = not self._is_lit


class MockButton:
    def __init__(self, pin: int):
        self.pin = pin
        self._is_pressed = False

    @property
    def is_pressed(self) -> bool:
        return self._is_pressed


class MockADS1115:
    def __init__(self, *args, **kwargs):
        pass

    def read_adc(self, channel: int, gain: int = 1) -> int:
        return 0


class HardwareManager:
    def __init__(
        self,
        led_pins: Optional[List[int]] = None,
        button_pins: Optional[List[int]] = None,
        adc_address: int = 0x48,
        adc_bus: int = 1,
        adc_gain: int = 1,
    ) -> None:
        self.led_pins = led_pins or [GREEN_LED_PIN, RED_LED_PIN]
        self.button_pins = button_pins or [GREEN_BUTTON_PIN, RED_BUTTON_PIN]
        self.adc_address = adc_address
        self.adc_bus = adc_bus
        self.adc_gain = adc_gain

        self.leds: Dict[int, object] = {}
        self.buttons: Dict[int, object] = {}
        self.adc: Optional[object] = None
        self.failed_led_pins: List[int] = []
        self.failed_button_pins: List[int] = []
        self.failed_led_errors: Dict[int, str] = {}
        self.failed_button_errors: Dict[int, str] = {}
        self.adc_error: Optional[str] = None
        self.hardware_ready = False

    def initialize(self) -> None:
        self._initialize_leds()
        self._initialize_buttons()
        self._initialize_adc()
        self.hardware_ready = (
            len(self.failed_led_pins) == 0
            and len(self.failed_button_pins) == 0
            and self.adc is not None
        )

    def _initialize_leds(self) -> None:
        self.leds = {}
        self.failed_led_pins = []
        self.failed_led_errors = {}

        if LED is None:
            logger.warning("gpiozero no disponible: usando emulación de LEDs")

        for pin in self.led_pins:
            try:
                self.leds[pin] = LED(pin) if LED is not None else MockLED(pin)
                logger.info("LED inicializado en pin %s", pin)
            except Exception as exc:
                self.failed_led_pins.append(pin)
                self.failed_led_errors[pin] = f"{type(exc).__name__}: {exc}"
                logger.exception("No se pudo inicializar LED en pin %s", pin)

    def _initialize_buttons(self) -> None:
        self.buttons = {}
        self.failed_button_pins = []
        self.failed_button_errors = {}

        if Button is None:
            logger.warning("gpiozero no disponible: usando emulación de botones")

        for pin in self.button_pins:
            try:
                # Botones con configuración pull-up: el estado libre se lee como HIGH y el estado pulsado como LOW.
                self.buttons[pin] = Button(pin, pull_up=True) if Button is not None else MockButton(pin)
                logger.info("Botón inicializado en pin %s", pin)
            except Exception as exc:
                self.failed_button_pins.append(pin)
                self.failed_button_errors[pin] = f"{type(exc).__name__}: {exc}"
                logger.exception("No se pudo inicializar botón en pin %s", pin)

    def _initialize_adc(self) -> None:
        self.adc = None
        self.adc_error = None
        if Adafruit_ADS1x15 is None:
            logger.warning("Adafruit_ADS1x15 no disponible: usando emulación de ADC")
            self.adc = MockADS1115()
            return

        try:
            self.adc = Adafruit_ADS1x15.ADS1115(address=self.adc_address, busnum=self.adc_bus)
            logger.info("ADC ADS1115 inicializado en dirección 0x%02x bus %s", self.adc_address, self.adc_bus)
        except Exception as exc:
            self.adc_error = f"{type(exc).__name__}: {exc}"
            logger.exception("No se pudo inicializar el ADC ADS1115")
            self.adc = None

    def is_ready(self) -> bool:
        return self.hardware_ready

    def get_led_states(self) -> Dict[str, bool]:
        return {str(pin): bool(led.is_lit) for pin, led in self.leds.items()}

    def get_button_states(self) -> Dict[str, bool]:
        return {str(pin): bool(btn.is_pressed) for pin, btn in self.buttons.items()}

    def get_analog_values(self) -> Dict[str, Optional[int]]:
        if self.adc is None:
            return {"ntc": None, "ldr": None}

        return {
            "ntc": self.adc.read_adc(ADS1115_AIN0, gain=self.adc_gain),
            "ldr": self.adc.read_adc(ADS1115_AIN1, gain=self.adc_gain),
        }

    def set_led_state(self, pin: int, state: bool) -> bool:
        if pin not in self.leds:
            raise ValueError(f"LED no configurado para el pin {pin}")
        if state:
            self.leds[pin].on()
        else:
            self.leds[pin].off()
        logger.info("LED en pin %s fijado a %s", pin, state)
        return bool(self.leds[pin].is_lit)

    def toggle_led(self, pin: int) -> bool:
        if pin not in self.leds:
            raise ValueError(f"LED no configurado para el pin {pin}")
        self.leds[pin].toggle()
        logger.info("LED en pin %s alternado a %s", pin, self.leds[pin].is_lit)
        return bool(self.leds[pin].is_lit)

    def get_configured_led_pins(self) -> List[int]:
        return list(self.led_pins)

    def get_configured_button_pins(self) -> List[int]:
        return list(self.button_pins)

    def get_diagnostics(self) -> Dict[str, Any]:
        return {
            "hardware_ready": self.hardware_ready,
            "led_pins": self.get_configured_led_pins(),
            "button_pins": self.get_configured_button_pins(),
            "failed_led_pins": self.failed_led_pins,
            "failed_button_pins": self.failed_button_pins,
            "failed_led_errors": self.failed_led_errors,
            "failed_button_errors": self.failed_button_errors,
            "adc_error": self.adc_error,
            "gpiozero_available": LED is not None and Button is not None,
            "ads1115_available": Adafruit_ADS1x15 is not None,
        }


_hardware_manager = HardwareManager()


def get_hardware() -> HardwareManager:
    return _hardware_manager
