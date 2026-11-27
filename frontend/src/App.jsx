import React, { useState, useEffect } from 'react';
import Header from './components/common/Header';
import Notification from './components/common/Notification';
import ProducerForm from './components/producers/ProducerForm';
import ProducerList from './components/producers/ProducerList';
import FarmDetails from './components/farms/FarmDetails';
import FarmUploadModal from './components/farms/FarmUploadModal';

import {
  getProducers,
  createProducer,
  getFarm,
  uploadFarm,
} from './services/api';

export default function App() {
  const [producers, setProducers] = useState([]);
  const [selectedProducer, setSelectedProducer] = useState(null);
  const [farm, setFarm] = useState(null);

  const [isLoadingProducers, setIsLoadingProducers] = useState(false);
  const [isLoadingFarm, setIsLoadingFarm] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const [notification, setNotification] = useState(null);

  const showNotification = (type, message) => {
    setNotification({ type, message });
  };

  const clearNotification = () => {
    setNotification(null);
  };

  // Cargar lista de productores al iniciar la aplicación
  const fetchProducersList = async () => {
    setIsLoadingProducers(true);
    try {
      const data = await getProducers();
      setProducers(data);
    } catch (err) {
      showNotification('error', `Error al cargar productores: ${err.message}`);
    } finally {
      setIsLoadingProducers(false);
    }
  };

  useEffect(() => {
    fetchProducersList();
  }, []);

  // Cargar finca cuando se selecciona un productor
  const fetchProducerFarm = async (producerId) => {
    setIsLoadingFarm(true);
    setFarm(null);
    try {
      const farmData = await getFarm(producerId);
      setFarm(farmData);
    } catch (err) {
      if (err.status === 404) {
        // El productor no tiene finca registrada aún
        setFarm(null);
      } else {
        showNotification('error', `Error al consultar finca: ${err.message}`);
      }
    } finally {
      setIsLoadingFarm(false);
    }
  };

  const handleSelectProducer = (producer) => {
    setSelectedProducer(producer);
    clearNotification();
    fetchProducerFarm(producer.id);
  };

  const handleCreateProducer = async (producerData) => {
    try {
      const newProducer = await createProducer(producerData);
      showNotification('success', `Productor "${newProducer.full_name}" registrado exitosamente.`);
      await fetchProducersList();
      setSelectedProducer(newProducer);
      setFarm(null);
    } catch (err) {
      throw err;
    }
  };

  const handleUploadFarm = async (producerId, file) => {
    try {
      const uploadedFarm = await uploadFarm(producerId, file);
      showNotification('success', `Finca "${uploadedFarm.properties.name}" (${uploadedFarm.properties.area_ha} ha) delimitada con éxito.`);
      setFarm(uploadedFarm);
    } catch (err) {
      throw err;
    }
  };

  return (
    <div className="app-container">
      <Header />

      <main className="main-content">
        {notification && (
          <Notification
            type={notification.type}
            message={notification.message}
            onClose={clearNotification}
          />
        )}

        <div className="grid-2col">
          {/* Columna Izquierda: Formulario + Listado de Productores */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <ProducerForm onSubmitSuccess={handleCreateProducer} />
            <ProducerList
              producers={producers}
              selectedProducerId={selectedProducer?.id}
              onSelectProducer={handleSelectProducer}
              isLoading={isLoadingProducers}
              onRefresh={fetchProducersList}
            />
          </div>

          {/* Columna Derecha: Visor de Finca y Mapa Interactivo Leaflet */}
          <div>
            <FarmDetails
              producer={selectedProducer}
              farm={farm}
              isLoading={isLoadingFarm}
              onOpenUploadModal={() => setIsModalOpen(true)}
            />
          </div>
        </div>
      </main>

      {/* Modal de Carga GeoJSON */}
      <FarmUploadModal
        producer={selectedProducer}
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onUploadSuccess={handleUploadFarm}
      />
    </div>
  );
}