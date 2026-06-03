# Raspberry Pi Hardware Control API

API REST para controlar LEDs, botones y sensores analógicos en Raspberry Pi. Desarrollada con FastAPI y gpiozero, implementando patrones de arquitectura moderna y documentación automática.

**Autor:** Julen Chavarri 

## Contenido

- [Descripción](#descripción)
- [Características](#características)
- [Hardware](#hardware)
- [Instalación](#instalación)
- [Uso](#uso)
- [Endpoints](#endpoints)
- [Desarrollo](#desarrollo)
- [Documentación](#documentación)

## Descripción

Esta API proporciona control remoto sobre componentes electrónicos conectados a una Raspberry Pi. Permite encender/apagar LEDs, leer el estado de botones y obtener lecturas de sensores analógicos (temperatura y luminosidad) a través de endpoints REST estándar.

La API incluye:
- Documentación interactiva automática (Swagger UI y ReDoc)
- Health checks y diagnósticos del hardware
- Manejo robusto de excepciones
- Logging estructurado de eventos
- Compatibilidad con múltiples librerías GPIO

## Características

- Control de LEDs (encender, apagar, alternar)
- Lectura de sensores analógicos (ADS1115)
- Estados en tiempo real del hardware
- Documentación interactiva automática
- Health checks integrados
- Manejo de errores robusto

## Hardware

| Componente | Pin GPIO | Descripción |
|-----------|----------|------------|
| LED Verde | GPIO 12 | Control digital de LED |
| LED Rojo | GPIO 13 | Control digital de LED |
| Botón Verde | GPIO 14 | Entrada digital con pull-up (activo en LOW) |
| Botón Rojo | GPIO 15 | Entrada digital con pull-up (activo en LOW) |
| Sensor Temperatura | AIN0 | NTC (ADS1115) |
| Sensor Luminosidad | AIN1 | LDR (ADS1115) |
| Bus I2C | GPIO 2/3 | SDA=GPIO2, SCL=GPIO3 |

## Instalación

Ver [INSTALLATION.md](INSTALLATION.md) para instrucciones detalladas.

Resumen rápido:
```bash
python3 -m venv .venv2
pip install -r requirements.txt
sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

## Uso

La API está disponible en `http://localhost:8000` tras iniciar el servidor.

**Documentación interactiva:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

| Método | Endpoint | Descripción |
|--------|----------|------------|
| POST | `/led/{pin}` | Establece estado LED (`{"state": true/false}`) |
| POST/GET | `/toggle/{pin}` | Alterna estado LED |
| GET | `/status` | Estado actual del hardware |
| GET | `/diagnostics` | Diagnóstico detallado |
| GET | `/healthz` | Health check |
| GET | `/dashboard` | Interfaz web de control |

**Ejemplos de uso:**

```bash
# Encender LED 12
curl -X POST "http://localhost:8000/led/12" \
  -H "Content-Type: application/json" \
  -d '{"state": true}'

# Alternar LED 13
curl "http://localhost:8000/toggle/13"

# Obtener estado actual
curl "http://localhost:8000/status"

# Diagnóstico completo
curl "http://localhost:8000/diagnostics"
```

## Desarrollo

### Arquitectura

La aplicación sigue una arquitectura de tres capas:

1. **main.py** - Capa de presentación
   - Define endpoints FastAPI
   - Manejo de excepciones
   - Validación de datos con Pydantic
   - Logging de eventos

2. **hardware.py** - Capa de negocio
   - Abstracción del hardware
   - Gestión de dispositivos GPIO
   - Inicialización y diagnósticos
   - Soporte para mocks en desarrollo

### Desarrollo con Asistencia de IA

Este proyecto fue desarrollado con soporte de **GitHub Copilot** para:
- Generación de estructura de código base
- Documentación automática (docstrings)
- Patrones de manejo de excepciones
- Implementación de endpoints REST
- Optimizaciones de rendimiento

Se incluyó una corrección específica para la configuración de los botones en pull-up, de modo que la interfaz refleje correctamente el estado libre/pulsado.

El código ha sido revisado y validado manualmente para garantizar:
- Corrección funcional del control hardware
- Prácticas de seguridad en Raspberry Pi
- Estándares de código Python (PEP-8)

### Estructura de Código

```
main.py          # Aplicación FastAPI principal
hardware.py      # Gestión de dispositivos GPIO y sensores
requirements.txt # Dependencias del proyecto
INSTALLATION.md  # Guía de instalación
README.md        # Este archivo
```

## Documentación

La documentación automática se genera mediante FastAPI/OpenAPI:

- **Swagger UI**: Interfaz interactiva para probar endpoints
- **ReDoc**: Documentación HTML estática

Accesibles en `http://localhost:8000/docs` y `http://localhost:8000/redoc` respectivamente.

---

**Estado:** Listo para producción | **Licencia:** Sin especificar
