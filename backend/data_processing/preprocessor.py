"""
Data preprocessing module for Crop Recommendation Dataset
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Tuple, Optional
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from backend.utils.logger import setup_logger
from backend.data_processing.data_downloader import CropDataDownloader

logger = setup_logger(__name__)

class CropDataPreprocessor:
    """
    Handles preprocessing of the crop recommendation dataset
    """
    
    def __init__(self):
        self.data_downloader = CropDataDownloader()
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_columns = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
        self.target_column = 'label'
        self.processed_dir = project_root / "data" / "processed"
        
    def load_and_explore_data(self) -> Optional[pd.DataFrame]:
        """
        Load the dataset and perform basic exploration
        
        Returns:
            DataFrame containing the raw data or None if failed
        """
        df = self.data_downloader.load_dataset()
        if df is None:
            return None
        
        logger.info("Dataset exploration:")
        logger.info(f"Shape: {df.shape}")
        logger.info(f"Columns: {list(df.columns)}")
        logger.info(f"Data types:\\n{df.dtypes}")
        logger.info(f"Missing values:\\n{df.isnull().sum()}")
        
        if self.target_column in df.columns:
            logger.info(f"Unique crops: {df[self.target_column].nunique()}")
            logger.info(f"Crop distribution:\\n{df[self.target_column].value_counts()}")
        
        # Basic statistics
        logger.info(f"Basic statistics:\\n{df.describe()}")
        
        return df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the dataset by handling missing values and outliers
        
        Args:
            df: Raw DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting data cleaning...")
        
        # Check for missing values
        missing_values = df.isnull().sum()
        if missing_values.any():
            logger.warning(f"Found missing values:\\n{missing_values[missing_values > 0]}")
            # For simplicity, drop rows with missing values
            df = df.dropna()
            logger.info(f"Shape after removing missing values: {df.shape}")
        
        # Check for duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            logger.warning(f"Found {duplicates} duplicate rows")
            df = df.drop_duplicates()
            logger.info(f"Shape after removing duplicates: {df.shape}")
        
        # Basic outlier detection using IQR method for numerical columns
        for column in self.feature_columns:
            if column in df.columns:
                Q1 = df[column].quantile(0.25)
                Q3 = df[column].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)].shape[0]
                if outliers > 0:
                    logger.info(f"Column {column}: {outliers} outliers detected (keeping them for now)")
        
        logger.info("Data cleaning completed")
        return df
    
    def prepare_features_and_target(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Separate features and target variable
        
        Args:
            df: Cleaned DataFrame
            
        Returns:
            Tuple of (features DataFrame, target Series)
        """
        # Ensure all required feature columns exist
        missing_features = [col for col in self.feature_columns if col not in df.columns]
        if missing_features:
            raise ValueError(f"Missing required feature columns: {missing_features}")
        
        if self.target_column not in df.columns:
            raise ValueError(f"Target column '{self.target_column}' not found")
        
        X = df[self.feature_columns].copy()
        y = df[self.target_column].copy()
        
        logger.info(f"Features shape: {X.shape}")
        logger.info(f"Target shape: {y.shape}")
        logger.info(f"Feature columns: {list(X.columns)}")
        
        return X, y
    
    def scale_features(self, X_train: pd.DataFrame, X_test: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Scale features using StandardScaler
        
        Args:
            X_train: Training features
            X_test: Testing features
            
        Returns:
            Tuple of (scaled training features, scaled testing features)
        """
        logger.info("Scaling features...")
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Save the scaler
        scaler_path = self.processed_dir / "scaler.joblib"
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.scaler, scaler_path)
        logger.info(f"Scaler saved to {scaler_path}")
        
        return X_train_scaled, X_test_scaled
    
    def encode_target(self, y_train: pd.Series, y_test: pd.Series) -> Tuple[np.ndarray, np.ndarray]:
        """
        Encode target labels
        
        Args:
            y_train: Training target
            y_test: Testing target
            
        Returns:
            Tuple of (encoded training target, encoded testing target)
        """
        logger.info("Encoding target labels...")
        
        y_train_encoded = self.label_encoder.fit_transform(y_train)
        y_test_encoded = self.label_encoder.transform(y_test)
        
        # Save the label encoder
        encoder_path = self.processed_dir / "label_encoder.joblib"
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.label_encoder, encoder_path)
        logger.info(f"Label encoder saved to {encoder_path}")
        
        logger.info(f"Number of unique classes: {len(self.label_encoder.classes_)}")
        logger.info(f"Classes: {list(self.label_encoder.classes_)}")
        
        return y_train_encoded, y_test_encoded
    
    def prepare_training_data(self, test_size: float = 0.2, random_state: int = 42) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Complete data preparation pipeline
        
        Args:
            test_size: Proportion of dataset for testing
            random_state: Random state for reproducibility
            
        Returns:
            Tuple of (X_train, X_test, y_train, y_test) - all preprocessed
        """
        logger.info("Starting complete data preparation pipeline...")
        
        # Load and explore data
        df = self.load_and_explore_data()
        if df is None:
            raise ValueError("Failed to load dataset")
        
        # Clean data
        df_clean = self.clean_data(df)
        
        # Prepare features and target
        X, y = self.prepare_features_and_target(df_clean)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        logger.info(f"Data split - Train: {X_train.shape}, Test: {X_test.shape}")
        
        # Scale features
        X_train_scaled, X_test_scaled = self.scale_features(X_train, X_test)
        
        # Encode target
        y_train_encoded, y_test_encoded = self.encode_target(y_train, y_test)
        
        # Save processed data
        processed_data = {
            'X_train': X_train_scaled,
            'X_test': X_test_scaled,
            'y_train': y_train_encoded,
            'y_test': y_test_encoded,
            'feature_columns': self.feature_columns,
            'classes': list(self.label_encoder.classes_)
        }
        
        processed_path = self.processed_dir / "processed_data.joblib"
        joblib.dump(processed_data, processed_path)
        logger.info(f"Processed data saved to {processed_path}")
        
        logger.info("Data preparation pipeline completed successfully")
        
        return X_train_scaled, X_test_scaled, y_train_encoded, y_test_encoded
    
    def load_preprocessors(self) -> Tuple[StandardScaler, LabelEncoder]:
        """
        Load saved preprocessors
        
        Returns:
            Tuple of (scaler, label_encoder)
        """
        scaler_path = self.processed_dir / "scaler.joblib"
        encoder_path = self.processed_dir / "label_encoder.joblib"
        
        if not scaler_path.exists() or not encoder_path.exists():
            raise FileNotFoundError("Preprocessors not found. Run data preparation first.")
        
        scaler = joblib.load(scaler_path)
        label_encoder = joblib.load(encoder_path)
        
        return scaler, label_encoder

if __name__ == "__main__":
    preprocessor = CropDataPreprocessor()
    X_train, X_test, y_train, y_test = preprocessor.prepare_training_data()
    
    print(f"Training data shape: X={X_train.shape}, y={y_train.shape}")
    print(f"Testing data shape: X={X_test.shape}, y={y_test.shape}")