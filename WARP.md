# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is a **Crop Recommendation System** - an AI/ML-powered Flask web application that provides intelligent crop recommendations based on soil and environmental conditions. It uses scikit-learn's Random Forest classifier trained on agricultural data from Kaggle.

## Key Architecture Components

### Backend Architecture (Flask + ML Pipeline)
- **Flask Application**: `backend/app.py` - main application with factory pattern
- **API Layer**: `backend/api/routes.py` - RESTful endpoints for predictions and model management
- **ML Pipeline**: 
  - Data processing: `backend/data_processing/` (Kaggle downloader, preprocessor)
  - Model (referenced but file missing): `backend/models/crop_predictor.py` - ML model implementation
- **Utilities**: `backend/utils/logger.py` - centralized logging

### Frontend (Vanilla JS + CSS)
- **Single Page Application**: `frontend/templates/index.html` with responsive design
- **Interactive Features**: `frontend/static/js/main.js` - form validation, API calls, results display
- **Styling**: `frontend/static/css/styles.css` - comprehensive responsive CSS

### Data Pipeline
- **Source**: Kaggle Crop Recommendation Dataset (~2,200 samples, 22 crops)
- **Features**: N, P, K (nutrients), temperature, humidity, pH, rainfall
- **Processing**: StandardScaler for features, LabelEncoder for crops
- **Storage**: `data/` directory with raw, processed, and models subdirectories

## Essential Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate     # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Data Pipeline and Model Training
```bash
# Download dataset (requires Kaggle API setup)
python -c "from backend.data_processing.data_downloader import CropDataDownloader; CropDataDownloader().download_dataset()"

# Process training data
python -c "from backend.data_processing.preprocessor import CropDataPreprocessor; CropDataPreprocessor().prepare_training_data()"

# Train the model (NOTE: crop_predictor.py appears to be missing)
python -c "from backend.models.crop_predictor import CropRecommendationModel; CropRecommendationModel().train_model()"
```

### Running the Application
```bash
# Development mode
export FLASK_ENV=development  # On macOS/Linux
python backend/app.py

# Production mode with Gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 backend.app:app
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/test_api.py

# Run API tests specifically
pytest tests/test_api.py::TestAPIEndpoints
```

### Code Quality
```bash
# Format code
black backend/ 

# Check code style
flake8 backend/

# Type checking (if type hints added)
mypy backend/
```

### Docker Deployment
```bash
# Build and run with Docker
docker build -t crop-recommendation .
docker run -p 5000:5000 crop-recommendation

# Using Docker Compose
docker-compose up -d
```

## API Architecture

### Core Endpoints
- `POST /api/predict` - Main crop prediction (requires all 7 parameters)
- `POST /api/validate` - Input validation without prediction
- `GET /api/model/info` - Model status and metadata
- `GET /api/model/features` - Feature importance rankings
- `POST /api/model/train` - Retrain model (with optional hyperparameter tuning)
- `GET /api/crops` - List of all predictable crops
- `GET /api/health` - API health check

### Request Format
All prediction requests expect JSON with these required fields:
```json
{
  "N": 90,           // Nitrogen (0-200 mg/kg)
  "P": 42,           // Phosphorus (0-150 mg/kg) 
  "K": 43,           // Potassium (0-250 mg/kg)
  "temperature": 20.87,  // Temperature (0-50°C)
  "humidity": 82.00,     // Humidity (0-100%)
  "ph": 6.50,           // pH level (3-10)
  "rainfall": 202.93    // Rainfall (0-500mm)
}
```

### Response Format
```json
{
  "success": true,
  "prediction": {
    "predicted_crop": "rice",
    "confidence": 0.85,
    "top_predictions": [
      {"crop": "rice", "probability": 0.85},
      {"crop": "wheat", "probability": 0.10}
    ],
    "input_data": {...}
  }
}
```

## Development Patterns

### Error Handling
- All API endpoints use consistent error response format
- Comprehensive input validation with specific error messages
- Graceful degradation when model is not trained
- Logging of all errors with stack traces

### Configuration Management
- Environment variables via `.env` file (use `.env.template` as guide)
- Flask configuration supports development/production modes
- Kaggle API credentials via file or environment variables

### Frontend-Backend Integration
- CORS enabled for cross-origin requests
- Async JavaScript with fetch API
- Real-time input validation on frontend
- Loading states and toast notifications for UX

## Key Files to Modify

### Adding New ML Features
- **Model Logic**: `backend/models/crop_predictor.py` (currently missing - needs to be created)
- **Data Processing**: `backend/data_processing/preprocessor.py` - modify feature engineering
- **API Endpoints**: `backend/api/routes.py` - add new prediction endpoints

### Frontend Enhancements  
- **UI Components**: `frontend/templates/index.html` - HTML structure
- **Interactions**: `frontend/static/js/main.js` - JavaScript functionality  
- **Styling**: `frontend/static/css/styles.css` - responsive design

### Testing and Quality
- **API Tests**: `tests/test_api.py` - comprehensive endpoint testing
- **Add Model Tests**: Create `tests/test_model.py` for ML pipeline testing
- **Integration Tests**: Test full prediction workflow

## Important Notes

### Missing Critical Component
The `backend/models/crop_predictor.py` file is referenced throughout the codebase but appears to be missing. This file should contain the `CropRecommendationModel` class with methods like:
- `train_model()` - Train Random Forest classifier
- `predict_crop()` - Make predictions
- `get_model_info()` - Model metadata
- `get_feature_importance()` - Feature rankings

### Kaggle API Setup Required
The system depends on Kaggle API for dataset download. Ensure:
1. `kaggle.json` is in `~/.kaggle/` directory with proper permissions (600)
2. Or set `KAGGLE_USERNAME` and `KAGGLE_KEY` environment variables

### Production Considerations
- Use environment variables for sensitive configuration
- Set up proper logging with log rotation
- Configure proper CORS policies for production domains
- Use Gunicorn or similar WSGI server for production deployment
- Consider Redis for caching model predictions

## Common Workflows

### First-Time Setup
1. Clone repository and set up virtual environment
2. Install dependencies with `pip install -r requirements.txt`  
3. Configure Kaggle API credentials
4. Download and process dataset
5. Train the model (once crop_predictor.py is available)
6. Run application with `python backend/app.py`

### Development Cycle
1. Make code changes
2. Run tests with `pytest`
3. Check code quality with `black` and `flake8`
4. Test API endpoints manually or with provided examples
5. Update frontend if API changes were made

### Debugging Issues
- Check logs in `logs/` directory
- Verify model training status via `/api/model/info`
- Test individual components with example scripts in `examples/`
- Use API health checks to verify service connectivity