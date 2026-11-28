#!/bin/bash
set -e

echo "=== INICIANDO SERVICIO BACKEND RAIZUL ==="
echo "1. Esperando disponibilidad de PostgreSQL en db:5432..."

python << 'END'
import sys
import time
import os
import psycopg2

db_url = os.environ.get("DATABASE_URL", "postgresql+psycopg2://raizul_user:raizul_password_2026@db:5432/raizul_db")
conn_str = db_url.replace("postgresql+psycopg2://", "postgresql://")

max_retries = 30
for i in range(1, max_retries + 1):
    try:
        conn = psycopg2.connect(conn_str)
        conn.close()
        print("✅ Conexión exitosa a PostgreSQL.")
        sys.exit(0)
    except Exception as e:
        print(f"⏳ Intentando conectar a PostgreSQL ({i}/{max_retries})... Error: {e}")
        time.sleep(2)

print("❌ No fue posible conectar con PostgreSQL dentro del tiempo límite.")
sys.exit(1)
END

echo "2. Aplicando migraciones automáticas de Alembic..."
alembic upgrade head

echo "3. Migraciones ejecutadas con éxito. Iniciando Uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000