"""
Tests for the Crop Recommendation System API
"""

import pytest
import json
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from backend.app import create_app


@pytest.fixture
def app():
    """Create and configure a test app instance."""
    app = create_app('testing')
    app.config.update({
        "TESTING": True,
    })
    return app


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check returns 200."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'crop-recommendation-system'


class TestAPIEndpoints:
    """Test API endpoints."""
    
    def test_api_health(self, client):
        """Test API health endpoint."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'crop-recommendation-api'
    
    def test_predict_endpoint_missing_data(self, client):
        """Test prediction endpoint with missing data."""
        response = client.post('/api/predict', 
                             json={},
                             content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert not data['success']
        assert 'Missing required fields' in data['error']
    
    def test_predict_endpoint_invalid_data(self, client):
        """Test prediction endpoint with invalid data types."""
        invalid_data = {
            'N': 'invalid',
            'P': 42,
            'K': 43,
            'temperature': 20.87,
            'humidity': 82.00,
            'ph': 6.50,
            'rainfall': 202.93
        }
        response = client.post('/api/predict',
                             json=invalid_data,
                             content_type='application/json')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert not data['success']
    
    def test_validate_endpoint(self, client):
        """Test input validation endpoint."""
        valid_data = {
            'N': 90,
            'P': 42,
            'K': 43,
            'temperature': 20.87,
            'humidity': 82.00,
            'ph': 6.50,
            'rainfall': 202.93
        }
        response = client.post('/api/validate',
                             json=valid_data,
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success']
        assert 'validation' in data
    
    def test_model_info_endpoint(self, client):
        """Test model info endpoint."""
        response = client.get('/api/model/info')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success']
        assert 'model_info' in data


class TestInputValidation:
    """Test input validation logic."""
    
    @pytest.mark.parametrize("field,value,should_pass", [
        ('N', 90, True),
        ('N', -10, False),
        ('N', 250, False),
        ('P', 42, True),
        ('P', -5, False),
        ('P', 200, False),
        ('temperature', 25, True),
        ('temperature', -5, False),
        ('temperature', 60, False),
        ('humidity', 80, True),
        ('humidity', -10, False),
        ('humidity', 110, False),
        ('ph', 6.5, True),
        ('ph', 2, False),
        ('ph', 12, False),
    ])
    def test_parameter_ranges(self, client, field, value, should_pass):
        """Test parameter range validation."""
        base_data = {
            'N': 90,
            'P': 42,
            'K': 43,
            'temperature': 20.87,
            'humidity': 82.00,
            'ph': 6.50,
            'rainfall': 202.93
        }
        base_data[field] = value
        
        response = client.post('/api/validate',
                             json=base_data,
                             content_type='application/json')
        assert response.status_code == 200
        data = json.loads(response.data)
        
        if should_pass:
            # Should have no type errors
            validation = data['validation']
            assert len(validation.get('type_errors', [])) == 0
        else:
            # Should have range warnings
            validation = data['validation']
            range_warnings = validation.get('range_warnings', [])
            assert any(warning['field'] == field for warning in range_warnings)


class TestMainApplication:
    """Test main application routes."""
    
    def test_index_page(self, client):
        """Test main index page loads."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Crop Recommendation System' in response.data
    
    def test_404_handling(self, client):
        """Test 404 error handling."""
        response = client.get('/nonexistent-page')
        assert response.status_code == 404


if __name__ == '__main__':
    pytest.main([__file__])