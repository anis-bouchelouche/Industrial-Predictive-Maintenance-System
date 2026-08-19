import React from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  CardHeader,
  Button,
  Stack,
  Divider,
  Alert,
  CircularProgress,
  Tooltip,
  Badge,
  Chip,
  Modal
} from '@mui/material';
import { recharts } from 'recharts';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, Legend, ResponsiveContainer } from 'recharts';
import api from '../services/api';
import { useSocket } from '../services/socket';
import { useState, useEffect } from 'react';

const EquipmentDetail = ({ equipment, onBack, onEdit, onDelete }) => {
  const [sensorData, setSensorData] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showExplainability, setShowExplainability] = useState(false);
  const [explanationData, setExplanationData] = useState(null);
  const [explanationLoading, setExplanationLoading] = useState(false);
  const socket = useSocket();

  // Fetch data for the equipment
  const fetchData = async () => {
    try {
      setLoading(true);
      const [sensorResp, predResp, alertResp] = await Promise.all([
        api.getSensorData(equipment.id),
        api.getPredictions(equipment.id),
        api.getAlerts(equipment.id)
      ]);
      setSensorData(sensorResp.data);
      setPredictions(predResp.data);
      setAlerts(alertResp.data);
      setError(null);
    } catch (err) {
      setError('Failed to load equipment details');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Real-time updates via socket
  useEffect(() => {
    if (socket) {
      socket.on('sensor_data_update', (data) => {
        if (data.equipment_id === equipment.id) {
          setSensorData(prev => [data, ...prev.slice(0, 49)]); // Keep last 50 points
        }
      });

      socket.on('prediction_update', (data) => {
        if (data.equipment_id === equipment.id) {
          setPredictions(prev => [data, ...prev.slice(0, 9)]); // Keep last 10
        }
      });

      socket.on('alert_update', (data) => {
        if (data.equipment_id === equipment.id) {
          setAlerts(prev => [data, ...prev.filter(a => a.id !== data.id)]); // Add new or update existing
        }
      });
    }
  }, [socket, equipment.id]);

  // Initial fetch
  useEffect(() => {
    fetchData();
  }, [equipment.id]);

  // Format date for display
  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  // Determine status color
  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'success.main';
      case 'maintenance': return 'warning.main';
      case 'failed': return 'error.main';
      default: return 'text.primary';
    }
  };

  if (loading && sensorData.length === 0 && predictions.length === 0 && alerts.length === 0) {
    return (
      <Box sx={{ p: 4, textAlign: 'center' }}>
        <CircularProgress />
        <Typography variant="body2" mt={2}>Loading equipment details...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 4 }}>
        <Alert severity="error">{error}</Alert>
        <Button variant="outlined" onClick={fetchData} mt={2}>
          Retry
        </Button>
      </Box>
    );
  }

  // Prepare data for vibration chart (last 50 sensor readings)
  const chartData = sensorData
    .slice(0, 50)
    .reverse() // Most recent first
    .map((data, index) => ({
      time: formatDate(data.timestamp),
      vibration: data.vibration,
      temperature: data.temperature,
      pressure: data.pressure
    }));

  // Explainability functions
  const explainPrediction = async (prediction) => {
    setExplanationLoading(true);
    try {
      const response = await api.getPredictionExplanation(equipment.id);
      setExplanationData(response.data);
    } catch (err) {
      setExplanationData({ error: "Failed to generate explanation" });
      console.error(err);
    } finally {
      setExplanationLoading(false);
    }
    setShowExplainability(true);
  };

  const handleCloseExplainability = () => {
    setShowExplainability(false);
    setExplanationData(null);
  };

  return (
    <Box sx={{ p: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h5">{equipment.name}</Typography>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Tooltip title="Edit Equipment">
            <Button variant="contained" size="small" color="warning" onClick={onEdit}>
              Edit
            </Button>
          </Tooltip>
          <Tooltip title="Delete Equipment">
            <Button variant="contained" size="small" color="error" onClick={onDelete}>
              Delete
            </Button>
          </Tooltip>
          <Tooltip title="Back to List">
            <Button variant="outlined" onClick={onBack}>
              Back
            </Button>
          </Tooltip>
        </Box>
      </Box>

      <Divider sx={{ my: 3 }} />

      {/* Equipment Info Card */}
      <Card sx={{ mb: 3 }}>
        <CardHeader
          title="Equipment Information"
          subheader={`Type: ${equipment.equipmentType || '-'} | Location: ${equipment.location || '-'}`}
        />
        <CardContent>
          <Stack spacing={2}>
            <Typography>
              <strong>Status:</strong>
              <Chip
                label={equipment.status}
                sx={{ backgroundColor: getStatusColor(equipment.status) & { opacity: 0.2 }, color: getStatusColor(equipment.status) }}
                size="small"
              />
            </Typography>
            <Typography>
              <strong>Description:</strong> {equipment.description || 'No description provided'}
            </Typography>
            <Typography>
              <strong>Installation Date:</strong> {equipment.installation_date ? formatDate(equipment.installation_date) : '-'}
            </Typography>
          </Stack>
        </CardContent>
      </Card>

      {/* Recent Sensor Data */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h6">Recent Sensor Data (Last 50 Readings)</Typography>
        {sensorData.length > 0 ? (
          <Box sx={{ mt: 2, height: 300 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={chartData}
                margin={{ top: 20, right: 30, left: 0, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="time" tick={{ fontSize: 10 }} />
                <YAxis />
                <Tooltip formatter={(value) => `${value} mm/s`} />
                <Legend />
                <Line type="monotone" dataKey="vibration" stroke="#ff6333" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="temperature" stroke="#00bcd4" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="pressure" stroke="#4caf50" strokeWidth={2} dot={false} />
              </ResponsiveContainer>
            </Box>
          ) : (
            <Typography variant="body2" color="text.secondary" mt={2}>
              No sensor data available
            </Typography>
          )}
      </Box>

      {/* Predictions */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h6">Failure Predictions</Typography>
        {predictions.length > 0 ? (
          <Box sx={{ mt: 2 }}>
            {predictions.map((pred, index) => (
              <Card key={index} sx={{ mb: 2 }}>
                <CardContent>
                  <Typography variant="body1">
                    <strong>Failure Probability:</strong> {(pred.failure_probability * 100).toFixed(1)}%
                  </Typography>
                  <Typography variant="body2" color={pred.failure_probability > 0.7 ? 'error.main' : 'text.secondary'}>
                    <strong>Risk Level:</strong>
                    {pred.failure_probability >= 0.9 ? 'Critical' :
                     pred.failure_probability >= 0.8 ? 'High' :
                     pred.failure_probability >= 0.7 ? 'Medium' : 'Low'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>Predicted:</strong> {formatDate(pred.prediction_time)}
                  </Typography>
                  {pred.predicted_failure_time && (
                    <Typography variant="body2" color="text.secondary">
                      <strong>Estimated Failure Time:</strong> {formatDate(pred.predicted_failure_time)}
                    </Typography>
                  )}
                  {/* Explainability Button */}
                  <Button
                    variant="outlined"
                    size="small"
                    onClick={() => explainPrediction(pred)}
                    sx={{ mt: 1 }}
                  >
                    Explain Prediction
                  </Button>
                </CardContent>
              </Card>
            ))}
          </Box>
        ) : (
          <Typography variant="body2" color="text.secondary" mt={2}>
            No predictions available
          </Typography>
        )}
      </Box>

      {/* Explainability Modal */}
      {showExplainability && (
        <Modal
          open={showExplainability}
          onClose={handleCloseExplainability}
          sx={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            width: 800,
            height: 600,
            bgcolor: 'background.paper',
            border: '2px solid #000',
            boxShadow: 24,
            p: 4
          }}
        >
          <Box sx={{ position: 'relative' }}>
            <Button
              icon={{
                'aria-label': 'close',
                color: 'inherit',
                position: 'absolute',
                right: 8,
                top: 8,
                onClick: handleCloseExplainability
              }}
              size="small"
              sx={{ position: 'absolute', right: 8, top: 8 }}
            >
              Close
            </Button>
            <Typography variant="h5" sx={{ mb: 3 }}>
              Model Explainability (SHAP Values)
            </Typography>
            {explanationLoading ? (
              <Box sx={{ textAlign: 'center', mt: 4 }}>
                <CircularProgress />
                <Typography variant="body2" mt={2}>Generating explanation...</Typography>
              </Box>
            ) : (
              <ExplainabilityChart
                explanationData={explanationData}
                onClose={handleCloseExplainability}
              />
            )}
          </Box>
        </Modal>
      )}

      {/* Active Alerts */}
      <Box>
        <Typography variant="h6">Active Alerts</Typography>
        {alerts.length > 0 ? (
          <Box sx={{ mt: 2 }}>
            {alerts.map((alert, index) => (
              <Alert
                key={index}
                severity={alert.severity === 'critical' ? 'error' : alert.severity === 'high' ? 'warning' : alert.severity === 'medium' ? 'info' : 'success'}
                sx={{ mb: 2 }}
                onClose={() => {
                  // In a real app, we would call an API to resolve the alert
                  console.log(`Alert ${alert.id} resolved`);
                }}
              >
                <Alert.Title>{alert.alert_type.replace('_', ' ')}</Alert.Title>
                {alert.message}
              </Alert>
            ))}
          </Box>
        ) : (
          <Typography variant="body2" color="text.secondary" mt={2}>
            No active alerts
          </Typography>
        )}
      </Box>
    </Box>
  );
};

export default EquipmentDetail;