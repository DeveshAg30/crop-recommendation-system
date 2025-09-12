"""
API routes for Crop Recommendation System
"""

import sys
from pathlib import Path
from flask import Blueprint, request, jsonify
from typing import Dict, Any
import traceback

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from backend.models.crop_predictor import CropRecommendationModel
from backend.utils.logger import setup_logger

logger = setup_logger(__name__)

# Create Blueprint for API routes
api_bp = Blueprint('api', __name__)

# Global model instance
model = CropRecommendationModel()

@api_bp.route('/predict', methods=['POST'])
def predict_crop():
    """
    Predict the best crop based on soil and environmental parameters
    
    Expected JSON payload:
    {
        "N": 90,
        "P": 42,
        "K": 43,
        "temperature": 20.87,
        "humidity": 82.00,
        "ph": 6.50,
        "rainfall": 202.93
    }
    """
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }), 400
        
        # Validate data types
        for field in required_fields:
            try:
                data[field] = float(data[field])
            except (ValueError, TypeError):
                return jsonify({
                    'error': f'Invalid data type for field: {field}',
                    'expected': 'numeric value'
                }), 400
        
        # Make prediction
        prediction_result = model.predict_crop(data)
        
        return jsonify({
            'success': True,
            'prediction': prediction_result
        })
        
    except ValueError as e:
        logger.error(f"Validation error in prediction: {e}")
        return jsonify({
            'error': str(e),
            'success': False
        }), 400
        
    except Exception as e:
        logger.error(f"Unexpected error in prediction: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'error': 'Internal server error',
            'success': False
        }), 500

@api_bp.route('/model/info', methods=['GET'])
def get_model_info():
    """
    Get information about the current model
    """
    try:
        info = model.get_model_info()
        return jsonify({
            'success': True,
            'model_info': info
        })
        
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        return jsonify({
            'error': str(e),
            'success': False
        }), 500

@api_bp.route('/model/features', methods=['GET'])
def get_feature_importance():
    """
    Get feature importance from the trained model
    """
    try:
        importance = model.get_feature_importance()
        return jsonify({
            'success': True,
            'feature_importance': importance
        })
        
    except ValueError as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 400
        
    except Exception as e:
        logger.error(f"Error getting feature importance: {e}")
        return jsonify({
            'error': 'Internal server error',
            'success': False
        }), 500

@api_bp.route('/model/train', methods=['POST'])
def train_model():
    """
    Train or retrain the model
    
    Optional JSON payload:
    {
        "hyperparameter_tuning": true
    }
    """
    try:
        data = request.get_json() or {}
        hyperparameter_tuning = data.get('hyperparameter_tuning', False)
        
        logger.info(f"Starting model training with hyperparameter tuning: {hyperparameter_tuning}")
        
        # This could take a while, so we might want to make this async in production
        training_results = model.train_model(hyperparameter_tuning=hyperparameter_tuning)
        
        return jsonify({
            'success': True,
            'message': 'Model training completed successfully',
            'training_results': training_results
        })
        
    except Exception as e:
        logger.error(f"Error training model: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'error': str(e),
            'success': False
        }), 500

@api_bp.route('/crops', methods=['GET'])
def get_available_crops():
    """
    Get list of all crops that the model can predict
    """
    try:
        model_info = model.get_model_info()
        
        if model_info.get('status') != 'trained':
            return jsonify({
                'error': 'Model not trained',
                'success': False
            }), 400
        
        # Load preprocessors to get class names
        from backend.data_processing.preprocessor import CropDataPreprocessor
        preprocessor = CropDataPreprocessor()
        _, label_encoder = preprocessor.load_preprocessors()
        
        crops = list(label_encoder.classes_)
        
        return jsonify({
            'success': True,
            'crops': crops,
            'total_crops': len(crops)
        })
        
    except FileNotFoundError:
        return jsonify({
            'error': 'Model or preprocessors not found. Please train the model first.',
            'success': False
        }), 400
        
    except Exception as e:
        logger.error(f"Error getting available crops: {e}")
        return jsonify({
            'error': 'Internal server error',
            'success': False
        }), 500

@api_bp.route('/validate', methods=['POST'])
def validate_input():
    """
    Validate input parameters without making a prediction
    
    Expected JSON payload: same as /predict endpoint
    """
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        missing_fields = [field for field in required_fields if field not in data]
        
        validation_results = {
            'valid': len(missing_fields) == 0,
            'missing_fields': missing_fields,
            'required_fields': required_fields
        }
        
        # Validate data types and ranges if all fields are present
        if validation_results['valid']:
            type_errors = []
            range_warnings = []
            
            # Define reasonable ranges for each parameter
            ranges = {
                'N': (0, 200),      # Nitrogen (mg/kg)
                'P': (0, 150),      # Phosphorus (mg/kg)
                'K': (0, 250),      # Potassium (mg/kg)
                'temperature': (0, 50),  # Temperature (°C)
                'humidity': (0, 100),    # Humidity (%)
                'ph': (3, 10),      # pH
                'rainfall': (0, 500) # Rainfall (mm)
            }
            
            for field in required_fields:
                try:
                    value = float(data[field])
                    min_val, max_val = ranges[field]
                    
                    if value < min_val or value > max_val:
                        range_warnings.append({
                            'field': field,
                            'value': value,
                            'expected_range': f'{min_val}-{max_val}',
                            'message': f'{field} value {value} is outside typical range'
                        })
                        
                except (ValueError, TypeError):
                    type_errors.append({
                        'field': field,
                        'value': data[field],
                        'expected': 'numeric value'
                    })
            
            validation_results['type_errors'] = type_errors
            validation_results['range_warnings'] = range_warnings
            validation_results['valid'] = len(type_errors) == 0
        
        return jsonify({
            'success': True,
            'validation': validation_results
        })
        
    except Exception as e:
        logger.error(f"Error in input validation: {e}")
        return jsonify({
            'error': 'Internal server error',
            'success': False
        }), 500

@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for the API
    """
    return jsonify({
        'status': 'healthy',
        'service': 'crop-recommendation-api',
        'endpoints': {
            'POST /api/predict': 'Make crop prediction',
            'GET /api/model/info': 'Get model information',
            'GET /api/model/features': 'Get feature importance',
            'POST /api/model/train': 'Train model',
            'GET /api/crops': 'Get available crops',
            'POST /api/validate': 'Validate input parameters'
        }
    })

@api_bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors for API routes"""
    return jsonify({
        'error': 'API endpoint not found',
        'success': False
    }), 404

@api_bp.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors for API routes"""
    return jsonify({
        'error': 'HTTP method not allowed for this endpoint',
        'success': False
    }), 405
