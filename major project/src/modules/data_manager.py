"""
Module 1: Data Collection & Management
Handles data loading, cleaning, preprocessing, normalization
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import os
import config

class DataManager:
    """
    Manages all data collection, cleaning, and preprocessing operations
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.imputer = SimpleImputer(strategy='mean')
        
    def generate_sample_dataset(self, n_samples=500, save_path=None):
        """
        Generate sample student performance dataset for demonstration
        
        Args:
            n_samples: Number of student records to generate
            save_path: Path to save the CSV file
            
        Returns:
            DataFrame with student performance data
        """
        np.random.seed(config.RANDOM_STATE)
        
        # Generate student data
        data = {
            'student_id': [f'STU{i:04d}' for i in range(1, n_samples + 1)],
            'attendance_percentage': np.random.normal(75, 15, n_samples).clip(0, 100).round().astype(int),
            'internal_marks': np.random.normal(65, 20, n_samples).clip(0, 100).round().astype(int),
            'assignment_scores': np.random.normal(70, 18, n_samples).clip(0, 100).round().astype(int),
            'study_hours': np.random.normal(4, 2, n_samples).clip(0, 12).round().astype(int),
            'previous_semester_grade': np.random.normal(68, 18, n_samples).clip(0, 100).round().astype(int),
            'participation_score': np.random.normal(7, 2, n_samples).clip(0, 10).round().astype(int),
        }
        
        df = pd.DataFrame(data)
        
        # Calculate final grade based on weighted features with some randomness
        df['final_grade'] = (
            0.25 * df['attendance_percentage'] +
            0.30 * df['internal_marks'] +
            0.20 * df['assignment_scores'] +
            0.10 * df['study_hours'] * 8 +  # Normalize to 100
            0.10 * df['previous_semester_grade'] +
            0.05 * df['participation_score'] * 10 +  # Normalize to 100
            np.random.normal(0, 5, n_samples)  # Add noise
        ).clip(0, 100).round().astype(int)
        
        # Introduce some missing values randomly (5% missing)
        for col in ['attendance_percentage', 'study_hours', 'participation_score']:
            mask = np.random.random(n_samples) < 0.05
            df.loc[mask, col] = np.nan
        
        if save_path is None:
            save_path = os.path.join(config.RAW_DATA_DIR, 'student_data.csv')
        
        df.to_csv(save_path, index=False)
        print(f"✅ Sample dataset generated: {save_path}")
        print(f"   Total records: {n_samples}")
        
        return df
    
    def load_data(self, file_path=None):
        """
        Load student data from CSV file
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            pandas DataFrame
        """
        if file_path is None:
            file_path = os.path.join(config.RAW_DATA_DIR, 'student_data.csv')
        
        if not os.path.exists(file_path):
            print("⚠️ Dataset not found. Generating sample data...")
            return self.generate_sample_dataset()
        
        df = pd.read_csv(file_path)
        print(f"✅ Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
        return df
    
    def handle_missing_values(self, df, strategy='mean'):
        """
        Handle missing values in the dataset
        
        Args:
            df: Input DataFrame
            strategy: Imputation strategy ('mean', 'median', 'most_frequent')
            
        Returns:
            DataFrame with imputed values
        """
        df_copy = df.copy()
        
        # Identify numeric columns with missing values
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        missing_cols = [col for col in numeric_cols if df_copy[col].isnull().any()]
        
        if len(missing_cols) > 0:
            print(f"⚠️ Missing values found in: {missing_cols}")
            
            self.imputer = SimpleImputer(strategy=strategy)
            df_copy[missing_cols] = self.imputer.fit_transform(df_copy[missing_cols])
            
            print(f"✅ Missing values handled using '{strategy}' strategy")
        else:
            print("✅ No missing values found")
        
        return df_copy
    
    def normalize_features(self, df, feature_columns=None):
        """
        Normalize numerical features using StandardScaler
        
        Args:
            df: Input DataFrame
            feature_columns: List of columns to normalize
            
        Returns:
            DataFrame with normalized features
        """
        df_copy = df.copy()
        
        if feature_columns is None:
            feature_columns = config.FEATURE_COLUMNS
        
        # Only normalize existing columns
        cols_to_normalize = [col for col in feature_columns if col in df_copy.columns]
        
        df_copy[cols_to_normalize] = self.scaler.fit_transform(df_copy[cols_to_normalize])
        
        print(f"✅ Features normalized: {cols_to_normalize}")
        
        return df_copy
    
    def encode_categorical_features(self, df, categorical_columns):
        """
        Encode categorical features using LabelEncoder
        
        Args:
            df: Input DataFrame
            categorical_columns: List of categorical column names
            
        Returns:
            DataFrame with encoded features
        """
        df_copy = df.copy()
        
        for col in categorical_columns:
            if col in df_copy.columns:
                le = LabelEncoder()
                df_copy[col] = le.fit_transform(df_copy[col].astype(str))
                self.label_encoders[col] = le
        
        if categorical_columns:
            print(f"✅ Categorical features encoded: {categorical_columns}")
        
        return df_copy
    
    def preprocess_data(self, df, normalize=True):
        """
        Complete preprocessing pipeline
        
        Args:
            df: Input DataFrame
            normalize: Whether to normalize features
            
        Returns:
            Preprocessed DataFrame
        """
        print("\n" + "="*60)
        print("🔧 DATA PREPROCESSING STARTED")
        print("="*60)
        
        # Handle missing values
        df_processed = self.handle_missing_values(df)
        
        # Encode categorical if any
        categorical_cols = df_processed.select_dtypes(include=['object']).columns
        categorical_cols = [col for col in categorical_cols if col != 'student_id']
        
        if len(categorical_cols) > 0:
            df_processed = self.encode_categorical_features(df_processed, categorical_cols)
        
        # Save processed data
        output_path = os.path.join(config.PROCESSED_DATA_DIR, 'processed_student_data.csv')
        df_processed.to_csv(output_path, index=False)
        print(f"\n✅ Preprocessed data saved: {output_path}")
        
        print("="*60)
        print("✅ DATA PREPROCESSING COMPLETED")
        print("="*60 + "\n")
        
        return df_processed
    
    def get_data_summary(self, df):
        """
        Get comprehensive data summary
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with data summary
        """
        summary = {
            'total_records': len(df),
            'total_features': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'data_types': df.dtypes.to_dict(),
            'numerical_summary': df.describe().to_dict()
        }
        
        return summary
