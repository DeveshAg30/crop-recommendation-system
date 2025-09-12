# 🌾 Crop Recommendation System

An AI/ML-powered web application that provides intelligent crop recommendations based on soil and environmental conditions. Built with Flask, scikit-learn, and modern web technologies.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-v2.3+-green.svg)
![scikit-learn](https://img.shields.io/badge/scikit--learn-v1.3+-orange.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 Features

- **AI-Powered Predictions**: Uses Random Forest classifier trained on agricultural data
- **Web Interface**: Clean, responsive web UI accessible from any device
- **Real-time Validation**: Input validation with helpful feedback
- **Multiple Predictions**: Shows top 3 crop recommendations with confidence scores
- **REST API**: Complete API for integration with other systems
- **Data Visualization**: Visual confidence indicators and result summaries

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Development](#development)
- [Contributing](#contributing)
- [License](#license)

## ⚡ Quick Start

### Prerequisites

- Python 3.8+
- pip package manager
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd crop-recommendation-system
```

### 2. Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\\Scripts\\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Kaggle API (Optional)

To download the dataset automatically:

1. Go to https://www.kaggle.com/account
2. Create API token and download `kaggle.json`
3. Place it in `~/.kaggle/kaggle.json` (or set environment variables)
4. Set permissions: `chmod 600 ~/.kaggle/kaggle.json`

### 5. Run the Application

```bash
# Start the Flask application
python backend/app.py
```

Visit http://localhost:5000 in your browser.

## 🔧 Installation

### Detailed Setup

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd crop-recommendation-system
   python -m venv venv
   source venv/bin/activate  # or venv\\Scripts\\activate on Windows
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Kaggle API** (for dataset download)
   ```bash
   # Option 1: Place kaggle.json file
   mkdir ~/.kaggle
   cp path/to/kaggle.json ~/.kaggle/
   chmod 600 ~/.kaggle/kaggle.json
   
   # Option 2: Set environment variables
   export KAGGLE_USERNAME="your_username"
   export KAGGLE_KEY="your_api_key"
   ```

4. **Download and Process Data**
   ```bash
   # Download dataset
   python -c "from backend.data_processing.data_downloader import CropDataDownloader; CropDataDownloader().download_dataset()"
   
   # Process and prepare training data
   python -c "from backend.data_processing.preprocessor import CropDataPreprocessor; CropDataPreprocessor().prepare_training_data()"
   ```

5. **Train the Model**
   ```bash
   python -c "from backend.models.crop_predictor import CropRecommendationModel; CropRecommendationModel().train_model()"
   ```

## 📖 Usage

### Web Interface

1. **Start the application**
   ```bash
   python backend/app.py
   ```

2. **Open your browser** and navigate to http://localhost:5000

3. **Enter soil and environmental data**:
   - Nitrogen (N): 0-200 mg/kg
   - Phosphorus (P): 0-150 mg/kg
   - Potassium (K): 0-250 mg/kg
   - Temperature: 0-50°C
   - Humidity: 0-100%
   - pH Level: 3-10
   - Rainfall: 0-500mm

4. **Get recommendations** with confidence scores and alternative suggestions

### Command Line Usage

```python
from backend.models.crop_predictor import CropRecommendationModel

model = CropRecommendationModel()

# Example prediction
sample_data = {
    'N': 90, 'P': 42, 'K': 43,
    'temperature': 20.87, 'humidity': 82.00,
    'ph': 6.50, 'rainfall': 202.93
}

result = model.predict_crop(sample_data)
print(f"Recommended crop: {result['predicted_crop']}")
print(f"Confidence: {result['confidence']:.2f}")
```

## 🔌 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "crop-recommendation-api"
}
```

#### 2. Crop Prediction
```http
POST /api/predict
Content-Type: application/json

{
  "N": 90,
  "P": 42,
  "K": 43,
  "temperature": 20.87,
  "humidity": 82.00,
  "ph": 6.50,
  "rainfall": 202.93
}
```

**Response:**
```json
{
  "success": true,
  "prediction": {
    "predicted_crop": "rice",
    "confidence": 0.85,
    "top_predictions": [
      {"crop": "rice", "probability": 0.85},
      {"crop": "wheat", "probability": 0.10},
      {"crop": "corn", "probability": 0.05}
    ],
    "input_data": {...}
  }
}
```

#### 3. Input Validation
```http
POST /api/validate
Content-Type: application/json

{
  "N": 90,
  "P": 42,
  ...
}
```

#### 4. Available Crops
```http
GET /api/crops
```

#### 5. Model Information
```http
GET /api/model/info
```

#### 6. Feature Importance
```http
GET /api/model/features
```

#### 7. Train Model
```http
POST /api/model/train
Content-Type: application/json

{
  "hyperparameter_tuning": false
}
```

### Error Responses

```json
{
  "success": false,
  "error": "Description of the error"
}
```

## 📁 Project Structure

```
crop-recommendation-system/
├── backend/
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py          # Flask API routes
│   ├── models/
│   │   ├── __init__.py
│   │   └── crop_predictor.py  # ML model implementation
│   ├── data_processing/
│   │   ├── __init__.py
│   │   ├── data_downloader.py # Kaggle dataset downloader
│   │   └── preprocessor.py    # Data preprocessing
│   ├── utils/
│   │   ├── __init__.py
│   │   └── logger.py          # Logging utilities
│   ├── __init__.py
│   └── app.py                 # Flask application
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   │   └── styles.css     # Responsive CSS styles
│   │   ├── js/
│   │   │   └── main.js        # Frontend JavaScript
│   │   └── images/            # Static images
│   └── templates/
│       └── index.html         # Main HTML template
├── data/
│   ├── raw/                   # Raw datasets
│   ├── processed/             # Processed data and models
│   └── models/                # Trained ML models
├── config/
│   └── kaggle_setup.md        # Kaggle API setup guide
├── docs/                      # Additional documentation
├── tests/                     # Test files
├── logs/                      # Application logs
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## 🛠️ Development

### Setting Up Development Environment

1. **Clone and install in development mode**
   ```bash
   git clone <repository-url>
   cd crop-recommendation-system
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run in development mode**
   ```bash
   export FLASK_ENV=development
   python backend/app.py
   ```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/test_model.py
```

### Code Quality

```bash
# Format code
black backend/ frontend/

# Check code style
flake8 backend/

# Type checking (if using type hints)
mypy backend/
```

### Adding New Features

1. **ML Model Improvements**
   - Modify `backend/models/crop_predictor.py`
   - Add new algorithms or ensemble methods
   - Update preprocessing in `backend/data_processing/preprocessor.py`

2. **API Enhancements**
   - Add new routes in `backend/api/routes.py`
   - Update documentation
   - Add tests

3. **Frontend Features**
   - Update `frontend/templates/index.html`
   - Add styles in `frontend/static/css/styles.css`
   - Enhance functionality in `frontend/static/js/main.js`

## 📊 Model Information

### Dataset
- **Source**: Kaggle Crop Recommendation Dataset
- **Records**: ~2,200 samples
- **Features**: 7 input features (N, P, K, temperature, humidity, pH, rainfall)
- **Target**: 22 different crop types

### Machine Learning Pipeline
1. **Data Loading**: Automated download from Kaggle
2. **Preprocessing**: StandardScaler for features, LabelEncoder for targets
3. **Model Training**: Random Forest Classifier with optional hyperparameter tuning
4. **Evaluation**: Cross-validation and test set evaluation
5. **Persistence**: Model and preprocessors saved using joblib

### Performance Metrics
- Accuracy: ~99% on test set
- Cross-validation: 5-fold CV with stratification
- Feature importance ranking available via API

## 🔐 Environment Variables

Create a `.env` file for configuration:

```env
# Kaggle API (optional)
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_api_key

# Flask configuration
SECRET_KEY=your-secret-key
FLASK_ENV=development

# Logging
LOG_LEVEL=INFO
```

## 🐳 Docker Support

### Using Docker

```bash
# Build image
docker build -t crop-recommendation .

# Run container
docker run -p 5000:5000 crop-recommendation
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🚀 Deployment

### Production Deployment

1. **Set environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-secure-secret-key
   ```

2. **Use production WSGI server**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
   ```

3. **Set up reverse proxy** (nginx example)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Heroku Deployment

1. Create `Procfile`:
   ```
   web: gunicorn backend.app:app
   ```

2. Deploy:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Contribution Guidelines

- Follow PEP 8 style guide for Python code
- Add tests for new features
- Update documentation as needed
- Use meaningful commit messages

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - *Initial work* - [YourGitHub](https://github.com/yourusername)

## 🙏 Acknowledgments

- Kaggle for the Crop Recommendation Dataset
- scikit-learn community for ML tools
- Flask community for web framework
- All contributors and supporters

## 📞 Support

For support, email your-email@example.com or create an issue on GitHub.

---

**Built with ❤️ for better farming and sustainable agriculture**