import React from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Button,
  Tooltip,
  Box,
  Typography
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';
import VisibilityIcon from '@mui/icons-material/Visibility';

const EquipmentList = ({ equipment, onSelect, onDelete, onEdit }) => {
  return (
    <TableContainer component={Paper}>
      <Table aria-label="simple table">
        <TableHead>
          <TableRow>
            <TableCell>Name</TableCell>
            <TableCell>Type</TableCell>
            <TableCell>Location</TableCell>
            <TableCell>Status</TableCell>
            <TableCell>Actions</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {equipment.length === 0 ? (
            <TableRow>
              <TableCell colSpan={5} align="center">
                No equipment found. Add some equipment to get started.
              </TableCell>
            </TableRow>
          ) : (
            equipment.map((equip) => (
              <TableRow key={equip.id} hover onClick={() => onSelect(equip.id)}>
                <TableCell>{equip.name}</TableCell>
                <TableCell>{equip.equipmentType || '-'}</TableCell>
                <TableCell>{equip.location || '-'}</TableCell>
                <TableCell>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Tooltip title="Status">
                      <Typography
                        variant="body2"
                        color={
                          equip.status === 'active'
                            ? 'success.main'
                            : equip.status === 'maintenance'
                            ? 'warning.main'
                            : 'error.main'
                        }
                      >
                        {equip.status}
                      </Typography>
                    </Tooltip>
                  </Box>
                </TableCell>
                <TableCell sx={{ minWidth: 120 }}>
                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Tooltip title="View Details">
                      <Button
                        variant="contained"
                        size="small"
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelect(equip.id);
                        }}
                      >
                        <VisibilityIcon fontSize="small" />
                      </Button>
                    </Tooltip>
                    <Tooltip title="Edit">
                      <Button
                        variant="contained"
                        size="small"
                        color="warning"
                        onClick={(e) => {
                          e.stopPropagation();
                          onEdit(equip);
                        }}
                      >
                        <EditIcon fontSize="small" />
                      </Button>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <Button
                        variant="contained"
                        size="small"
                        color="error"
                        onClick={(e) => {
                          e.stopPropagation();
                          onDelete(equip.id);
                        }}
                      >
                        <DeleteIcon fontSize="small" />
                      </Button>
                    </Tooltip>
                  </Box>
                </TableCell>
              </TableRow>
            ))
          )}
        </TableBody>
      </Table>
    </TableContainer>
  );
};

export default EquipmentList;