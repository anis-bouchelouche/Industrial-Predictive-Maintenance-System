import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import { Container, AppBar, Toolbar, Typography, Button, Modal, Box, TextField, Stack, Alert } from '@mui/material';
import EquipmentList from './components/EquipmentList';
import EquipmentForm from './components/EquipmentForm';
import EquipmentDetail from './components/EquipmentDetail';
import { useSocket } from './services/socket';
import api from './services/api';

function App() {
  const [equipment, setEquipment] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedEquipment, setSelectedEquipment] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [formMode, setFormMode] = useState('add'); // 'add' or 'edit'
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    equipmentType: '',
    location: '',
    status: 'active'
  });
  const socket = useSocket();

  // Fetch equipment list
  const fetchEquipment = async () => {
    try {
      setLoading(true);
      const data = await api.getEquipment();
      setEquipment(data);
      setError(null);
    } catch (err) {
      setError('Failed to load equipment data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Handle socket updates for equipment
  useEffect(() => {
    if (socket) {
      socket.on('equipment_updated', (data) => {
        setEquipment(prev => prev.map(eq =>
          eq.id === data.id ? data : eq
        ));
      });

      socket.on('equipment_created', (data) => {
        setEquipment(prev => [...prev, data]);
      });

      socket.on('equipment_deleted', (id) => {
        setEquipment(prev => prev.filter(eq => eq.id !== id));
      });
    }
  }, [socket]);

  // Initial fetch
  useEffect(() => {
    fetchEquipment();
  }, []);

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      let result;
      if (formMode === 'add') {
        result = await api.createEquipment(formData);
        setEquipment(prev => [...prev, result.data]);
      } else {
        result = await api.updateEquipment(selectedEquipment.id, formData);
        setEquipment(prev => prev.map(eq =>
          eq.id === selectedEquipment.id ? result.data : eq
        ));
      }
      setShowForm(false);
      // Reset form
      setFormData({
        name: '',
        description: '',
        equipmentType: '',
        location: '',
        status: 'active'
      });
    } catch (err) {
      setError('Failed to save equipment');
      console.error(err);
    }
  };

  // Handle opening form for add or edit
  const handleOpenForm = (mode, equipmentData = null) => {
    setFormMode(mode);
    if (mode === 'edit' && equipmentData) {
      setFormData({
        name: equipmentData.name,
        description: equipmentData.description || '',
        equipmentType: equipmentData.equipmentType || '',
        location: equipmentData.location || '',
        status: equipmentData.status || 'active'
      });
    } else {
      setFormData({
        name: '',
        description: '',
        equipmentType: '',
        location: '',
        status: 'active'
      });
    }
    setShowForm(true);
  };

  // Handle closing form
  const handleCloseForm = () => {
    setShowForm(false);
    setError(null);
  };

  // Handle selecting equipment for detail view
  const handleSelectEquipment = (equipmentId) => {
    const eq = equipment.find(e => e.id === equipmentId);
    setSelectedEquipment(eq || null);
  };

  // Handle deleting equipment
  const handleDeleteEquipment = async (id) => {
    try {
      await api.deleteEquipment(id);
      setEquipment(prev => prev.filter(eq => eq.id !== id));
      if (selectedEquipment && selectedEquipment.id === id) {
        setSelectedEquipment(null);
      }
    } catch (err) {
      setError('Failed to delete equipment');
      console.error(err);
    }
  };

  if (loading && equipment.length === 0) {
    return (
      <Container maxWidth="sm">
        <Typography variant="h4" align="center" mt={5}>
          Loading Industrial Predictive Maintenance System...
        </Typography>
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="sm">
        <Alert severity="error">{error}</Alert>
        <Button variant="contained" onClick={fetchEquipment}>
          Retry
        </Button>
      </Container>
    );
  }

  return (
    <Router>
      <div>
        <AppBar position="static">
          <Toolbar>
            <Typography variant="h6" flex>
              Industrial Predictive Maintenance System
            </Typography>
            <Button
              color="inherit"
              onClick={() => handleOpenForm('add')}
              startIcon={<Box sx={{ mr: 1 }}>&#x2b1;</Box>}
            >
              Add Equipment
            </Button>
          </Toolbar>
        </AppBar>

        <Container maxWidth="lg" sx={{ mt: 4 }}>
          {showForm && (
            <Modal
              open={showForm}
              onClose={handleCloseForm}
              sx={{
                position: 'absolute',
                top: '50%',
                left: '50%',
                transform: 'translate(-50%, -50%)',
                width: 400,
                bgcolor: 'background.paper',
                border: '2px solid #000',
                boxShadow: 24,
                p: 4
              }}
            >
              <EquipmentForm
                formData={formData}
                onChange={(e) => {
                  setFormData(prev => ({
                    ...prev,
                    [e.target.name]: e.target.value
                  }));
                }}
                onSubmit={handleSubmit}
                mode={formMode}
                equipmentId={selectedEquipment?.id}
                onClose={handleCloseForm}
              />
            </Modal>
          )}

          { selectedEquipment && !showForm ? (
            <EquipmentDetail
              equipment={selectedEquipment}
              onBack={() => setSelectedEquipment(null)}
              onEdit={() => handleOpenForm('edit', selectedEquipment)}
              onDelete={handleDeleteEquipment}
            />
          ) : (
            <EquipmentList
              equipment={equipment}
              onSelect={handleSelectEquipment}
              onDelete={handleDeleteEquipment}
              onEdit={handleOpenForm}
            />
          )}
        </Container>
      </div>
    </Router>
  );
}

export default App;