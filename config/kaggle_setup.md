# Kaggle API Setup Instructions

To download the Crop Recommendation Dataset, you need to set up Kaggle API credentials.

## Option 1: Using kaggle.json file (Recommended)

1. Go to https://www.kaggle.com/account
2. Scroll down to the "API" section
3. Click "Create New API Token"
4. Download the `kaggle.json` file
5. Place it in one of these locations:
   - `~/.kaggle/kaggle.json` (Linux/Mac)
   - `C:\Users\<username>\.kaggle\kaggle.json` (Windows)

6. Set proper permissions:
   ```bash
   chmod 600 ~/.kaggle/kaggle.json
   ```

## Option 2: Using Environment Variables

Set these environment variables:
```bash
export KAGGLE_USERNAME="your_kaggle_username"
export KAGGLE_KEY="your_kaggle_api_key"
```

Or add them to your `.env` file:
```
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
```

## Dataset Information

- **Dataset Name**: `atharvaingle/crop-recommendation-dataset`
- **URL**: https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset/data
- **File**: `Crop_recommendation.csv`
- **Size**: ~1.5 MB
- **Records**: ~2,200 rows
- **Features**: N, P, K, temperature, humidity, ph, rainfall, label

## Verification

After setup, test your configuration:
```python
from backend.data_processing.data_downloader import CropDataDownloader

downloader = CropDataDownloader()
dataset_info = downloader.get_dataset_info()
print(dataset_info)
```