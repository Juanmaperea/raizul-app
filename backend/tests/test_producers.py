"""
Pruebas Automatizadas (pytest) para el Dominio de Productores (HU-001 y HU-002).
"""
from fastapi.testclient import TestClient


def test_create_producer_success(client: TestClient):
    """Prueba 1: Creación exitosa de un productor (HTTP 201 Created)."""
    payload = {
        "document_number": "1061723456",
        "full_name": "Juan Manuel Pérez",
        "municipality": "Tumaco"
    }
    response = client.post("/api/v1/producers", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["document_number"] == "1061723456"
    assert data["full_name"] == "Juan Manuel Pérez"
    assert data["municipality"] == "Tumaco"
    assert "id" in data
    assert "created_at" in data


def test_create_producer_duplicate_document(client: TestClient):
    """Prueba 2: Intento de registro con documento duplicado (HTTP 409 Conflict)."""
    payload = {
        "document_number": "1061723456",
        "full_name": "Juan Manuel Pérez",
        "municipality": "Tumaco"
    }
    # Primer registro exitoso
    res1 = client.post("/api/v1/producers", json=payload)
    assert res1.status_code == 201

    # Segundo registro con el mismo documento
    res2 = client.post("/api/v1/producers", json=payload)
    assert res2.status_code == 409
    data = res2.json()
    assert "MSG_ERR_001" in data["detail"]


def test_create_producer_invalid_data(client: TestClient):
    """Prueba 3: Validación de campos de entrada con datos inválidos (HTTP 422 Unprocessable Entity)."""
    # Payload con document_number demasiado corto (< 3 caracteres)
    invalid_payload = {
        "document_number": "12",
        "full_name": "A",
        "municipality": "Tumaco"
    }
    response = client.post("/api/v1/producers", json=invalid_payload)
    assert response.status_code == 422

    # Payload con campos requeridos faltantes
    incomplete_payload = {
        "document_number": "1061723456"
    }
    response2 = client.post("/api/v1/producers", json=incomplete_payload)
    assert response2.status_code == 422


def test_list_producers_populated(client: TestClient):
    """Prueba 4: Consulta de productores con registros existentes (HTTP 200 OK)."""
    # Crear 2 productores
    p1 = {"document_number": "10101010", "full_name": "Carlos Gomez", "municipality": "San Andres de Tumaco"}
    p2 = {"document_number": "20202020", "full_name": "María Rodriguez", "municipality": "El Charco"}
    client.post("/api/v1/producers", json=p1)
    client.post("/api/v1/producers", json=p2)

    response = client.get("/api/v1/producers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2
    # Verificar orden descendente por ID
    assert data[0]["document_number"] == "20202020"
    assert data[1]["document_number"] == "10101010"


def test_list_producers_empty(client: TestClient):
    """Prueba 5: Consulta de productores cuando la base de datos está vacía (HTTP 200 OK [])."""
    response = client.get("/api/v1/producers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0