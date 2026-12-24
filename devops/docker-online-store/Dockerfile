# syntax=docker/dockerfile:1

FROM python:3.12-slim

## Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUTF8=1

WORKDIR /app

## --- PARTE NUEVA OBLIGATORIA (Práctica 2.2) ---
## Copiamos el archivo de requisitos desde la raíz
COPY requirements.txt .

## Instalamos las dependencias (aunque esté vacío, el ejercicio lo pide)
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
## ----------------------------------------------

## Crear usuario no root
RUN useradd -m -u 10001 appuser

## Copiar el código asignando propiedad al usuario
COPY --chown=appuser:appuser Tienda_Online/ Tienda_Online/

## Cambiar al usuario no root
USER appuser

## Comando por defecto
CMD ["python", "Tienda_Online/main.py"]
