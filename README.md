# RAIZUL — Sistema de Gestión y Delimitación Predial (Prueba Técnica)

Aplicación web full-stack para el registro de productores de cacao y la delimitación cartográfica de sus fincas en Colombia.

## Stack Tecnológico

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.x, PostgreSQL 15, Alembic, Shapely, PyProj.
- **Frontend:** React 18, Vite, Leaflet / React-Leaflet.
- **Infraestructura:** Docker, Docker Compose, Nginx.

## Requisitos Previos

- Docker Desktop instalado en Windows/Linux/macOS.
- Git.

## Instrucciones de Ejecución Rápida

1. Clonar el repositorio y copiar las variables de entorno:
   ```bash
   cp .env.example .env