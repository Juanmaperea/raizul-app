"""
Suite de Pruebas Automatizadas para el Módulo de Validación y Procesamiento Geoespacial (SpatialValidationService).
Prueba unitaria exhaustiva de los 8 escenarios obligatorios exigidos en la especificación.
"""
import os
import unittest
from app.services.spatial_service import SpatialValidationService
from app.core.exceptions import InvalidGeoJSONException


class TestSpatialValidationService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Carga la ruta del archivo real finca_ejemplo.txt."""
        cls.finca_ejemplo_path = os.path.join(
            os.path.dirname(__file__), "..", "knowledge", "finca_ejemplo.txt"
        )

    def test_1_valid_geojson_finca_ejemplo(self):
        """Caso 1: Probar el archivo real finca_ejemplo.txt (GeoJSON Feature válido)."""
        with open(self.finca_ejemplo_path, "r", encoding="utf-8") as f:
            raw_content = f.read()

        polygon_dict, farm_name, area_ha = SpatialValidationService.validate_and_compute_area(raw_content)

        self.assertEqual(polygon_dict["type"], "Polygon")
        self.assertEqual(farm_name, "Finca La Esperanza")
        self.assertEqual(area_ha, 9.5800)
        self.assertEqual(len(polygon_dict["coordinates"][0]), 6)

    def test_2_open_polygon_ring(self):
        """Caso 2: Rechazar un Polygon cuyo primer punto no coincide con el último."""
        open_polygon = {
            "type": "Polygon",
            "coordinates": [
                [
                    [-78.7650, 1.8020],
                    [-78.7628, 1.8024],
                    [-78.7621, 1.8005],
                    [-78.7655, 1.7998]  # Sin cerrar a [-78.7650, 1.8020]
                ]
            ]
        }

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(open_polygon)

        self.assertIn("MSG_VAL_005", str(ctx.exception))
        self.assertIn("no cerrado", str(ctx.exception))

    def test_3_self_intersecting_polygon(self):
        """Caso 3: Rechazar un polígono con auto-intersección (pajarita / forma de 8)."""
        bowtie_polygon = {
            "type": "Polygon",
            "coordinates": [
                [
                    [-78.7650, 1.8020],
                    [-78.7620, 1.8000],
                    [-78.7650, 1.8000],
                    [-78.7620, 1.8020],
                    [-78.7650, 1.8020]
                ]
            ]
        }

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(bowtie_polygon)

        self.assertIn("MSG_VAL_006", str(ctx.exception))

    def test_4_coordinates_outside_colombia(self):
        """Caso 4: Rechazar coordenadas fuera de los límites de Colombia (ej. Nueva York)."""
        ny_polygon = {
            "type": "Polygon",
            "coordinates": [
                [
                    [-74.0060, 40.7128],
                    [-74.0050, 40.7128],
                    [-74.0050, 40.7118],
                    [-74.0060, 40.7118],
                    [-74.0060, 40.7128]
                ]
            ]
        }

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(ny_polygon)

        self.assertIn("MSG_VAL_007", str(ctx.exception))
        self.assertIn("fuera de los límites geográficos de Colombia", str(ctx.exception))

    def test_5_incorrect_geometry_type(self):
        """Caso 5: Rechazar geometrías no permitidas (ej. MultiPolygon o Point)."""
        multipolygon = {
            "type": "MultiPolygon",
            "coordinates": [
                [
                    [
                        [-78.7650, 1.8020],
                        [-78.7628, 1.8024],
                        [-78.7621, 1.8005],
                        [-78.7650, 1.8020]
                    ]
                ]
            ]
        }

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(multipolygon)

        self.assertTrue("MSG_VAL_001" in str(ctx.exception) or "MSG_VAL_002" in str(ctx.exception))

    def test_6_feature_collection_with_multiple_polygons(self):
        """Caso 6: Rechazar un FeatureCollection que contenga más de un polígono (ej. 2 fincas)."""
        multi_feature_collection = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "Finca 1"},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[[-78.7650, 1.8020], [-78.7628, 1.8024], [-78.7621, 1.8005], [-78.7650, 1.8020]]]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Finca 2"},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[[-78.7650, 1.8020], [-78.7628, 1.8024], [-78.7621, 1.8005], [-78.7650, 1.8020]]]
                    }
                }
            ]
        }

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(multi_feature_collection)

        self.assertIn("MSG_VAL_004", str(ctx.exception))
        self.assertIn("más de una finca", str(ctx.exception))

    def test_7_malformed_geojson_structure(self):
        """Caso 7: Rechazar JSON malformado (cadena corrupta o estructura sin type)."""
        invalid_json_str = "{ 'type': 'Polygon', 'coordinates': [[[ -78.7, 1.8 ]"

        with self.assertRaises(InvalidGeoJSONException) as ctx:
            SpatialValidationService.validate_and_compute_area(invalid_json_str)

        self.assertIn("MSG_VAL_000", str(ctx.exception))

    def test_8_area_calculation_accuracy(self):
        """Caso 8: Verificar la precisión del cálculo de área en hectáreas en EPSG:9377."""
        valid_feature_collection = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "Finca La Esperanza FC"},
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [
                            [
                                [-78.7650, 1.8020],
                                [-78.7628, 1.8024],
                                [-78.7621, 1.8005],
                                [-78.7634, 1.7991],
                                [-78.7655, 1.7998],
                                [-78.7650, 1.8020]
                            ]
                        ]
                    }
                }
            ]
        }

        polygon_dict, farm_name, area_ha = SpatialValidationService.validate_and_compute_area(valid_feature_collection)

        self.assertEqual(farm_name, "Finca La Esperanza FC")
        self.assertIsInstance(area_ha, float)
        self.assertGreater(area_ha, 0)
        self.assertEqual(area_ha, 9.5800)


if __name__ == "__main__":
    unittest.main()