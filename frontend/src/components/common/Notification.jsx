import React from 'react';

/**
 * Componente de Notificación / Alerta para retroalimentación visual al usuario.
 * @param {Object} props
 * @param {'success'|'error'|'info'} props.type - Tipo de notificación
 * @param {string} props.message - Mensaje a desplegar
 * @param {Function} [props.onClose] - Callback para descartar la alerta
 */
export default function Notification({ type = 'info', message, onClose }) {
  if (!message) return null;

  const isError = type === 'error';
  const alertClass = isError ? 'alert alert-error' : 'alert alert-success';

  return (
    <div className={alertClass} role="alert">
      <span style={{ fontSize: '1.2rem' }}>{isError ? '⚠️' : '✅'}</span>
      <div style={{ flex: 1, fontWeight: 500 }}>{message}</div>
      {onClose && (
        <button
          onClick={onClose}
          style={{
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            fontSize: '1rem',
            color: 'inherit',
            padding: '0 0.25rem',
          }}
          aria-label="Cerrar notificación"
        >
          ✕
        </button>
      )}
    </div>
  );
}