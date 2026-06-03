"""
Raspberry Pi Hardware Control API
==================================
API REST para controlar LEDs, botones y sensores analógicos en Raspberry Pi.

Autor: Julen Chavarri
Versión: 1.0.0
Descripción: API FastAPI profesional con documentación automática.

Hardware configurado:
- LEDs: GPIO 12 (verde), GPIO 13 (rojo)
- Botones: GPIO 14 (verde), GPIO 15 (rojo)
- Sensores ADC (ADS1115): NTC (AIN0), LDR (AIN1)
- Bus I2C: SDA=GPIO 2, SCL=GPIO 3

Endpoints principales:
- POST /led/{pin}        → Establece el estado de un LED
- POST /toggle/{pin}     → Alterna el estado de un LED
- GET /toggle/{pin}      → Alterna el estado de un LED (GET)
- GET /status            → Obtiene estado completo del hardware
- GET /diagnostics       → Obtiene diagnóstico detallado
- GET /healthz           → Health check
- GET /docs              → Documentación Swagger UI
- GET /redoc             → Documentación ReDoc

Uso:
    sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
"""

import logging
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from hardware import get_hardware

# Configurar logging para la aplicación
logger = logging.getLogger("fastapi_led_api")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Crear instancia de FastAPI con metadatos
app = FastAPI(
    title="Raspberry Pi Hardware API",
    description="API para controlar LEDs, botones y sensores analógicos en Raspberry Pi. Autor: Julen Chavarri",
    version="1.0.0",
)

# Montar archivos estáticos para el frontend
static_dir = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/dashboard", summary="Panel de control", description="Retorna la interfaz web de control de hardware.")
def dashboard() -> FileResponse:
    """Retorna el archivo HTML principal del panel de control."""
    return FileResponse(static_dir / "index.html")


# ============================================================================
# Event Handlers
# ============================================================================

@app.on_event("startup")
def startup_event() -> None:
    """
    Se ejecuta al iniciar la aplicación.
    Inicializa el hardware y verifica su disponibilidad.
    """
    logger.info("Inicializando hardware...")
    hardware = get_hardware()
    hardware.initialize()
    if not hardware.is_ready():
        logger.error("Hardware no listo tras la inicialización: %s", hardware.get_diagnostics())


# ============================================================================
# Exception Handlers
# ============================================================================

@app.exception_handler(Exception)
def generic_exception_handler(request: Request, exc: Exception):
    """
    Maneja excepciones no controladas en la API.
    Retorna un JSON con código 500 en caso de error.
    """
    logger.exception("Error no controlado en la API: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "Error interno del servidor"},
    )


# ============================================================================
# Pydantic Models (Validación de datos)
# ============================================================================

class LedSetRequest(BaseModel):
    """Modelo para solicitudes de cambio de estado de LED."""
    state: bool = Field(description="true para encender el LED, false para apagarlo")


# ============================================================================
# Endpoints - LED Control
# ============================================================================


@app.post(
    "/led/{pin}",
    summary="Controlar LED",
    description="Establece el estado (encendido/apagado) de un LED específico por su número de pin GPIO.",
    tags=["LED Control"],
    responses={
        200: {
            "description": "LED controlado exitosamente",
            "content": {
                "application/json": {
                    "example": {"status": "success", "pin": 12, "state": True}
                }
            },
        },
        400: {"description": "Pin de LED no configurado o inválido"},
        503: {"description": "Hardware no disponible para control"},
    },
)
def set_led(pin: int, request: LedSetRequest) -> Dict[str, object]:
    """
    Establece el estado de un LED en la Raspberry Pi.
    
    **Parámetros:**
    - `pin`: Número del pin GPIO (ej: 12, 13)
    - `state`: true para encender, false para apagar
    
    **Ejemplo:**
    ```json
    POST /led/12
    {"state": true}
    ```
    
    **Retorna:**
    - `status`: "success" si la operación fue exitosa
    - `pin`: El número de pin controlado
    - `state`: El estado final del LED (true=encendido, false=apagado)
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Verificar que el hardware está listo
    if not hardware.is_ready():
        logger.error("Hardware no está listo al intentar controlar LED")
        raise HTTPException(status_code=503, detail="Hardware no listo")

    try:
        # Establecer el estado del LED
        new_state = hardware.set_led_state(pin, request.state)
        return {"status": "success", "pin": pin, "state": new_state}
    except ValueError as exc:
        # Pin no configurado o inválido
        logger.warning("Pin de LED inválido: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


@app.post(
    "/toggle/{pin}",
    summary="Alternar LED",
    description="Alterna el estado de un LED (encendido → apagado o apagado → encendido).",
    tags=["LED Control"],
)
@app.get(
    "/toggle/{pin}",
    summary="Alternar LED",
    description="Alterna el estado de un LED (encendido → apagado o apagado → encendido).",
    tags=["LED Control"],
)
def toggle_led(pin: int) -> Dict[str, object]:
    """
    Alterna el estado de un LED en la Raspberry Pi.
    
    Si el LED está encendido, lo apaga. Si está apagado, lo enciende.
    
    **Parámetros:**
    - `pin`: Número del pin GPIO (ej: 12, 13)
    
    **Ejemplo:**
    ```
    POST /toggle/13
    GET /toggle/13
    ```
    
    **Retorna:**
    - `status`: "success" si la operación fue exitosa
    - `pin`: El número de pin controlado
    - `state`: El nuevo estado del LED (true=encendido, false=apagado)
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Verificar que el hardware está listo
    if not hardware.is_ready():
        logger.error("Hardware no está listo al intentar alternar LED")
        raise HTTPException(status_code=503, detail="Hardware no listo")

    try:
        # Alternar el estado del LED
        new_state = hardware.toggle_led(pin)
        return {"status": "success", "pin": pin, "state": new_state}
    except ValueError as exc:
        # Pin no configurado o inválido
        logger.warning("Pin de LED inválido: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


# ============================================================================
# Endpoints - Status & Diagnostics
# ============================================================================


@app.get(
    "/status",
    summary="Estado del hardware",
    description="Obtiene el estado actual de todos los LEDs, botones y sensores analógicos.",
    tags=["Status & Diagnostics"],
)
def status() -> Dict[str, object]:
    """
    Retorna el estado completo del hardware de la Raspberry Pi.
    
    **Respuesta:**
    - `leds`: Diccionario con estado de cada LED (true=encendido, false=apagado)
    - `buttons`: Diccionario con estado de cada botón (true=presionado, false=no presionado)
    - `analog`: Valores de sensores analógicos (ADC - Convertidor Analógico-Digital)
    - `hardware_ready`: Indica si todo el hardware está disponible (boolean)
    - `failed_led_pins`: Lista de pines de LEDs que no se inicializaron correctamente
    - `failed_button_pins`: Lista de pines de botones que no se inicializaron correctamente
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Retornar información actual del hardware
    return {
        "status": "success",
        "leds": hardware.get_led_states(),
        "buttons": hardware.get_button_states(),
        "analog": hardware.get_analog_values(),
        "hardware_ready": hardware.is_ready(),
        "failed_led_pins": hardware.failed_led_pins,
        "failed_button_pins": hardware.failed_button_pins,
    }


@app.get(
    "/diagnostics",
    summary="Diagnóstico detallado",
    description="Obtiene información detallada sobre el estado y disponibilidad de cada componente de hardware.",
    tags=["Status & Diagnostics"],
)
def diagnostics() -> Dict[str, object]:
    """
    Retorna un diagnóstico completo del hardware con detalles de errores.
    
    **Información incluida:**
    - `hardware_ready`: Estado general del hardware (boolean)
    - `led_pins`: Lista de pines GPIO configurados para LEDs
    - `button_pins`: Lista de pines GPIO configurados para botones
    - `failed_led_pins`: LEDs que fallaron en inicialización
    - `failed_button_pins`: Botones que fallaron en inicialización
    - `failed_led_errors`: Diccionario con errores específicos por pin de LED
    - `failed_button_errors`: Diccionario con errores específicos por pin de botón
    - `adc_error`: Error del convertidor analógico-digital (si aplica)
    - `gpiozero_available`: Indica si la librería gpiozero está disponible
    - `ads1115_available`: Indica si el módulo ADS1115 está disponible
    
    Útil para debugging y verificación de configuración de hardware.
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Retornar diagnóstico completo
    return {"status": "success", "diagnostics": hardware.get_diagnostics()}


# ============================================================================
# Endpoints - Info & Health Check
# ============================================================================

@app.get(
    "/",
    summary="Raíz API",
    description="Información general y lista de endpoints disponibles.",
    tags=["Info"],
)
def root() -> Dict[str, object]:
    """
    Endpoint raíz que proporciona información sobre la API y sus endpoints.
    
    Retorna la configuración de pines y los endpoints disponibles organizados por categoría.
    Punto de entrada recomendado para familiarizarse con la API.
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Retornar información general de la API
    return {
        "status": "success",
        "message": "Raspberry Pi Hardware API",
        "endpoints": {
            "led_control": {
                "set_led": "POST /led/{pin} (body: {\"state\": true/false})",
                "toggle_led": "POST /toggle/{pin} o GET /toggle/{pin}",
            },
            "read": {
                "status": "GET /status",
                "diagnostics": "GET /diagnostics",
                "health": "GET /healthz",
            },
            "documentation": {
                "swagger": "GET /docs",
                "redoc": "GET /redoc",
            },
        },
        "configured_led_pins": hardware.get_configured_led_pins(),
        "configured_button_pins": hardware.get_configured_button_pins(),
    }


@app.get(
    "/healthz",
    summary="Health check",
    description="Verifica la salud general de la API y disponibilidad del hardware.",
    tags=["Status & Diagnostics"],
)
def healthz() -> Dict[str, object]:
    """
    Endpoint de health check para monitoreo.
    
    Retorna un estado rápido de la API y el hardware sin información detallada.
    Útil para balanceadores de carga y sistemas de monitoreo.
    
    **Códigos de respuesta:**
    - 200: API y hardware están listos ✓
    - 503: Hardware no disponible ✗
    
    **Respuesta:**
    - `status`: "ok" si todo funciona correctamente
    - `hardware_ready`: Estado del hardware (boolean)
    - `diagnostics`: Información de diagnóstico completa
    """
    # Obtener instancia del gestor de hardware
    hardware = get_hardware()
    
    # Obtener información de diagnóstico
    diagnosis = hardware.get_diagnostics()
    
    # Retornar estado de salud
    return {
        "status": "ok",
        "hardware_ready": hardware.is_ready(),
        "diagnostics": diagnosis,
    }
