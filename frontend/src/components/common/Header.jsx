import React from 'react';

/**
 * Componente del Encabezado Principal de la Aplicación.
 * Muestra la identidad de marca RAIZUL y el estado del prototipo.
 */
export default function Header() {
  return (
    <header className="header-bar">
      <div className="header-content">
        <div className="brand-title">
          <span>🌱</span>
          <span>RAIZUL</span>
          <span className="brand-badge">Escenario 1</span>
        </div>
        <p style={{ fontSize: '0.9rem', opacity: 0.9 }}>
          Sistema de Delimitación Predial y Registro Cacaotero
        </p>
      </div>
    </header>
  );
}