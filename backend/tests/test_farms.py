"""
Suite de Pruebas Automatizadas para la Gestión de Fincas Cacaoteras (HU-003 y HU-004).
Verifica los endpoints POST /producers/{id}/farm y GET /producers/{id}/farm.
"""
import io
import os
import unittest
import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app as fastapi_app
from app.core.database import Base, get_db
import app.models  # noqa: F401

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = sa.create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class TestFarmEndpoints(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Carga la ruta del archivo de prueba real finca_ejemplo.txt."""
        cls.finca_ejemplo_path = os.path.join(
            os.path.dirname(__file__), "..", "knowledge", "finca_ejemplo.txt"
        )
        with open(cls.finca_ejemplo_path, "r", encoding="utf-8") as f:
            cls.valid_geojson_content = f.read()

    def setUp(self):
        """Crea tablas limpias e inyecta la sesión de pruebas antes de cada test."""
        Base.metadata.create_all(bind=engine)
        self.db_session = TestingSessionLocal()

        def _override_get_db():
            try:
                yield self.db_session
            finally:
                pass

        fastapi_app.dependency_overrides[get_db] = _override_get_db
        self.client = TestClient(fastapi_app)

    def tearDown(self):
        """Limpia la base de datos y libera los overrides."""
        self.db_session.close()
        Base.metadata.drop_all(bind=engine)
        fastapi_app.dependency_overrides.clear()

    def _create_producer_helper(self, doc="1061723456", name="Juan Pérez"):
        """Función auxiliar para registrar un productor precondición."""
        res = self.client.post("/api/v1/producers", json={
            "document_number": doc,
            "full_name": name,
            "municipality": "Tumaco"
        })
        return res.json()["id"]

    def test_1_upload_farm_success(self):
        """Prueba 1: Carga exitosa de finca asociada a un productor (HTTP 201 Created)."""
        producer_id = self._create_producer_helper()

        files = {
            "file": ("finca_ejemplo.geojson", io.BytesIO(self.valid_geojson_content.encode("utf-8")), "application/json")
        }
        response = self.client.post(f"/api/v1/producers/{producer_id}/farm", files=files)

        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["type"], "Feature")
        self.assertEqual(data["properties"]["name"], "Finca La Esperanza")
        self.assertEqual(data["properties"]["area_ha"], 9.5800)
        self.assertEqual(data["geometry"]["type"], "Polygon")
        self.assertEqual(len(data["geometry"]["coordinates"][0]), 6)

    def test_2_upload_farm_nonexistent_producer(self):
        """Prueba 2: Intento de cargar finca para un productor que no existe (HTTP 404 Not Found)."""
        files = {
            "file": ("finca.geojson", io.BytesIO(self.valid_geojson_content.encode("utf-8")), "application/json")
        }
        response = self.client.post("/api/v1/producers/9999/farm", files=files)

        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertIn("MSG_ERR_002", data["detail"])

    def test_3_upload_farm_invalid_file_or_polygon(self):
        """Prueba 3: Intento de cargar un archivo con polígono no cerrado (HTTP 422 Unprocessable Entity)."""
        producer_id = self._create_producer_helper()
        invalid_geojson = '{"type": "Polygon", "coordinates": [[[-78.7, 1.8], [-78.7, 1.9], [-78.6, 1.8]]]}'

        files = {
            "file": ("invalid.geojson", io.BytesIO(invalid_geojson.encode("utf-8")), "application/json")
        }
        response = self.client.post(f"/api/v1/producers/{producer_id}/farm", files=files)

        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertIn("detail", data)

    def test_4_upload_farm_duplicate_rel_1_to_1(self):
        """Prueba 4: Carga duplicada para el mismo productor violando cardinalidad 1:1 (HTTP 409 Conflict)."""
        producer_id = self._create_producer_helper()

        # Primera carga exitosa
        files1 = {
            "file": ("finca.geojson", io.BytesIO(self.valid_geojson_content.encode("utf-8")), "application/json")
        }
        res1 = self.client.post(f"/api/v1/producers/{producer_id}/farm", files=files1)
        self.assertEqual(res1.status_code, 201)

        # Segunda carga para el mismo productor
        files2 = {
            "file": ("finca2.geojson", io.BytesIO(self.valid_geojson_content.encode("utf-8")), "application/json")
        }
        res2 = self.client.post(f"/api/v1/producers/{producer_id}/farm", files=files2)

        self.assertEqual(res2.status_code, 409)
        data = res2.json()
        self.assertIn("MSG_ERR_003", data["detail"])

    def test_5_get_farm_success(self):
        """Prueba 5: Consulta exitosa de la finca de un productor (HTTP 200 OK con Feature GeoJSON)."""
        producer_id = self._create_producer_helper()

        # Cargar finca primero
        files = {
            "file": ("finca.geojson", io.BytesIO(self.valid_geojson_content.encode("utf-8")), "application/json")
        }
        self.client.post(f"/api/v1/producers/{producer_id}/farm", files=files)

        # Consultar finca
        response = self.client.get(f"/api/v1/producers/{producer_id}/farm")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Verificación estricta de estructura Feature GeoJSON
        self.assertEqual(data["type"], "Feature")
        self.assertIn("properties", data)
        self.assertEqual(data["properties"]["name"], "Finca La Esperanza")
        self.assertEqual(data["properties"]["area_ha"], 9.5800)
        self.assertIn("geometry", data)
        self.assertEqual(data["geometry"]["type"], "Polygon")

    def test_6_get_farm_nonexistent_farm(self):
        """Prueba 6: Consulta de finca para un productor existente que NO ha cargado finca (HTTP 404 Not Found)."""
        producer_id = self._create_producer_helper()

        response = self.client.get(f"/api/v1/producers/{producer_id}/farm")

        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertIn("MSG_ERR_004", data["detail"])

    def test_7_get_farm_nonexistent_producer(self):
        """Prueba 7: Consulta de finca para un productor inexistente (HTTP 404 Not Found)."""
        response = self.client.get("/api/v1/producers/9999/farm")

        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertIn("MSG_ERR_002", data["detail"])


if __name__ == "__main__":
    unittest.main()