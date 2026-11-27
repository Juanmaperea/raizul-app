"""
Módulo de Servicios Geoespaciales y Validación de Fincas (SpatialValidationService).
Determina la validez topológica, geográfica y estructural de archivos GeoJSON
y calcula la superficie predial en hectáreas mediante la proyección métrica EPSG:9377.
"""
import json
from typing import Any, Dict, List, Tuple, Union
from shapely.geometry import shape, Polygon
from shapely.validation import explain_validity
from pyproj import Transformer
from shapely.ops import transform

from app.core.exceptions import InvalidGeoJSONException


class SpatialValidationService:
    """
    Componente independiente encargado del procesamiento, validación topológica,
    verificación de límites territoriales colombianos y cálculo de área de fincas en GeoJSON.
    """

    # Límites geográficos oficiales de Colombia para validación de Bounding Box
    MIN_LONGITUDE: float = -79.0
    MAX_LONGITUDE: float = -66.0
    MIN_LATITUDE: float = -4.3
    MAX_LATITUDE: float = 12.5

    # Transformador de coordenadas proyectadas: WGS84 (EPSG:4326) -> MAGNA-SIRGAS Origen Nacional (EPSG:9377)
    _transformer: Transformer = Transformer.from_crs("EPSG:4326", "EPSG:9377", always_xy=True)

    @classmethod
    def validate_and_compute_area(cls, raw_data: Union[bytes, str, Dict[str, Any]]) -> Tuple[Dict[str, Any], str, float]:
        """
        Valida exhaustivamente un GeoJSON y calcula el área en hectáreas.

        :param raw_data: Bytes del archivo subido, cadena de texto o diccionario GeoJSON.
        :return: Tupla con (geometria_dict_polygon, nombre_finca, area_ha)
        :raises InvalidGeoJSONException: Si la estructura, topología o ubicación es inválida (HTTP 422).
        """
        # 1. Validación de estructura JSON malformada
        geojson_dict = cls._parse_json_input(raw_data)

        # 2. Extracción y validación del tipo de objeto GeoJSON y extracción de la geometría Polygon
        polygon_dict, farm_name = cls._extract_polygon_geometry(geojson_dict)

        # 3. Validación de estructura interna de la geometría y coordenadas numéricas
        cls._validate_coordinates_structure(polygon_dict)

        # 4. Verificación de cierre estricto de los anillos (exterior e interiores)
        cls._validate_ring_closures(polygon_dict)

        # 5. Verificación de límites geográficos dentro de Colombia
        cls._validate_colombia_bounding_box(polygon_dict)

        # 6. Construcción y validación topológica con Shapely (auto-intersecciones, validez OGC)
        shapely_geom = cls._validate_shapely_topology(polygon_dict)

        # 7. Cálculo exclusivo en el servidor del área en hectáreas mediante proyección EPSG:9377
        area_ha = cls._compute_area_ha(shapely_geom)

        return polygon_dict, farm_name, area_ha

    @classmethod
    def _parse_json_input(cls, raw_data: Union[bytes, str, Dict[str, Any]]) -> Dict[str, Any]:
        """Parsea la entrada a diccionario dict y detecta estructuras malformadas."""
        if isinstance(raw_data, dict):
            return raw_data

        if isinstance(raw_data, bytes):
            try:
                raw_data = raw_data.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise InvalidGeoJSONException(
                    "MSG_VAL_000: El archivo cargado no posee una codificación de texto UTF-8 válida."
                ) from exc

        if isinstance(raw_data, str):
            try:
                parsed = json.loads(raw_data)
                if not isinstance(parsed, dict):
                    raise InvalidGeoJSONException(
                        "MSG_VAL_000: Estructura GeoJSON malformada. La raíz debe ser un objeto JSON."
                    )
                return parsed
            except json.JSONDecodeError as exc:
                raise InvalidGeoJSONException(
                    f"MSG_VAL_000: Estructura de archivo GeoJSON malformada o JSON inválido: {str(exc)}"
                ) from exc

        raise InvalidGeoJSONException("MSG_VAL_000: Tipo de entrada de datos no soportado para validación GeoJSON.")

    @classmethod
    def _extract_polygon_geometry(cls, geojson: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
        """
        Extrae la geometría de tipo Polygon y el nombre predial según las 3 estructuras permitidas:
        - Polygon directo
        - Feature con Polygon
        - FeatureCollection con exactamente un Polygon
        """
        if "type" not in geojson:
            raise InvalidGeoJSONException("MSG_VAL_000: Objeto GeoJSON malformado. Falta la propiedad obligatoria 'type'.")

        obj_type = geojson["type"]
        farm_name = "Finca Sin Nombre"

        # Caso 1: Polygon directo
        if obj_type == "Polygon":
            return geojson, farm_name

        # Caso 2: Feature
        if obj_type == "Feature":
            if "geometry" not in geojson or not isinstance(geojson["geometry"], dict):
                raise InvalidGeoJSONException("MSG_VAL_000: El objeto Feature GeoJSON no contiene una propiedad 'geometry' válida.")
            
            properties = geojson.get("properties") or {}
            farm_name = properties.get("name", farm_name)
            
            geom = geojson["geometry"]
            geom_type = geom.get("type")
            if geom_type != "Polygon":
                raise InvalidGeoJSONException(
                    f"MSG_VAL_002: Tipo de geometría '{geom_type}' no permitido. Solo se aceptan objetos Polygon."
                )
            return geom, farm_name

        # Caso 3: FeatureCollection
        if obj_type == "FeatureCollection":
            if "features" not in geojson or not isinstance(geojson["features"], list):
                raise InvalidGeoJSONException("MSG_VAL_000: La FeatureCollection no posee una lista 'features' válida.")

            features = geojson["features"]
            if len(features) == 0:
                raise InvalidGeoJSONException(
                    "MSG_VAL_003: La FeatureCollection no contiene ningún elemento. Debe contener exactamente un polígono."
                )
            if len(features) > 1:
                raise InvalidGeoJSONException(
                    f"MSG_VAL_004: La FeatureCollection contiene más de una finca (se encontraron {len(features)} elementos). Debe contener exactamente un polígono."
                )

            single_feature = features[0]
            if not isinstance(single_feature, dict) or single_feature.get("type") != "Feature":
                raise InvalidGeoJSONException("MSG_VAL_000: El elemento dentro de la FeatureCollection no es un Feature válido.")

            properties = single_feature.get("properties") or {}
            farm_name = properties.get("name", farm_name)

            geom = single_feature.get("geometry") or {}
            geom_type = geom.get("type")
            if geom_type != "Polygon":
                raise InvalidGeoJSONException(
                    f"MSG_VAL_002: Tipo de geometría '{geom_type}' dentro de la FeatureCollection no permitido. Solo se aceptan objetos Polygon."
                )
            return geom, farm_name

        # Tipos no soportados (ej. MultiPolygon, Point, LineString a nivel raíz)
        raise InvalidGeoJSONException(
            f"MSG_VAL_001: Tipo de objeto GeoJSON '{obj_type}' no soportado. Debe ser Polygon, Feature o FeatureCollection."
        )

    @classmethod
    def _validate_coordinates_structure(cls, polygon_dict: Dict[str, Any]) -> None:
        """Verifica que la propiedad 'coordinates' sea una lista no vacía de anillos de puntos numéricos."""
        if "coordinates" not in polygon_dict or not isinstance(polygon_dict["coordinates"], list):
            raise InvalidGeoJSONException("MSG_VAL_000: La geometría Polygon no incluye la matriz 'coordinates' válida.")

        coords = polygon_dict["coordinates"]
        if len(coords) == 0:
            raise InvalidGeoJSONException("MSG_VAL_000: La matriz 'coordinates' del polígono se encuentra vacía.")

        for ring_idx, ring in enumerate(coords):
            if not isinstance(ring, list) or len(ring) < 4:
                raise InvalidGeoJSONException(
                    f"MSG_VAL_005: El anillo {ring_idx} del polígono debe contener al menos 4 puntos para formar un polígono cerrado."
                )
            for point_idx, pt in enumerate(ring):
                if not isinstance(pt, list) or len(pt) < 2:
                    raise InvalidGeoJSONException(
                        f"MSG_VAL_000: El punto {point_idx} en el anillo {ring_idx} debe ser un arreglo de al menos 2 coordenadas [longitud, latitud]."
                    )
                if not isinstance(pt[0], (int, float)) or not isinstance(pt[1], (int, float)):
                    raise InvalidGeoJSONException(
                        f"MSG_VAL_000: Las coordenadas del punto {point_idx} en el anillo {ring_idx} deben ser valores numéricos."
                    )

    @classmethod
    def _validate_ring_closures(cls, polygon_dict: Dict[str, Any]) -> None:
        """Verifica que el primer punto de cada anillo coincida exactamente con el último punto."""
        coords = polygon_dict["coordinates"]
        for ring_idx, ring in enumerate(coords):
            first_pt = ring[0]
            last_pt = ring[-1]
            if first_pt[0] != last_pt[0] or first_pt[1] != last_pt[1]:
                raise InvalidGeoJSONException(
                    f"MSG_VAL_005: Anillo de coordenadas {ring_idx} no cerrado. El primer punto {first_pt} debe ser idéntico al último punto {last_pt}."
                )

    @classmethod
    def _validate_colombia_bounding_box(cls, polygon_dict: Dict[str, Any]) -> None:
        """Verifica que todas las coordenadas estén dentro del Bounding Box de Colombia."""
        coords = polygon_dict["coordinates"]
        for ring in coords:
            for pt in ring:
                lon, lat = float(pt[0]), float(pt[1])
                if not (cls.MIN_LONGITUDE <= lon <= cls.MAX_LONGITUDE and cls.MIN_LATITUDE <= lat <= cls.MAX_LATITUDE):
                    raise InvalidGeoJSONException(
                        f"MSG_VAL_007: Coordenadas fuera de los límites geográficos de Colombia "
                        f"(Longitud: {cls.MIN_LONGITUDE} a {cls.MAX_LONGITUDE}, Latitud: {cls.MIN_LATITUDE} a {cls.MAX_LATITUDE}). "
                        f"Se encontró punto fuera de rango: [{lon}, {lat}]."
                    )

    @classmethod
    def _validate_shapely_topology(cls, polygon_dict: Dict[str, Any]) -> Polygon:
        """Construye un objeto Shapely Polygon y audita su validez topológica OGC (auto-intersecciones)."""
        try:
            shapely_geom = shape(polygon_dict)
        except Exception as exc:
            raise InvalidGeoJSONException(
                f"MSG_VAL_006: Error al interpretar la geometría del polígono: {str(exc)}"
            ) from exc

        if not isinstance(shapely_geom, Polygon):
            raise InvalidGeoJSONException(
                f"MSG_VAL_002: La geometría interpretada no es un Polygon válido. Se obtuvo '{shapely_geom.geom_type}'."
            )

        if not shapely_geom.is_valid:
            reason = explain_validity(shapely_geom)
            raise InvalidGeoJSONException(
                f"MSG_VAL_006: Geometría topológicamente inválida o con auto-intersecciones: {reason}."
            )

        if shapely_geom.is_empty or shapely_geom.area == 0:
            raise InvalidGeoJSONException("MSG_VAL_006: El polígono no posee superficie o es una geometría degradada.")

        return shapely_geom

    @classmethod
    def _compute_area_ha(cls, shapely_polygon: Polygon) -> float:
        """
        Reproyecta el polígono de WGS84 (EPSG:4326) a MAGNA-SIRGAS Origen Nacional (EPSG:9377)
        y calcula la superficie precisa en hectáreas.
        """
        projected_geom = transform(cls._transformer.transform, shapely_polygon)
        area_m2 = projected_geom.area
        area_ha = round(area_m2 / 10000.0, 4)

        if area_ha <= 0:
            raise InvalidGeoJSONException("MSG_VAL_006: El área calculada de la finca debe ser mayor a 0 hectáreas.")

        return area_ha