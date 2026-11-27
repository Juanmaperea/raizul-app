# Usar una imagen oficial liviana de Python 3.12:
FROM python:3.12-slim

# Desactivar escritura de archivos .pyc y forzar salida inmediata en consola:
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Instalar dependencias a nivel de sistema operativo para compilación y utilidades:
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo en el contenedor:
WORKDIR /app

# Copiar el archivo de requerimientos e instalar dependencias de Python:
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar la totalidad del código del backend:
COPY . .

# Exponer el puerto 8000:
EXPOSE 8000

# Comando de inicio: ejecuta uvicorn sirviendo la aplicación FastAPI:
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]