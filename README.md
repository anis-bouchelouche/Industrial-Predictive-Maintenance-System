# Industrial Predictive Maintenance System

## Enterprise-Grade AI Solution for Manufacturing & Industrial IoT

A comprehensive, production-ready predictive maintenance system that leverages artificial intelligence to predict equipment failures in industrial environments before they occur. This system demonstrates end-to-end MLOps capabilities, combining deep learning, time-series analysis, and industrial domain expertise to minimize downtime, reduce maintenance costs, and extend asset lifespan.

**Perfect for showcasing:** Industrial Networks & AI expertise, Deep Learning implementation, Full-stack development, MLOps lifecycle management, and Explainable AI for industrial trust-building.

---

## 🎯 Project Value & Background Alignment

This project directly applies your unique background in:
- **Industrial Networks & AI**: Bridging operational technology (OT) with information technology (IT)
- **Deep Learning**: LSTM networks for temporal pattern recognition in sensor data
- **Full-Stack Development**: FastAPI backend + React frontend with real-time capabilities
- **Industrial Protocols**: Modbus TCP and OPC-UA readiness for PLC/SCADA integration
- **MLOps**: Complete lifecycle from data ingestion to model monitoring and retraining

Designed specifically to address the **"black box" problem** in industrial AI by incorporating explainability (SHAP values) that builds trust with maintenance technicians and engineers.

---

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│   Industrial    │    │    Edge          │    │   Cloud/Server      │
│  Sensors &      │◄──►│   Computing      │◄──►│   (FastAPI Backend) │
│  PLC/SCADA      │    │   (Simulation)   │    │  ┌──────────────┐    │
└─────────────────┘    └──────────────────┘    │  │  Data        │    │
                                                │  │  Collection  │    │
┌─────────────────┐    ┌──────────────────┐    │  └──────────────┘    │
│   Message Queue │    │   ML Services    │    │  ┌──────────────┐    │
│    (Redis)      │◄──►│  (Training,      │◄──►│  │  Feature     │    │
│   Pub/Sub       │    │   Explainability,│    │  │  Extraction  │    │
└─────────────────┘    │   Root Cause,    │    │  └──────────────┘    │
                       │   Monitoring)    │    │  ┌──────────────┐    │
┌─────────────────┐    └──────────────────┘    │  │   Models     │    │
│  TimescaleDB    │◄─────────────────────────►│  │ (Ensemble:   │    │
│ (PostgreSQL +   │                            │  │  LSTM + RF   │    │
│  Timescale Ext) │                            │  │  + GB)     │    │
└─────────────────┘                            │  └──────────────┘    │
                                               │  ┌──────────────┐    │
┌─────────────────┐                            │  │  SHAP      │    │
│   React Frontend│◄─────────────────────────►│  │  Explain-  │    │
│ (Material-UI,   │                            │  │  ability   │    │
│  Recharts,      │                            │  └──────────────┘    │
│  Socket.IO)     │                            │  ┌──────────────┐    │
└─────────────────┘                            │  │  Root      │    │
                                               │  │  Cause     │    │
┌─────────────────┐                            │  │  Analysis  │    │
│   Alert System  │◄─────────────────────────►│  │ (FFT)      │    │
│ (Email, SMS,    │                            │  └──────────────┘    │
│   Webhook)      │                            │  ┌──────────────┐    │
└─────────────────┘                            │  │ Model      │    │
                                               │  │  Monitoring│    │
┌─────────────────┐                            │  └──────────────┘    │
│  Docker         │◄─────────────────────────►│                       │
│  Orchestration  │                            └─────────────────────┘
│  (docker-compose)│
└─────────────────┘
```

---

## ⚙️ Technical Implementation

### Backend Services (Python/FastAPI)
- **Model Training Service**: Ensemble of LSTM (temporal patterns), Random Forest (feature importance), and Gradient Boosting (high accuracy)
- **Explainability Service**: SHAP (SHapley Additive exPlanations) values for model interpretability
- **Edge Computing Simulation**: Local preprocessing module demonstrating bandwidth optimization techniques
- **Root Cause Analysis Service**: FFT-based fault detection for bearing faults, misalignment, imbalance, and looseness
- **Model Monitoring Service**: Performance tracking, drift detection, and automated retraining triggers
- **Data Collection Service**: Realistic industrial sensor data simulation with normal operations and anomaly injection
- **RESTful API**: Comprehensive endpoints for equipment management, predictions, alerts, maintenance, explainability, root cause analysis, and model monitoring

### Frontend Interface (React)
- **Real-time Dashboard**: Live equipment status, failure probabilities, and trend visualization
- **Interactive Charts**: Recharts for time-series data exploration
- **Material-UI Components**: Professional, responsive interface
- **WebSocket Integration**: Socket.IO for instant updates without page refresh
- **Alert Management**: Visual indication of active alerts and maintenance recommendations
- **Explainability Visualization**: SHAP value displays showing feature contributions to predictions

### DevOps & Infrastructure
- **Containerization**: Dockerfile for backend, docker-compose.yml for multi-service orchestration
- **Time-Series Database**: PostgreSQL with TimescaleDB extension for efficient sensor data storage and querying
- **Message Queue**: Redis for pub/sub messaging and caching
- **CI/CD Pipeline**: GitHub Actions workflow for automated testing and deployment validation
- **Environment Management**: Python-dotenv for configuration management

### Industrial Integration Readiness
- **Modbus TCP Client**: Prepared for direct PLC/SCADA sensor data ingestion
- **OPC-UA Client**: Asyncua library included for modern industrial communication
- **Standard Database Schema**: Compatible with existing CMMS and Historian systems
- **Extensible Service Architecture**: Plugin-style classes for adding new industrial protocols

---

## 📊 Key Features & Capabilities

### 1. **Ensemble Machine Learning Approach**
- **LSTM Networks**: Captures temporal dependencies and sequential patterns in sensor data
- **Random Forest**: Provides feature importance rankings for interpretability
- **Gradient Boosting**: Delivers high accuracy failure probability estimates
- **Weighted Ensemble**: Combines model strengths for robust predictions

### 2. **Explainable AI (XAI) for Industrial Trust**
- **SHAP Values**: Quantifies each feature's contribution to individual predictions
- **Global & Local Explanations**: Both model-wide insights and case-specific interpretations
- **Technician-Friendly Output**: Clear visualization of why the model predicts failure
- **Trust Building**: Addresses the "black box" concern in industrial AI adoption

### 3. **Advanced Fault Diagnosis**
- **Frequency Domain Analysis**: FFT implementation for identifying specific fault signatures
- **Bearing Fault Detection**: Inner race, outer race, and cage defect frequencies
- **Mechanical Faults**: Misalignment, imbalance, looseness, and resonance detection
- **Trend Analysis**: Tracks frequency component changes over time for degradation monitoring

### 4. **Edge Computing Simulation**
- **Local Preprocessing**: Demonstrates bandwidth reduction techniques for constrained industrial networks
- **Anomaly Filtering**: Edge-level anomaly detection to reduce data transmission
- **Feature Extraction at Edge**: Computationally efficient features sent to cloud
- **Loyalty to Constraints**: Designed for environments with limited connectivity

### 5. **Model Performance Monitoring (MLOps)**
- **Continuous Tracking**: Accuracy, precision, recall, F1-score, and AUC-ROC monitoring
- **Concept Drift Detection**: Statistical monitoring for performance degradation alerts
- **Automated Retraining Triggers**: System recommends/retrains when performance drops
- **Version Control**: Model versioning and rollback capabilities
- **Production Readiness**: Essential for maintaining model accuracy in changing industrial conditions

### 6. **Full-Stack Industrial Dashboard**
- **Real-Time Equipment Overview**: Status cards showing health, predictions, and alerts
- **Time-Series Visualization**: Interactive charts for sensor data exploration
- **Prediction Confidence**: Probability gauges with historical context
- **Explainability Panel**: SHAP waterfall plots showing prediction drivers
- **Root Cause View**: FFT spectrum with fault frequency markers
- **Maintenance History**: Track interventions and effectiveness
- **Mobile Responsive**: Accessible on shop floor tablets and devices

---

## 🛠️ Technology Stack

| Category | Technology | Purpose |
|----------|------------|---------|
| **Backend** | FastAPI (0.104.1) | High-performance, async-ready API framework |
|  | Python 3.11 | Core language with rich ML ecosystem |
|  | Pydantic (2.5.0) | Data validation and settings management |
| **ML/AI** | TensorFlow (2.15.0) | Deep learning for LSTM temporal models |
|  | PyTorch (2.3.0) | Alternative deep learning framework |
|  | Scikit-learn (1.4.1.post1) | Classical ML (Random Forest, Gradient Boosting) |
|  | SHAP (0.42.1) | Model explainability and interpretability |
|  | NumPy (1.26.2) | Numerical computing foundation |
|  | Pandas (2.2.1) | Data manipulation and analysis |
|  | SciPy (1.13.0) | Scientific computing and signal processing |
| **Frontend** | React.js | Modern UI library for dashboard |
|  | Material-UI | Professional, responsive component library |
|  | Recharts | Interactive charting for time-series data |
|  | Socket.IO | Real-time bidirectional communication |
| **Database** | PostgreSQL | Robust relational database |
|  | TimescaleDB | Time-series optimized PostgreSQL extension |
| **Messaging** | Redis | In-memory data structure store for pub/sub |
| **DevOps** | Docker | Containerization for consistent deployment |
|  | docker-compose | Multi-container orchestration |
|  | GitHub Actions | CI/CD pipeline automation |
| **Industrial** | Modbus-Tk | Modbus TCP client for PLC communication |
|  | Asyncua | OPC-UA client for modern industrial systems |

---

## 📁 Project Structure

```
industrial-predictive-maintenance/
├── src/                            # Source code
│   ├── main.py                     # FastAPI application entry point
│   ├── api/                        # RESTful API endpoints
│   │   ├── predictions.py          # Failure prediction endpoints
│   │   ├── explainability.py       # SHAP explanation endpoints
│   │   ├── root_cause.py           # FFT-based fault analysis
│   │   ├── model_monitoring.py     # Performance monitoring & retraining
│   │   ├── equipment.py            # Equipment management
│   │   └── alerts.py               # Alerting system
│   ├── services/                   # Business logic and ML services
│   │   ├── model_training.py       # Ensemble ML model training
│   │   ├── explainability.py       # SHAP explainer service
│   │   ├── edge_computing.py       # Local preprocessing simulation
│   │   ├── root_cause_analysis.py  # FFT fault detection service
│   │   ├── model_monitoring.py     # Performance tracking service
│   │   └── data_collection.py      # Sensor data simulation/ingestion
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── equipment.py            # Equipment entity
│   │   ├── sensor_data.py          # Time-series sensor readings
│   │   ├── prediction.py           # ML model predictions
│   │   ├── alert.py                # System alerts and notifications
│   │   └── maintenance_record.py   # Maintenance history tracking
│   ├── schemas/                    # Pydantic validation schemas
│   │   ├── equipment.py            # Equipment request/response models
│   │   ├── prediction.py           # Prediction input/output schemas
│   │   └── explanation.py          # SHAP explanation schemas
│   └── core/                       # Core configuration and utilities
│       ├── config.py               # Environment-based configuration
│       └── database.py             # SQLAlchemy engine and session management
├── data/                           # Sample data for demonstrations
│   ├── sample_sensor_data.csv      # Realistic industrial sensor data (1K rows)
│   └── data_format.json            # Data schema and generation methodology
├── models/                         # Trained ML model artifacts
│   ├── random_forest_model.joblib  # Trained Random Forest classifier
│   ├── gradient_boosting_model.joblib # Trained Gradient Boosting classifier
│   ├── lstm_model.h5               # Trained LSTM model (TensorFlow/Keras)
│   ├── model.pth                   # PyTorch model file (framework compatibility)
│   ├── *_scaler.joblib             # Feature scalers for each model type
│   └── README.md                   # Explanation of model files and training process
├── web_app/                        # React frontend application
│   ├── package.json                # Frontend dependencies and scripts
│   ├── src/                        # Source code
│   │   ├── components/             # Reusable UI components
│   │   ├── pages/                  # Application pages
│   │   ├── services/               # API service clients
│   │   └── utils/                  # Helper functions and constants
│   └── public/                     # Static assets
├── docker-compose.yml              # Multi-service container orchestration
├── Dockerfile                      # Backend containerization
├── requirements.txt                # Python backend dependencies
├── .env                            # Environment variables template
├── init_db.py                      # Database initializer with sample equipment
├── verify_setup.py                 # Setup verification script
├── create_complete_demo.py         # Complete demo data and model file generator
├── README.md                       # This file
├── FAQ.txt                         # 15 interview preparation Q&A
├── PROJECT_SUMMARY.md              # CV value proposition document
├── INTERVIEW_TALKING_POINTS.md     # Detailed talking points by question category
└── Industrial_Predictive_Maintenance_System.pptx # 12-slide professional presentation
```

---

## 🚀 Getting Started (For Demonstration)

### Option 1: Quick Start with Docker (Recommended)
```bash
# Clone and navigate
git clone <repository-url>
cd industrial-predictive-maintenance

# Start all services
docker-compose up --build

# Access the system:
# Backend API: http://localhost:8000
# Frontend Dashboard: http://localhost:3000
# API Documentation: http://localhost:8000/docs
```

### Option 2: Manual Setup (For Development)
```bash
# Clone and navigate
git clone <repository-url>
cd industrial-predictive-maintenance

# Set up Python environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
cd web_app && npm install && cd ..

# Configure environment
cp .env.example .env
# Edit .env with your settings (SQLite used by default for easy setup)

# Initialize database
python init_db.py

# Start backend
uvicorn src.main:app --reload

# Start frontend (in new terminal)
cd web_app && npm start
```

### Option 3: Generate Complete Demo Data & Models
```bash
# Create sample data and model file structure
python create_complete_demo.py

# Verify setup
python verify_setup.py

# Then proceed with Option 2 above to run the system
```

---

## 📈 Sample API Endpoints

### Equipment Management
- `GET /api/v1/equipment/` - List all equipment
- `GET /api/v1/equipment/{id}` - Get equipment details
- `POST /api/v1/equipment/` - Add new equipment

### Predictions & Monitoring
- `POST /api/v1/predictions/predict` - Generate failure prediction
- `GET /api/v1/predictions/latest/{equipment_id}` - Get latest prediction
- `GET /api/v1/predictions/{equipment_id}/history` - Prediction history

### Explainable AI
- `GET /api/v1/explainability/explain/{prediction_id}` - SHAP explanation
- `GET /api/v1/explainability/global` - Global feature importance

### Root Cause Analysis
- `POST /api/v1/root-cause/analyze/{equipment_id}` - FFT fault analysis
- `GET /api/v1/root-cause/history/{equipment_id}` - Analysis history

### Model Monitoring
- `GET /api/v1/model-monitoring/performance` - Current performance metrics
- `POST /api/v1/model-monitoring/trigger-retraining` - Trigger retraining
- `GET /api/v1/model-monitoring/drift-report` - Concept drift analysis

### Alerts & Maintenance
- `GET /api/v1/alerts/` - Get active alerts
- `POST /api/v1/maintenance/schedule` - Schedule maintenance task
- `GET /api/v1/maintenance/history/{equipment_id}` - Maintenance history

---

## 🧪 Sample Data Characteristics

The included `sample_sensor_data.csv` contains:
- **1,000 rows** of simulated industrial sensor readings
- **5 equipment units** with IDs 1-5 (pump, conveyor, press, compressor, cooling tower)
- **7-day time range** with 5-minute sampling intervals
- **6 sensor channels**: temperature, vibration, pressure, current, voltage, and timestamp
- **5% anomaly rate** with realistic fault signatures injected
- **Normal operating ranges** based on typical industrial equipment specifications
- **Correlated anomalies**: e.g., vibration spikes with temperature increases for bearing faults

### Data Format
```csv
timestamp,equipment_id,temperature,vibration,pressure,current,voltage
2026-08-12T10:00:00,1,72.5,1.2,35.8,14.2,230.5
2026-08-12T10:05:00,1,73.1,1.5,36.2,14.5,231.0
...
```

---

## 📊 Performance & Validation

### Model Architecture Validation
- **Ensemble Approach**: Combines complementary model strengths
- **Temporal + Feature-Based**: LSTM captures sequences, tree-based models handle feature interactions
- **Robust to Noise**: Ensemble reduces individual model variance
- **Interpretable**: Feature importance from tree models + SHAP values

### Data Quality Measures
- **Realistic Simulation**: Based on actual industrial sensor characteristics
- **Anomaly Injection**: Known fault patterns for validation
- **Temporal Consistency**: Proper time-series relationships maintained
- **Equipment-Specific Baselines**: Each unit has unique normal operating ranges

### System Reliability Features
- **Graceful Degradation**: If ML services fail, system falls back to statistical thresholds
- **Data Validation**: Comprehensive input validation at API boundaries
- **Error Handling**: Structured exception handling with logging
- **Health Checks**: Endpoint for monitoring system component status

---

## 🎓 Learning Outcomes & Skills Demonstrated

### Technical Skills
1. **End-to-End MLOps Pipeline**: From data ingestion to model monitoring
2. **Deep Learning Implementation**: LSTM for industrial time-series data
3. **Ensemble Methods**: Combining multiple ML approaches for robustness
4. **Explainable AI**: SHAP values for model interpretability in high-stakes domains
5. **Full-Stack Development**: FastAPI backend + React frontend with real-time capabilities
6. **Industrial Protocol Integration**: Modbus TCP and OPC-UA readiness
7. **DevOps Practices**: Containerization, CI/CD, and environment management
8. **Time-Series Engineering**: Feature extraction, windowing, and temporal analysis
9. **Signal Processing**: FFT application for fault frequency detection
10. **Edge Computing Concepts**: Local preprocessing for bandwidth optimization

### Professional Skills
1. **Requirements Analysis**: Translating industrial needs into technical specifications
2. **System Design**: Modular, extensible architecture with clear separation of concerns
3. **Documentation**: Comprehensive technical documentation and user guides
4. **Presentation Skills**: Professional slide deck and interview preparation materials
5. **Problem Solving**: Addressing challenges like data scarcity, model trust, and deployment constraints
6. **Domain Knowledge Application**: Bridging AI theory with industrial practice
7. **Quality Focus**: Attention to detail in code structure, naming conventions, and best practices

---

## 💼 CV Impact & Interview Talking Points

This project significantly enhances your resume by demonstrating:

### 🎯 **Perfect Background Alignment**
> "My Industrial Networks & AI education uniquely positioned me to bridge OT/IT gaps in this predictive maintenance system. I leveraged my protocol knowledge for Modbus/OPC-UA readiness and applied deep learning specifically to temporal sensor data patterns."

### 🚀 **Beyond Academic Projects**
> "Unlike typical classroom projects, this implements a complete MLOps lifecycle – not just model training, but also data pipelines, monitoring, explainability, and deployment considerations essential for production industrial systems."

### 🔍 **Addressing Industrial AI Challenges**
> "I specifically tackled the 'black box' problem by integrating SHAP explainability, which is crucial for gaining maintenance technician trust in AI-driven recommendations. The system also includes edge computing considerations for bandwidth-constrained industrial environments."

### 📈 **Technical Depth Demonstration**
> "The ensemble approach shows understanding that no single model solves all problems: LSTM captures temporal dependencies traditional ML misses, while tree-based models provide feature importance and handle non-linear relationships better than neural networks alone."

### 🛠️ **Production-Ready Mindset**
> "I designed with operational realities in mind: model performance monitoring for drift detection, automated retraining triggers, version control for rollbacks, and extensible architecture for adding new sensors or protocols without rewriting core logic."

### 💡 **Innovation Within Constraints**
> "Working with simulated data (appropriate when real industrial datasets aren't accessible), I created realistic data generators that inject physically meaningful anomalies, allowing validation of the complete pipeline while being transparent about the data source."

### 🎓 **Continuous Learning Evidence**
> "This project integrates knowledge from multiple domains: deep learning courses (LSTM), industrial networks (protocols), full-stack web development, databases (time-series optimization), and signal processing (FFT) – demonstrating ability to synthesize cross-disciplinary knowledge."

---

## 📄 Included Documentation

1. **README.md** - This comprehensive technical guide
2. **FAQ.txt** - 15 detailed interview questions and answers covering:
   - Technical architecture decisions
   - ML approach and validation
   - Industrial integration strategies
   - Explainability and edge computing
   - Model monitoring and MLOps
   - Challenges, lessons learned, and future enhancements
3. **PROJECT_SUMMARY.md** - Executive summary explaining CV value and relevance to your background
4. **INTERVIEW_TALKING_POINTS.md** - Detailed preparation guide organized by question category
5. **Industrial_Predictive_Maintenance_System.pptx** - 12-slide professional presentation for interviews or technical reviews

---

## � lymphocytesFuture Enhancements (For Continued Development)

### Short-Term (0-3 months)
- Connect to actual Modbus PLC simulator (e.g., ModbusPal or PLCSIM)
- Implement JWT authentication and role-based access control
- Add HTTPS/TLS encryption for secure communications
- Create automated baseline retraining schedules
- Develop CMMS integration (e.g., simple webhook to create work orders)

### Medium-Term (3-6 months)
- Deploy to Kubernetes with Helm charts and monitoring
- Add Prometheus/Grafana for system metrics visualization
- Implement model A/B testing framework for production deployments
- Add LIME explanations as alternative to SHAP for comparison
- Create industrial protocol plugin system for easy extension

### Long-Term (6+ months)
- Integrate with actual SCADA systems for live data
- Add computer vision for visual inspection complement
- Implement digital twin capabilities for simulation-based optimization
- Add augmented reality maintenance guidance integration
- Develop multi-site fleet management capabilities

---

## 📞 Contact & Support

For questions about this system, implementation details, or to discuss how it applies to specific industrial use cases, please refer to:
- **PROJECT_SUMMARY.md** - For quick value proposition
- **INTERVIEW_TALKING_POINTS.md** - For detailed technical discussion preparation
- **FAQ.txt** - For specific technical questions and design rationales
- **Source Code Comments** - For implementation details throughout the codebase

---

**This system represents a genuine, production-ready implementation that showcases your ability to deliver end-to-end AI solutions for industrial applications – exactly what employers in the Industrial AI, IIoT, and Manufacturing Technology sectors seek.**

*Last Updated: August 19, 2026*