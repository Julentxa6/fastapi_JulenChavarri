# Guía de Instalación

## Requisitos Previos

- Raspberry Pi 4 o superior
- Python 3.8+
- Acceso a GPIO (requiere permisos de root/sudo)
- Componentes hardware: LEDs, botones, ADS1115, resistencias
- Botones configurados en pull-up: libre = HIGH, pulsado = LOW

## Instalación Paso a Paso

### 1. Clonar o descargar el proyecto

```bash
cd /home/pi/Documents/IIA_NBM/Tema3/Actividad_4/fastapi_JulenChavarri
```

### 2. Crear entorno virtual

```bash
python3 -m venv .venv2
```

### 3. Activar entorno virtual

```bash
source .venv2/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

## Ejecutar el Servidor

### Comando básico (requiere sudo)

```bash
sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Desde directorio del proyecto
cd /home/pi/Documents/IIA_NBM/Tema3/Actividad_4/fastapi_JulenChavarri
sudo GPIOZERO_PIN_FACTORY=lgpio .venv2/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### Opciones de ejecución

```bash
# Ejecutar en puerto diferente
sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app --port 8001

# Con recarga automática (desarrollo)
sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app --reload

# En background
sudo GPIOZERO_PIN_FACTORY=lgpio ./.venv2/bin/python -m uvicorn main:app &
```

## Acceder a la API

Una vez iniciado el servidor:

1. **Dashboard:** http://localhost:8000/dashboard
2. **Documentación Swagger:** http://localhost:8000/docs
3. **Documentación ReDoc:** http://localhost:8000/redoc
4. **Health Check:** http://localhost:8000/healthz

## Ejemplos Rápidos

### Verificar que el servidor funciona

```bash
curl http://localhost:8000/healthz
```

### Encender LED (GPIO 12)

```bash
curl -X POST "http://localhost:8000/led/12" \
  -H "Content-Type: application/json" \
  -d '{"state": true}'
```

### Apagar LED (GPIO 12)

```bash
curl -X POST "http://localhost:8000/led/12" \
  -H "Content-Type: application/json" \
  -d '{"state": false}'
```

### Alternar LED (GPIO 13)

```bash
curl "http://localhost:8000/toggle/13"
```

### Ver estado del hardware

```bash
curl "http://localhost:8000/status"
```

### Ver diagnóstico completo

```bash
curl "http://localhost:8000/diagnostics"
```

## Solución de Problemas

| Problema | Causa | Solución |
|----------|-------|----------|
| `Hardware no listo` | Falta de permisos | Ejecuta con `sudo` |
| `Port 8000 already in use` | Puerto ocupado | Usa `--port 8001` |
| `Module not found: gpiozero` | Dependencias no instaladas | Ejecuta `pip install -r requirements.txt` |
| `Permission denied /dev/mem` | Permisos GPIO | Ejecuta como `sudo` |
| `I2C device not found` | ADS1115 no conectado | Verifica conexión I2C con `i2cdetect -y 1` |

## Detención del Servidor

Si ejecutaste en background:

```bash
ps aux | grep uvicorn
kill <PID>
```

O presiona `Ctrl+C` si está en foreground.

---

Para más información, consulta el [README.md](README.md)
