/**
 * Servicio de Comunicación con la API REST Backend de RAIZUL.
 * Encapsula las peticiones HTTP mediante fetch y procesa errores centralizadamente.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

/**
 * Función auxiliar para procesar respuestas de peticiones HTTP.
 */
async function handleResponse(response) {
  if (!response.ok) {
    let errorMessage = `Error HTTP ${response.status}: ${response.statusText}`;
    try {
      const errorData = await response.json();
      if (errorData.detail) {
        if (typeof errorData.detail === 'string') {
          errorMessage = errorData.detail;
        } else if (Array.isArray(errorData.detail)) {
          // Errores de validación Pydantic (HTTP 422)
          errorMessage = errorData.detail
            .map((err) => `${err.loc ? err.loc.join('.') : 'Campo'}: ${err.msg}`)
            .join(' | ');
        }
      }
    } catch {
      // Si la respuesta de error no es JSON, conservar mensaje por defecto
    }
    const error = new Error(errorMessage);
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) {
    return null;
  }

  return await response.json();
}

/**
 * Obtiene el listado completo de productores registrados (GET /api/v1/producers).
 */
export async function getProducers() {
  const response = await fetch(`${API_BASE_URL}/producers`, {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
  });
  return handleResponse(response);
}

/**
 * Registra un nuevo productor cacaotero (POST /api/v1/producers).
 * @param {Object} producerData - { document_number, full_name, municipality }
 */
export async function createProducer(producerData) {
  const response = await fetch(`${API_BASE_URL}/producers`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
    body: JSON.stringify(producerData),
  });
  return handleResponse(response);
}

/**
 * Carga el archivo GeoJSON de la finca de un productor (POST /api/v1/producers/{id}/farm).
 * @param {number|string} producerId
 * @param {File} file - Archivo .geojson
 */
export async function uploadFarm(producerId, file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/producers/${producerId}/farm`, {
    method: 'POST',
    headers: {
      'Accept': 'application/json',
    },
    body: formData,
  });
  return handleResponse(response);
}

/**
 * Consulta la finca de un productor en formato GeoJSON Feature (GET /api/v1/producers/{id}/farm).
 * @param {number|string} producerId
 */
export async function getFarm(producerId) {
  const response = await fetch(`${API_BASE_URL}/producers/${producerId}/farm`, {
    method: 'GET',
    headers: {
      'Accept': 'application/json',
    },
  });
  return handleResponse(response);
}