import React from 'react';
import FarmMap from './FarmMap';

/**
 * Panel de Detalles y Visualización de la Finca del Productor Seleccionado (HU-004).
 */
export default function FarmDetails({ producer, farm, isLoading, onOpenUploadModal }) {
  if (!producer) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem 1.5rem', color: 'var(--text-muted)' }}>
        <span style={{ fontSize: '3rem', display: 'block', marginBottom: '0.5rem' }}>👈</span>
        <h3 style={{ color: 'var(--primary-900)', marginBottom: '0.5rem' }}>Selecciona un Productor</h3>
        <p style={{ fontSize: '0.9rem' }}>
          Elige un productor del listado de la izquierda para ver la información de su finca y delimitación cartográfica.
        </p>
      </div>
    );
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
        <div>
          <h2 className="card-title" style={{ margin: 0 }}>
            <span>🏡</span> Finca de {producer.full_name}
          </h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '0.2rem 0 0 0' }}>
            Municipio: {producer.municipality} | Doc: {producer.document_number}
          </p>
        </div>

        <button
          onClick={onOpenUploadModal}
          className="btn btn-primary"
          style={{ fontSize: '0.875rem', padding: '0.5rem 1rem' }}
        >
          <span>{farm ? '🔄 Reemplazar GeoJSON' : '📤 Cargar Finca GeoJSON'}</span>
        </button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem 1rem', color: 'var(--text-muted)' }}>
          <div className="spinner" style={{ borderColor: 'var(--primary-700)', borderTopColor: 'transparent', margin: '0 auto 1rem auto' }}></div>
          <p>Consultando delimitación predial...</p>
        </div>
      ) : farm ? (
        <div>
          {/* Métricas de Área Calculada en el Servidor */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '1rem',
            marginBottom: '1.25rem',
          }}>
            <div style={{
              backgroundColor: 'var(--primary-100)',
              border: '1px solid var(--primary-500)',
              borderRadius: 'var(--radius-sm)',
              padding: '1rem',
            }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--primary-900)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Nombre del Predio
              </span>
              <h3 style={{ margin: '0.25rem 0 0 0', color: 'var(--primary-900)', fontSize: '1.25rem' }}>
                {farm.properties.name}
              </h3>
            </div>

            <div style={{
              backgroundColor: 'var(--cocoa-light)',
              border: '1px solid var(--cocoa-amber)',
              borderRadius: 'var(--radius-sm)',
              padding: '1rem',
            }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--cocoa-dark)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Superficie Calculada (EPSG:9377)
              </span>
              <h3 style={{ margin: '0.25rem 0 0 0', color: 'var(--cocoa-dark)', fontSize: '1.25rem' }}>
                {farm.properties.area_ha.toFixed(4)} ha
              </h3>
            </div>
          </div>

          {/* Visor Cartográfico Interactivo */}
          <FarmMap farmGeoJSON={farm} />
        </div>
      ) : (
        <div style={{
          textAlign: 'center',
          padding: '2.5rem 1rem',
          backgroundColor: 'var(--bg-app)',
          borderRadius: 'var(--radius-sm)',
          border: '1px dashed var(--border-color)',
        }}>
          <span style={{ fontSize: '3rem', display: 'block', marginBottom: '0.5rem' }}>📍</span>
          <h4 style={{ color: 'var(--text-dark)', marginBottom: '0.25rem' }}>Este productor no tiene finca registrada</h4>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1.25rem' }}>
            Haz clic en el botón superior para cargar el archivo .geojson de delimitación del predio.
          </p>
          <button onClick={onOpenUploadModal} className="btn btn-primary">
            <span>📤 Cargar Archivo GeoJSON</span>
          </button>
        </div>
      )}
    </div>
  );
}
