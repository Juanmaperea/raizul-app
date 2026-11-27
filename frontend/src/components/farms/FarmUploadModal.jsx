import React, { useState } from 'react';

/**
 * Componente Modal para la Carga de Archivos GeoJSON de Fincas (HU-003).
 */
export default function FarmUploadModal({ producer, isOpen, onClose, onUploadSuccess }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);

  if (!isOpen || !producer) return null;

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.name.endsWith('.geojson') && !file.name.endsWith('.txt') && !file.name.endsWith('.json')) {
        setError('El archivo debe tener extensión .geojson o formato de texto JSON.');
        setSelectedFile(null);
        return;
      }
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedFile) {
      setError('Por favor selecciona un archivo .geojson.');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      await onUploadSuccess(producer.id, selectedFile);
      setSelectedFile(null);
      onClose();
    } catch (err) {
      setError(err.message || 'Error al procesar y cargar la finca.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      backgroundColor: 'rgba(15, 23, 42, 0.65)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      padding: '1rem',
    }}>
      <div style={{
        backgroundColor: '#ffffff',
        borderRadius: 'var(--radius-md)',
        maxWidth: '500px',
        width: '100%',
        padding: '1.75rem',
        boxShadow: 'var(--shadow-lg)',
      }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <h3 style={{ margin: 0, color: 'var(--primary-900)', fontSize: '1.2rem', fontWeight: 600 }}>
            🗺️ Cargar Finca GeoJSON
          </h3>
          <button
            onClick={onClose}
            style={{ background: 'none', border: 'none', fontSize: '1.25rem', cursor: 'pointer', color: 'var(--text-muted)' }}
          >
            ✕
          </button>
        </div>

        <p style={{ fontSize: '0.9rem', color: 'var(--text-dark)', marginBottom: '1rem' }}>
          Asociando mapa para: <strong>{producer.full_name}</strong> (Doc: {producer.document_number})
        </p>

        {error && (
          <div className="alert alert-error" style={{ marginBottom: '1rem' }}>
            <span>⚠️</span> {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="geojson-file">
              Seleccionar archivo .geojson *
            </label>
            <input
              id="geojson-file"
              type="file"
              accept=".geojson,.json,.txt"
              onChange={handleFileChange}
              disabled={isUploading}
              className="form-input"
              style={{ padding: '0.5rem' }}
            />
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.35rem' }}>
              Formatos soportados: Polygon, Feature o FeatureCollection con 1 polígono.
            </p>
          </div>

          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'flex-end', marginTop: '1.5rem' }}>
            <button
              type="button"
              onClick={onClose}
              className="btn btn-secondary"
              disabled={isUploading}
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={isUploading || !selectedFile}
            >
              {isUploading ? (
                <>
                  <span className="spinner"></span>
                  <span>Validando en Servidor...</span>
                </>
              ) : (
                <>
                  <span>🚀</span>
                  <span>Cargar Finca</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}