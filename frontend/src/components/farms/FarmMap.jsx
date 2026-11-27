import React, { useEffect } from 'react';
import { MapContainer, TileLayer, GeoJSON, useMap } from 'react-leaflet';
import L from 'leaflet';

// Componente para encuadrar automáticamente la vista del mapa al polígono
function FitBounds({ geojson }) {
  const map = useMap();

  useEffect(() => {
    if (geojson) {
      try {
        const geoJsonLayer = L.geoJSON(geojson);
        const bounds = geoJsonLayer.getBounds();
        if (bounds.isValid()) {
          map.fitBounds(bounds, { padding: [30, 30] });
        }
      } catch (err) {
        console.error('Error al encuadrar el mapa:', err);
      }
    }
  }, [geojson, map]);

  return null;
}

/**
 * Visor Cartográfico Interactivo con Leaflet (HU-004).
 */
export default function FarmMap({ farmGeoJSON }) {
  if (!farmGeoJSON || !farmGeoJSON.geometry) {
    return (
      <div style={{
        height: '380px',
        backgroundColor: '#e2e8f0',
        borderRadius: 'var(--radius-sm)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'var(--text-muted)',
        border: '1px dashed var(--border-color)',
      }}>
        <span style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>🗺️</span>
        <p style={{ fontWeight: 500 }}>No hay datos cartográficos para mostrar</p>
        <p style={{ fontSize: '0.85rem' }}>Carga un archivo GeoJSON para visualizar el predio.</p>
      </div>
    );
  }

  // Centro por defecto en zona cacaotera (Tumaco, Nariño)
  const defaultCenter = [1.801, -78.763];

  return (
    <div style={{ height: '380px', width: '100%', borderRadius: 'var(--radius-sm)', overflow: 'hidden', border: '1px solid var(--border-color)' }}>
      <MapContainer
        center={defaultCenter}
        zoom={14}
        style={{ height: '100%', width: '100%' }}
        scrollWheelZoom={true}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <GeoJSON
          key={JSON.stringify(farmGeoJSON)}
          data={farmGeoJSON}
          style={{
            color: '#2d6a4f',
            weight: 3,
            fillColor: '#52b788',
            fillOpacity: 0.45,
          }}
        />
        <FitBounds geojson={farmGeoJSON} />
      </MapContainer>
    </div>
  );
}
