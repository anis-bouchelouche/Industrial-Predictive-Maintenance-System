import React from 'react';
import {
  Box,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Stack,
  Modal,
  Typography
} from '@mui/material';

const EquipmentForm = ({
  formData,
  onChange,
  onSubmit,
  mode,
  equipmentId,
  onClose
}) => {
  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(e);
  };

  const handleClose = (e) => {
    e.preventDefault();
    onClose();
  };

  return (
    <Box sx={{ mt: 4 }}>
      <form onSubmit={handleSubmit} sx={{ width: '100%' }}>
        <Typography variant="h6" gutterBottom>
          {mode === 'add' ? 'Add New Equipment' : 'Edit Equipment'}
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2 }}>
          <TextField
            label="Name"
            name="name"
            value={formData.name || ''}
            onChange={onChange}
            required
            sx={{ flexGrow: 1, minWidth: 150 }}
          />
          <TextField
            label="Description"
            name="description"
            value={formData.description || ''}
            onChange={onChange}
            sx={{ flexGrow: 1, minWidth: 150 }}
          />
          <TextField
            label="Equipment Type"
            name="equipmentType"
            value={formData.equipmentType || ''}
            onChange={onChange}
            sx={{ flexGrow: 1, minWidth: 150 }}
          />
          <TextField
            label="Location"
            name="location"
            value={formData.location || ''}
            onChange={onChange}
            sx={{ flexGrow: 1, minWidth: 150 }}
          />
          <FormControl sx={{ flexGrow: 1, minWidth: 150 }}>
            <InputLabel id="status-label">Status</InputLabel>
            <Select
              labelId="status-label"
              name="status"
              value={formData.status || 'active'}
              onChange={onChange}
              label="Status"
            >
              <MenuItem value="active">
                Active
              </MenuItem>
              <MenuItem value="maintenance">
                Maintenance
              </MenuItem>
              <MenuItem value="failed">
                Failed
              </MenuItem>
              <MenuItem value="retired">
                Retired
              </MenuItem>
            </Select>
          </FormControl>
        </Box>
        <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
          <Button variant="outlined" onClick={handleClose}>
            Cancel
          </Button>
          <Button variant="contained" color="primary" type="submit">
            {mode === 'add' ? 'Add Equipment' : 'Update Equipment'}
          </Button>
        </Box>
      </form>
    </Box>
  );
};

export default EquipmentForm;