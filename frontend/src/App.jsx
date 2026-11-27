import React from 'react';

function App() {
  return (
    <div style={{
      fontFamily: 'system-ui, -apple-system, sans-serif',
      padding: '2rem',
      maxWidth: '800px',
      margin: '0 auto',
      textAlign: 'center'
    }}>
      <h1 style={{ color: '#2c3e50' }}>🌾 RAIZUL — Sistema Agrícola</h1>
      <p style={{ fontSize: '1.2rem', color: '#7f8c8d' }}>
        Prototipo de Delimitación Predial y Registro de Productores de Cacao
      </p>
      <div style={{
        backgroundColor: '#e8f8f5',
        border: '1px solid #2ecc71',
        borderRadius: '8px',
        padding: '1rem',
        marginTop: '2rem'
      }}>
        <h3 style={{ color: '#27ae60', margin: 0 }}>✓ Entorno e Infraestructura Base Configurados</h3>
        <p style={{ margin: '0.5rem 0 0 0', color: '#2c3e50' }}>
          Estado: Contenedores Docker activos (PostgreSQL 15, FastAPI Backend y React Frontend).
        </p>
      </div>
    </div>
  );
}

export default App;