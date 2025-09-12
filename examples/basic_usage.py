#!/usr/bin/env python3
"""
Basic Usage Example for Crop Recommendation System

This script demonstrates how to use the crop recommendation system
both programmatically and via API calls.
"""

import sys
import requests
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Sample data for different scenarios
SAMPLE_DATA = {
    'rice_optimal': {
        'N': 80, 'P': 40, 'K': 40,
        'temperature': 25, 'humidity': 80,
        'ph': 6.0, 'rainfall': 200
    },
    'wheat_optimal': {
        'N': 50, 'P': 30, 'K': 30,
        'temperature': 20, 'humidity': 65,
        'ph': 6.5, 'rainfall': 100
    },
    'corn_optimal': {
        'N': 90, 'P': 50, 'K': 50,
        'temperature': 22, 'humidity': 70,
        'ph': 6.2, 'rainfall': 150
    },
    'cotton_optimal': {
        'N': 120, 'P': 60, 'K': 60,
        'temperature': 28, 'humidity': 75,
        'ph': 6.8, 'rainfall': 180
    }
}


def example_direct_model_usage():
    """
    Example of using the model directly (requires trained model)
    """
    print("=" * 60)
    print("EXAMPLE 1: Direct Model Usage")
    print("=" * 60)
    
    try:
        from backend.models.crop_predictor import CropRecommendationModel
        
        model = CropRecommendationModel()
        
        # Check if model is available
        model_info = model.get_model_info()
        if model_info.get('status') != 'trained':
            print("❌ Model not trained yet. Please train the model first.")
            print("   Run: python -c \"from backend.models.crop_predictor import CropRecommendationModel; CropRecommendationModel().train_model()\"")
            return
        
        # Make predictions for each sample
        for crop_name, data in SAMPLE_DATA.items():
            print(f"\n🌱 Testing {crop_name.replace('_', ' ').title()}:")
            print(f"   Input: {data}")
            
            try:
                result = model.predict_crop(data)
                predicted_crop = result['predicted_crop']
                confidence = result['confidence']
                
                print(f"   Prediction: {predicted_crop} ({confidence:.2%} confidence)")
                
                # Show top 3 predictions
                print("   Top 3 predictions:")
                for i, pred in enumerate(result['top_predictions'][:3], 1):
                    print(f"     {i}. {pred['crop']} - {pred['probability']:.2%}")
                
                # Check if prediction matches expected (for optimal samples)
                expected_crop = crop_name.split('_')[0]
                if predicted_crop.lower() == expected_crop.lower():
                    print("   ✅ Prediction matches expected crop!")
                else:
                    print(f"   ⚠️  Predicted {predicted_crop}, expected {expected_crop}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
                
    except ImportError as e:
        print(f"❌ Cannot import model: {e}")
        print("   Make sure you're running from the project directory")


def example_api_usage(base_url="http://localhost:5000"):
    """
    Example of using the system via API calls
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 2: API Usage")
    print("=" * 60)
    
    # Test API health
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ API is healthy and accessible")
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return
    except requests.RequestException as e:
        print(f"❌ Cannot connect to API at {base_url}")
        print(f"   Error: {e}")
        print("   Make sure the Flask app is running: python backend/app.py")
        return
    
    # Test predictions via API
    for crop_name, data in list(SAMPLE_DATA.items())[:2]:  # Test first 2 samples
        print(f"\n🌐 API Test - {crop_name.replace('_', ' ').title()}:")
        print(f"   Sending: {data}")
        
        try:
            response = requests.post(
                f"{base_url}/api/predict",
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    prediction = result['prediction']
                    print(f"   ✅ Success: {prediction['predicted_crop']} ({prediction['confidence']:.2%})")
                    print(f"   Top crops: {[p['crop'] for p in prediction['top_predictions'][:3]]}")
                else:
                    print(f"   ❌ API returned error: {result.get('error', 'Unknown error')}")
            else:
                print(f"   ❌ HTTP error: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error details: {error_data}")
                except:
                    print(f"   Response: {response.text}")
                    
        except requests.RequestException as e:
            print(f"   ❌ Request failed: {e}")


def example_input_validation(base_url="http://localhost:5000"):
    """
    Example of input validation via API
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Input Validation")
    print("=" * 60)
    
    # Test cases: valid and invalid data
    test_cases = [
        {
            'name': 'Valid Input',
            'data': SAMPLE_DATA['rice_optimal'],
            'expected': 'valid'
        },
        {
            'name': 'Missing Fields',
            'data': {'N': 90, 'P': 42},  # Missing required fields
            'expected': 'invalid'
        },
        {
            'name': 'Out of Range Values',
            'data': {
                'N': 300,  # Too high
                'P': -10,  # Too low
                'K': 43,
                'temperature': 20.87,
                'humidity': 82.00,
                'ph': 6.50,
                'rainfall': 202.93
            },
            'expected': 'warnings'
        },
        {
            'name': 'Invalid Data Types',
            'data': {
                'N': 'not_a_number',
                'P': 42,
                'K': 43,
                'temperature': 20.87,
                'humidity': 82.00,
                'ph': 6.50,
                'rainfall': 202.93
            },
            'expected': 'invalid'
        }
    ]
    
    try:
        for test_case in test_cases:
            print(f"\n🔍 Testing: {test_case['name']}")
            print(f"   Data: {test_case['data']}")
            
            try:
                response = requests.post(
                    f"{base_url}/api/validate",
                    json=test_case['data'],
                    headers={'Content-Type': 'application/json'},
                    timeout=5
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result['success']:
                        validation = result['validation']
                        
                        if validation['valid']:
                            print("   ✅ Input is valid")
                            if validation.get('range_warnings'):
                                print(f"   ⚠️  Range warnings: {len(validation['range_warnings'])}")
                        else:
                            print("   ❌ Input is invalid")
                            if validation.get('missing_fields'):
                                print(f"   Missing: {validation['missing_fields']}")
                            if validation.get('type_errors'):
                                print(f"   Type errors: {len(validation['type_errors'])}")
                    else:
                        print(f"   ❌ Validation failed: {result.get('error')}")
                else:
                    print(f"   ❌ HTTP error: {response.status_code}")
                    
            except requests.RequestException as e:
                print(f"   ❌ Request failed: {e}")
                
    except Exception as e:
        print(f"❌ Validation testing failed: {e}")


def example_model_info(base_url="http://localhost:5000"):
    """
    Example of getting model information
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Model Information")
    print("=" * 60)
    
    endpoints = [
        ('/api/model/info', 'Model Info'),
        ('/api/model/features', 'Feature Importance'),
        ('/api/crops', 'Available Crops')
    ]
    
    for endpoint, description in endpoints:
        print(f"\n📊 {description}:")
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    # Pretty print the relevant data
                    if 'model_info' in result:
                        info = result['model_info']
                        print(f"   Status: {info.get('status', 'Unknown')}")
                        print(f"   Model Type: {info.get('model_type', 'Unknown')}")
                        print(f"   Features: {info.get('n_features', 'Unknown')}")
                    elif 'feature_importance' in result:
                        importance = result['feature_importance']
                        print("   Feature Importance (top 5):")
                        for i, (feature, score) in enumerate(list(importance.items())[:5], 1):
                            print(f"     {i}. {feature}: {score:.4f}")
                    elif 'crops' in result:
                        crops = result['crops']
                        print(f"   Total crops: {result.get('total_crops', len(crops))}")
                        print(f"   Sample crops: {crops[:10]}{'...' if len(crops) > 10 else ''}")
                else:
                    print(f"   ❌ Error: {result.get('error', 'Unknown error')}")
            else:
                print(f"   ❌ HTTP error: {response.status_code}")
                
        except requests.RequestException as e:
            print(f"   ❌ Request failed: {e}")


def main():
    """
    Main function to run all examples
    """
    print("🌾 Crop Recommendation System - Usage Examples")
    print("=" * 60)
    
    # Example 1: Direct model usage
    example_direct_model_usage()
    
    # Example 2-4: API usage (only if API is available)
    api_url = "http://localhost:5000"
    try:
        response = requests.get(f"{api_url}/health", timeout=2)
        if response.status_code == 200:
            example_api_usage(api_url)
            example_input_validation(api_url)
            example_model_info(api_url)
        else:
            print(f"\n⚠️  API not available at {api_url}")
            print("   Start the server: python backend/app.py")
    except requests.RequestException:
        print(f"\n⚠️  API not available at {api_url}")
        print("   Start the server with: python backend/app.py")
    
    print("\n" + "=" * 60)
    print("✅ Examples completed!")
    print("\nNext steps:")
    print("1. Train the model: python -c \"from backend.models.crop_predictor import CropRecommendationModel; CropRecommendationModel().train_model()\"")
    print("2. Start the server: python backend/app.py")
    print("3. Open browser: http://localhost:5000")
    print("=" * 60)


if __name__ == "__main__":
    main()