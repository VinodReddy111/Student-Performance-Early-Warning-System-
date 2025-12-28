"""
Module 3: Feature Engineering
Creates new features and transformations
"""

import pandas as pd
import numpy as np
import config

class FeatureEngineer:
    """
    Handles feature engineering and transformation
    """
    
    def __init__(self):
        pass
    
    def create_attendance_risk_score(self, df):
        """
        Create attendance risk score based on attendance percentage
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with attendance_risk_score column
        """
        df = df.copy()
        
        # Risk score: 0 (no risk) to 10 (high risk)
        # Lower attendance = Higher risk
        df['attendance_risk_score'] = 10 * (1 - df['attendance_percentage'] / 100)
        
        # Clip values between 0 and 10
        df['attendance_risk_score'] = df['attendance_risk_score'].clip(0, 10)
        
        print("✅ Attendance risk score created")
        return df
    
    def create_academic_consistency_index(self, df):
        """
        Create academic consistency index based on variance of academic scores
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with academic_consistency_index column
        """
        df = df.copy()
        
        # Calculate standard deviation across academic features
        academic_cols = ['internal_marks', 'assignment_scores', 'previous_semester_grade']
        
        # Check which columns exist
        existing_cols = [col for col in academic_cols if col in df.columns]
        
        if len(existing_cols) > 0:
            # Lower std dev = Higher consistency
            # Normalize to 0-10 scale (10 = highest consistency)
            std_dev = df[existing_cols].std(axis=1)
            df['academic_consistency_index'] = 10 * (1 - std_dev / 100)
            df['academic_consistency_index'] = df['academic_consistency_index'].clip(0, 10)
            
            print("✅ Academic consistency index created")
        else:
            print("⚠️ Academic columns not found for consistency index")
        
        return df
    
    def create_engagement_score(self, df):
        """
        Create overall engagement score
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with engagement_score column
        """
        df = df.copy()
        
        # Engagement = weighted combination of participation, attendance, study hours
        if 'participation_score' in df.columns:
            # Normalize all to 0-10 scale
            participation_normalized = df['participation_score']  # Already 0-10
            attendance_normalized = df['attendance_percentage'] / 10  # Convert to 0-10
            study_hours_normalized = (df['study_hours'] / 12) * 10  # Assuming max 12 hours
            
            # Weighted engagement score
            df['engagement_score'] = (
                0.4 * participation_normalized +
                0.4 * attendance_normalized +
                0.2 * study_hours_normalized
            )
            
            print("✅ Engagement score created")
        
        return df
    
    def create_previous_performance_indicator(self, df):
        """
        Create indicator for previous performance level
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with previous_performance_level column
        """
        df = df.copy()
        
        if 'previous_semester_grade' in df.columns:
            # Categorize previous performance
            df['previous_performance_level'] = pd.cut(
                df['previous_semester_grade'],
                bins=[0, 40, 60, 75, 100],
                labels=['Poor', 'Average', 'Good', 'Excellent']
            )
            
            print("✅ Previous performance indicator created")
        
        return df
    
    def create_study_efficiency_score(self, df):
        """
        Create study efficiency score (performance per study hour)
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with study_efficiency_score column
        """
        df = df.copy()
        
        if 'study_hours' in df.columns and 'internal_marks' in df.columns:
            # Efficiency = marks per hour of study (avoid division by zero)
            df['study_efficiency_score'] = df['internal_marks'] / (df['study_hours'] + 0.1)
            
            # Normalize to 0-10 scale
            max_efficiency = df['study_efficiency_score'].max()
            df['study_efficiency_score'] = (df['study_efficiency_score'] / max_efficiency) * 10
            
            print("✅ Study efficiency score created")
        
        return df
    
    def create_composite_risk_score(self, df):
        """
        Create composite risk score combining multiple risk factors
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with composite_risk_score column
        """
        df = df.copy()
        
        # Initialize risk score
        risk_score = 0
        weight_sum = 0
        
        # Attendance risk (weight: 0.3)
        if 'attendance_percentage' in df.columns:
            attendance_risk = 10 * (1 - df['attendance_percentage'] / 100)
            risk_score += 0.3 * attendance_risk
            weight_sum += 0.3
        
        # Academic performance risk (weight: 0.4)
        if 'internal_marks' in df.columns:
            performance_risk = 10 * (1 - df['internal_marks'] / 100)
            risk_score += 0.4 * performance_risk
            weight_sum += 0.4
        
        # Engagement risk (weight: 0.3)
        if 'participation_score' in df.columns:
            engagement_risk = 10 * (1 - df['participation_score'] / 10)
            risk_score += 0.3 * engagement_risk
            weight_sum += 0.3
        
        # Normalize by actual weights used
        if weight_sum > 0:
            df['composite_risk_score'] = (risk_score / weight_sum).clip(0, 10)
            print("✅ Composite risk score created")
        
        return df
    
    def create_all_features(self, df):
        """
        Create all engineered features
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with all new features
        """
        print("\n" + "="*60)
        print("🔧 FEATURE ENGINEERING STARTED")
        print("="*60 + "\n")
        
        df = self.create_attendance_risk_score(df)
        df = self.create_academic_consistency_index(df)
        df = self.create_engagement_score(df)
        df = self.create_study_efficiency_score(df)
        df = self.create_composite_risk_score(df)
        # Note: previous_performance_level creates categorical data
        
        print("\n" + "="*60)
        print("✅ FEATURE ENGINEERING COMPLETED")
        print(f"   Total features now: {len(df.columns)}")
        print("="*60 + "\n")
        
        return df
    
    def get_feature_importance_data(self, df):
        """
        Prepare data for feature importance analysis
        
        Args:
            df: Input DataFrame with target variable
            
        Returns:
            X (features), y (target)
        """
        # Identify feature columns (exclude ID and target)
        exclude_cols = ['student_id', 'final_grade', 'previous_performance_level']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        X = df[feature_cols]
        y = df['final_grade'] if 'final_grade' in df.columns else None
        
        return X, y, feature_cols
