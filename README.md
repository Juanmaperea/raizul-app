# 🌱 RAIZUL - Sistema de Registro Cacaotero y Delimitación Predial

![License](https://img.shields.io/badge/license-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

---

## Descripción General:

**RAIZUL** es un prototipo de solución web full-stack desarrollado para el sector agrotecnológico cacaotero colombiano. El sistema permite el registro de productores agrícolas y la carga, validación topológica y delimitación cartográfica de sus fincas a través de archivos **GeoJSON**. Integra un backend modular en **FastAPI**, persistencia relacional/JSONB en **PostgreSQL**, procesamiento cartográfico preciso mediante **Shapely** y **pyproj**, y un frontend interactivo en **React 18** con visores dinámicos de **Leaflet**.

---

## Funcionalidades Implementadas:

- **HU-001 (Registrar Productor):** Creación de productores con validación de campos obligatorios (`document_number`, `full_name`, `municipality`) y prevención de duplicados (HTTP 409).
- **HU-002 (Consultar Productores):** Listado interactivo de productores registrados con soporte para estados vacíos y selección activa.
- **HU-003 (Cargar Finca GeoJSON):** Carga de archivos prediales con auditoría de 11 reglas de validación espacial, cálculo de superficie en hectáreas en el servidor y garantía de relación estricta 1:1.
- **HU-004 (Consultar y Visualizar Finca):** Reconstrucción de la finca en formato GeoJSON `Feature` con métricas de área y visor cartográfico interactivo **Leaflet**.

---

## Tecnologías Utilizadas:

### Backend
- **Python 3.12**
- **FastAPI 0.110.0**
- **SQLAlchemy 2.0.28** (ORM Asíncrono/Síncrono)
- **Alembic 1.13.1** (Migraciones DDL)
- **Shapely 2.0.3** & **pyproj 3.6.1** (Geoprocesamiento Espacial)
- **Pydantic v2.6.4** (Validación de Esquemas)
- **Pytest 8.0.2** (Testing Framework)

### Frontend
- **React 18.2.0** (Vite 5.2.0)
- **Leaflet 1.9.4** & **React-Leaflet 4.2.1** (Visualización Cartográfica)
- **Lucide-React** (Iconografía)
- **CSS3 Moderno** (Variables de diseño e identidad cacaotera/agrícola)

### Infraestructura 
- **PostgreSQL 15 (Alpine)** (Base de datos relacional/JSONB)
- **Docker & Docker Compose** (Contenedorización multicapa)

---

## Instrucciones para Levantar el Proyecto y Correr las Pruebas:

### Requisitos Previos:

Docker Desktop (versión 24.0 o superior) con Docker Compose V2.

### Configuración de Variables de Entorno:

El proyecto incluye un archivo .env.example precargado para desarrollo, y que se puede personalizar y usar como plantilla para el .env.

### Instrucciones de Ejecución con Docker Compose:

- Inicie todo el sistema en un solo paso, usando <code>docker compose up --build</code>. Este comando compilará los contenedores, iniciará PostgreSQL, esperará a que esté saludable (healthcheck), aplicará las migraciones DDL de Alembic e iniciará Uvicorn y Vite.

- Para detener los contenedores use <code>docker compose down</code> y <code>docker compose down -v</code> para detener borrando volúmenes de datos.

### Migraciones de Base de Datos:

Las migraciones se ejecutan de forma totalmente automatizada al levantar el contenedor de la API a través del script entrypoint.sh. . Para crear manualmente una nueva migración durante el desarrollo use <code>docker exec -it raizul_fastapi_api alembic revision --autogenerate -m "descripcion_cambio"</code>.

### Acceso a Swagger UI y Documentación OpenAPI:

Una vez iniciado el sistema, acceda desde su navegador a:

- Swagger UI Interactivo: http://localhost:8000/docs

- ReDoc: http://localhost:8000/redoc

- Especificación JSON: http://localhost:8000/api/v1/openapi.json

### Ejecución de Pruebas Automatizadas:

La suite de pruebas contiene 20 casos de prueba que cubren endpoints, validaciones geoespaciales y persistencia. Para ejecutar las pruebas dentro de Docker de forma manual use <code>docker exec -it raizul_fastapi_api pytest -v</code>

##  Mejoras Propuestas y Evolución Futura:

- **A.** Mejoras cortas al prototipo, como implementar paginación y filtros por municipio en GET /api/v1/producers, o agregar exportación de fichas prediales en formato PDF con resumen de hectáreas. También agregar el resto de endpoints asociados al CRUD por cada entidad (Como, por ejemplo, actualizar el predio).

- **B.** Funcionalidades adicionales de negocio, como tener soporte de N-Fincas (1:N), de tal forma que se permita que un productor cacaotero registre múltiples predios o lotes de cultivo. También un historial de cambios y auditoría, donde se registren versiones de polígonos modificados por resiembra o venta.

- **C.** Evolución a arquitectura empresarial de Producción, agregando una base de datos geoespacial avanzada. También agregar seguridad empresaria, mediante integración de autorizadores como Auth0 y autorización basada en roles. Finalmente, observabilidad y monitoreo, co métricas implementando Prometheus, tableros en Grafana y trazabilidad distribuida con OpenTelemetry. CI/CD con GitHub Actions, para automatizar la ejecución de pruebas. Despliegue cloud & resiliencia, con clúster de Kubernetes con réplicas de lectura en PostgreSQL.

## Estrategia de Cálculo de Área:

Se implementó la proyección cartográfica MAGNA-SIRGAS / Origen Nacional (EPSG:9377) combinando la librería de análisis geométrico Shapely 2.x con la librería de transformación de coordenadas pyproj 3.x. . Se utiliza el sistema CTM12 (EPSG:9377), establecido por el IGAC como referencia oficial para la representación de predios en Colombia. Por otro lado, se utilizan Shapely 2.x y pyproj 3.x para garantizar cálculos geométricos precisos y confiables. El cliente envía los polígonos en formato GeoJSON bajo el sistema WGS84 (EPSG:4326), que posteriormente se reproyectan a CTM12 (EPSG:9377) mediante pyproj, convirtiendo las coordenadas geográficas a métricas. Luego, Shapely permite transformar la geometría y calcular su área en metros cuadrados, que se convierte a hectáreas dividiendo entre 10.000. Finalmente, el resultado se redondea a cuatro decimales y se almacena en el servidor, garantizando que los cálculos se realicen de forma centralizada y consistente.

## Declaración sobre el Uso de Inteligencia Artificial:

El análisis del problema, el diseño conceptual de la solución, la especificación de la ingeniería de requisitos (Product Backlog), la evaluación de atributos de calidad (ISO/IEC 25010), el modelado de datos relacional/JSONB y la definición de la arquitectura multicapa fueron concebidos y estructurados a mano por mí, pero revisado y mejorados usando IA (https://docs.google.com/spreadsheets/d/1i1muzsQLiq6p4xnCcVKvbed4j3Te8XQ-Nku9YaAsFLY/edit?usp=sharing).

Se utilizaron herramientas de Inteligencia Artificial (IA) como asistente de productividad para la aceleración en la generación de código base, soporte en sintaxis de configuración y documentación. Todo el código producido con asistencia de IA fue sometido a revisión manual directa, refactorización, validación espacial y pruebas integrales por parte de mí para garantizar su correcto funcionamiento, seguridad y estricta alineación con los requerimientos del proyecto.