web: gunicorn --bind 0.0.0.0:$PORT --workers 4 --timeout 120 backend.app:app
worker: python -c "print('Worker process placeholder - add background tasks here')"
release: python -c "from backend.models.crop_predictor import CropRecommendationModel; print('Release phase - model validation')"