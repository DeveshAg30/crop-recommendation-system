"""
Data downloader for Crop Recommendation Dataset from Kaggle
"""

import os
import sys
from pathlib import Path
from typing import Optional
import pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from backend.utils.logger import setup_logger

logger = setup_logger(__name__)

class CropDataDownloader:
    """
    Downloads and manages the Crop Recommendation Dataset from Kaggle
    """
    
    def __init__(self):
        self.api = KaggleApi()
        self.dataset_name = "atharvaingle/crop-recommendation-dataset"
        self.data_dir = project_root / "data" / "raw"
        self.processed_dir = project_root / "data" / "processed"
        
    def authenticate(self) -> bool:
        """
        Authenticate with Kaggle API
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            self.api.authenticate()
            logger.info("Kaggle API authentication successful")
            return True
        except Exception as e:
            logger.error(f"Kaggle API authentication failed: {e}")
            logger.info("Please ensure kaggle.json is in ~/.kaggle/ or set KAGGLE_USERNAME and KAGGLE_KEY environment variables")
            return False
    
    def download_dataset(self, force_download: bool = False) -> Optional[Path]:
        """
        Download the crop recommendation dataset
        
        Args:
            force_download: If True, download even if dataset exists
            
        Returns:
            Path to the downloaded dataset file or None if failed
        """
        dataset_path = self.data_dir / "Crop_recommendation.csv"
        
        if dataset_path.exists() and not force_download:
            logger.info(f"Dataset already exists at {dataset_path}")
            return dataset_path
        
        if not self.authenticate():
            return None
        
        try:
            logger.info(f"Downloading dataset: {self.dataset_name}")
            self.data_dir.mkdir(parents=True, exist_ok=True)
            
            # Download dataset
            self.api.dataset_download_files(
                self.dataset_name,
                path=str(self.data_dir),
                unzip=True
            )
            
            if dataset_path.exists():
                logger.info(f"Dataset downloaded successfully to {dataset_path}")
                return dataset_path
            else:
                logger.error("Dataset file not found after download")
                return None
                
        except Exception as e:
            logger.error(f"Failed to download dataset: {e}")
            return None
    
    def load_dataset(self) -> Optional[pd.DataFrame]:
        """
        Load the dataset into a pandas DataFrame
        
        Returns:
            DataFrame containing the crop recommendation data or None if failed
        """
        dataset_path = self.download_dataset()
        if not dataset_path:
            return None
        
        try:
            df = pd.read_csv(dataset_path)
            logger.info(f"Dataset loaded successfully. Shape: {df.shape}")
            logger.info(f"Columns: {list(df.columns)}")
            return df
        except Exception as e:
            logger.error(f"Failed to load dataset: {e}")
            return None
    
    def get_dataset_info(self) -> dict:
        """
        Get information about the dataset
        
        Returns:
            Dictionary containing dataset information
        """
        df = self.load_dataset()
        if df is None:
            return {}
        
        info = {
            "shape": df.shape,
            "columns": list(df.columns),
            "data_types": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "unique_crops": df['label'].nunique() if 'label' in df.columns else 0,
            "crop_distribution": df['label'].value_counts().to_dict() if 'label' in df.columns else {}
        }
        
        return info

if __name__ == "__main__":
    downloader = CropDataDownloader()
    dataset_info = downloader.get_dataset_info()
    
    if dataset_info:
        print("Dataset Information:")
        for key, value in dataset_info.items():
            print(f"{key}: {value}")