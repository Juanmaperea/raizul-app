import React from 'react';

/**
 * Componente de Listado de Productores Cacaoteros Registrados (HU-002).
 * Permite seleccionar un productor activo para cargar o visualizar su finca.
 */
export default function ProducerList({
  producers = [],
  selectedProducerId,
  onSelectProducer,
  isLoading = false,
  onRefresh,
}) {
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2 className="card-title" style={{ margin: 0 }}>
          <span>📋</span> Productores Registrados ({producers.length})
        </h2>
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="btn btn-secondary"
            style={{ padding: '0.4rem 0.75rem', fontSize: '0.85rem' }}
            disabled={isLoading}
            title="Actualizar lista de productores"
          >
            🔄 Actualizar
          </button>
        )}
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '2rem 1rem', color: 'var(--text-muted)' }}>
          <div className="spinner" style={{ borderColor: 'var(--primary-700)', borderTopColor: 'transparent', margin: '0 auto 1rem auto' }}></div>
          <p>Cargando productores...</p>
        </div>
      ) : producers.length === 0 ? (
        <div style={{
          textAlign: 'center',
          padding: '2.5rem 1rem',
          backgroundColor: 'var(--bg-app)',
          borderRadius: 'var(--radius-sm)',
          border: '1px dashed var(--border-color)',
        }}>
          <span style={{ fontSize: '2.5rem', display: 'block', marginBottom: '0.5rem' }}>🌾</span>
          <h4 style={{ color: 'var(--text-dark)', marginBottom: '0.25rem' }}>No hay productores registrados</h4>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
            Utiliza el formulario de la izquierda para agregar el primer productor cacaotero.
          </p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxHeight: '420px', overflowY: 'auto', paddingRight: '0.25rem' }}>
          {producers.map((producer) => {
            const isSelected = selectedProducerId === producer.id;
            return (
              <div
                key={producer.id}
                onClick={() => onSelectProducer(producer)}
                style={{
                  padding: '1rem',
                  borderRadius: 'var(--radius-sm)',
                  border: isSelected ? '2px solid var(--primary-600)' : '1px solid var(--border-color)',
                  backgroundColor: isSelected ? 'var(--primary-100)' : '#ffffff',
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                  boxShadow: isSelected ? 'var(--shadow-sm)' : 'none',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h4 style={{ margin: 0, color: 'var(--primary-900)', fontSize: '1rem', fontWeight: 600 }}>
                      {producer.full_name}
                    </h4>
                    <p style={{ margin: '0.2rem 0 0 0', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                      📄 Doc: <strong>{producer.document_number}</strong> | 📍 {producer.municipality}
                    </p>
                  </div>
                  {isSelected && (
                    <span style={{
                      backgroundColor: 'var(--primary-700)',
                      color: '#ffffff',
                      fontSize: '0.75rem',
                      fontWeight: 600,
                      padding: '0.2rem 0.5rem',
                      borderRadius: '4px',
                    }}>
                      Seleccionado
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}