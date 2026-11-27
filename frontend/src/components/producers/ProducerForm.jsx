import React, { useState } from 'react';

/**
 * Formulario de Registro de Productores Cacaoteros (HU-001).
 * Implementa validación inmediata de campos y envío asíncrono.
 */
export default function ProducerForm({ onSubmitSuccess }) {
  const [formData, setFormData] = useState({
    document_number: '',
    full_name: '',
    municipality: '',
  });

  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [apiError, setApiError] = useState(null);

  const validateForm = () => {
    const newErrors = {};

    if (!formData.document_number.trim()) {
      newErrors.document_number = 'El número de documento es obligatorio.';
    } else if (formData.document_number.trim().length < 3) {
      newErrors.document_number = 'El documento debe contener al menos 3 caracteres.';
    } else if (formData.document_number.trim().length > 20) {
      newErrors.document_number = 'El documento no puede exceder 20 caracteres.';
    }

    if (!formData.full_name.trim()) {
      newErrors.full_name = 'El nombre completo es obligatorio.';
    } else if (formData.full_name.trim().length < 2) {
      newErrors.full_name = 'El nombre debe tener al menos 2 caracteres.';
    }

    if (!formData.municipality.trim()) {
      newErrors.municipality = 'El municipio es obligatorio.';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: null }));
    }
    setApiError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiError(null);

    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);
    try {
      await onSubmitSuccess(formData);
      setFormData({
        document_number: '',
        full_name: '',
        municipality: '',
      });
      setErrors({});
    } catch (err) {
      setApiError(err.message || 'Error inesperado al registrar el productor.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="card">
      <h2 className="card-title">
        <span>👨‍🌾</span> Registrar Nuevo Productor
      </h2>

      {apiError && (
        <div className="alert alert-error" style={{ marginBottom: '1rem' }}>
          <span>⚠️</span> {apiError}
        </div>
      )}

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-group">
          <label className="form-label" htmlFor="document_number">
            Número de Documento (CC / NIT) *
          </label>
          <input
            id="document_number"
            name="document_number"
            type="text"
            className="form-input"
            placeholder="Ej. 1061723456"
            value={formData.document_number}
            onChange={handleChange}
            disabled={isSubmitting}
          />
          {errors.document_number && (
            <p className="form-error-text">{errors.document_number}</p>
          )}
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="full_name">
            Nombre Completo del Productor *
          </label>
          <input
            id="full_name"
            name="full_name"
            type="text"
            className="form-input"
            placeholder="Ej. Juan Manuel Pérez"
            value={formData.full_name}
            onChange={handleChange}
            disabled={isSubmitting}
          />
          {errors.full_name && (
            <p className="form-error-text">{errors.full_name}</p>
          )}
        </div>

        <div className="form-group">
          <label className="form-label" htmlFor="municipality">
            Municipio (Colombia) *
          </label>
          <input
            id="municipality"
            name="municipality"
            type="text"
            className="form-input"
            placeholder="Ej. Tumaco"
            value={formData.municipality}
            onChange={handleChange}
            disabled={isSubmitting}
          />
          {errors.municipality && (
            <p className="form-error-text">{errors.municipality}</p>
          )}
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          style={{ width: '100%', marginTop: '0.5rem' }}
          disabled={isSubmitting}
        >
          {isSubmitting ? (
            <>
              <span className="spinner"></span>
              <span>Guardando Productor...</span>
            </>
          ) : (
            <>
              <span>💾</span>
              <span>Registrar Productor</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
}
