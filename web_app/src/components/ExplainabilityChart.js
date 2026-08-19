import React from 'react';
import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  CircularProgress,
  Alert
} from '@mui/material';

const ExplainabilityChart = ({ explanationData, onClose }) => {
  if (!explanationData) {
    return (
      <Box sx={{ textAlign: 'center', py: 4 }}>
        <Typography variant="body2">No explanation data available</Typography>
      </Box>
    );
  }

  if (explanationData.error) {
    return (
      <Alert severity="error">
        {explanationData.error}
      </Alert>
    );
  }

  const explanation = explanationData.explanation || {};
  const featureImportance = explanation.feature_importance || {};
  const topFeatures = explanation.top_5_features || {};

  return (
    <Box sx={{ p: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5">Feature Importance Explanation</Typography>
        <Button variant="outlined" size="small" onClick={onClose}>
          Close
        </Button>
      </Box>

      <Typography variant="h6" sx={{ mb: 2 }}>
        Model: {explanation.model_type || 'Unknown'} |
        Expected Value: {(explanation.expected_value || 0).toFixed(3)}
      </Typography>

      {Object.keys(featureImportance).length > 0 ? (
        <>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Top 5 Most Important Features
          </Typography>
          <TableContainer component={Paper}>
            <Table aria-label="feature importance table">
              <TableHead>
                <TableRow>
                  <TableCell>Feature</TableCell>
                  <TableCell align="right">SHAP Value</TableCell>
                  <TableCell align="right">Impact</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {Object.entries(topFeatures).map(([feature, value], index) => (
                  <TableRow key={index}>
                    <TableCell>{feature}</TableCell>
                    <TableCell align="right">{value.toFixed(4)}</TableCell>
                    <TableCell align="right">
                      {value > 0 ? (
                        <Box sx={{ color: 'success.main' }}>
                          Increases failure risk
                        </Box>
                      ) : (
                        <Box sx={{ color: 'error.main' }}>
                          Decreases failure risk
                        </Box>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>

          <Typography variant="h6" sx={{ mt: 3, mb: 2 }}>
            Complete Feature Importance (Top 15)
          </Typography>
          <Box sx={{ mt: 2, height: 300, overflow: 'auto' }}>
            <TableContainer component={Paper}>
              <Table aria-label="complete feature importance">
                <TableHead>
                  <TableRow>
                    <TableCell>Feature</TableCell>
                    <TableCell align="right">SHAP Value</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {Object.entries(featureImportance)
                    .slice(0, 15)
                    .map(([feature, value], index) => (
                      <TableRow key={index}>
                        <TableCell>{feature}</TableCell>
                        <TableCell align="right">{value.toFixed(4)}</TableCell>
                      </TableRow>
                    ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        </>
      ) : (
        <Alert severity="warning">
          No feature importance data available for explanation
        </Alert>
      )}
    </Box>
  );
};

export default ExplainabilityChart;