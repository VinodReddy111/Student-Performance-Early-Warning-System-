"""
Module 4: Machine Learning Model Training
Implements multiple ML algorithms for student performance prediction
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from xgboost import XGBRegressor, XGBClassifier
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
import config

class ModelTrainer:
    """
    Trains and manages multiple machine learning models
    """
    
    def __init__(self):
        self.models = {}
        self.trained_models = {}
        self.model_scores = {}
        self.best_model = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def prepare_data(self, df, target_col='final_grade', test_size=0.2):
        """
        Prepare data for training
        
        Args:
            df: Input DataFrame
            target_col: Target column name
            test_size: Test set size
            
        Returns:
            X_train, X_test, y_train, y_test
        """
        # Exclude non-feature columns
        exclude_cols = ['student_id', target_col, 'previous_performance_level']
        feature_cols = [col for col in df.columns if col not in exclude_cols 
                       and df[col].dtype in ['int64', 'float64']]
        
        X = df[feature_cols]
        y = df[target_col]
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=config.RANDOM_STATE
        )
        
        print(f"✅ Data prepared for training")
        print(f"   Training samples: {len(self.X_train)}")
        print(f"   Test samples: {len(self.X_test)}")
        print(f"   Features: {len(feature_cols)}")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_linear_regression(self):
        """
        Train Linear Regression model (Baseline)
        """
        print("\n🔹 Training Linear Regression...")
        
        model = LinearRegression()
        model.fit(self.X_train, self.y_train)
        
        # Predictions
        y_pred_train = model.predict(self.X_train)
        y_pred_test = model.predict(self.X_test)
        
        # Metrics
        train_r2 = r2_score(self.y_train, y_pred_train)
        test_r2 = r2_score(self.y_test, y_pred_test)
        test_rmse = np.sqrt(mean_squared_error(self.y_test, y_pred_test))
        test_mae = mean_absolute_error(self.y_test, y_pred_test)
        
        self.trained_models['Linear Regression'] = model
        self.model_scores['Linear Regression'] = {
            'train_r2': train_r2,
            'test_r2': test_r2,
            'test_rmse': test_rmse,
            'test_mae': test_mae
        }
        
        print(f"   ✓ R² Score (Train): {train_r2:.4f}")
        print(f"   ✓ R² Score (Test): {test_r2:.4f}")
        print(f"   ✓ RMSE: {test_rmse:.4f}")
        print(f"   ✓ MAE: {test_mae:.4f}")
        
        return model
    
    def train_random_forest(self, n_estimators=100):
        """
        Train Random Forest Regressor
        """
        print("\n🔹 Training Random Forest...")
        
        model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=config.RANDOM_STATE,
            n_jobs=-1,
            max_depth=10
        )
        model.fit(self.X_train, self.y_train)
        
        # Predictions
        y_pred_train = model.predict(self.X_train)
        y_pred_test = model.predict(self.X_test)
        
        # Metrics
        train_r2 = r2_score(self.y_train, y_pred_train)
        test_r2 = r2_score(self.y_test, y_pred_test)
        test_rmse = np.sqrt(mean_squared_error(self.y_test, y_pred_test))
        test_mae = mean_absolute_error(self.y_test, y_pred_test)
        
        self.trained_models['Random Forest'] = model
        self.model_scores['Random Forest'] = {
            'train_r2': train_r2,
            'test_r2': test_r2,
            'test_rmse': test_rmse,
            'test_mae': test_mae,
            'feature_importance': dict(zip(self.X_train.columns, model.feature_importances_))
        }
        
        print(f"   ✓ R² Score (Train): {train_r2:.4f}")
        print(f"   ✓ R² Score (Test): {test_r2:.4f}")
        print(f"   ✓ RMSE: {test_rmse:.4f}")
        print(f"   ✓ MAE: {test_mae:.4f}")
        
        return model
    
    def train_xgboost(self):
        """
        Train XGBoost Regressor
        """
        print("\n🔹 Training XGBoost...")
        
        model = XGBRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=6,
            random_state=config.RANDOM_STATE,
            n_jobs=-1
        )
        model.fit(self.X_train, self.y_train)
        
        # Predictions
        y_pred_train = model.predict(self.X_train)
        y_pred_test = model.predict(self.X_test)
        
        # Metrics
        train_r2 = r2_score(self.y_train, y_pred_train)
        test_r2 = r2_score(self.y_test, y_pred_test)
        test_rmse = np.sqrt(mean_squared_error(self.y_test, y_pred_test))
        test_mae = mean_absolute_error(self.y_test, y_pred_test)
        
        self.trained_models['XGBoost'] = model
        self.model_scores['XGBoost'] = {
            'train_r2': train_r2,
            'test_r2': test_r2,
            'test_rmse': test_rmse,
            'test_mae': test_mae,
            'feature_importance': dict(zip(self.X_train.columns, model.feature_importances_))
        }
        
        print(f"   ✓ R² Score (Train): {train_r2:.4f}")
        print(f"   ✓ R² Score (Test): {test_r2:.4f}")
        print(f"   ✓ RMSE: {test_rmse:.4f}")
        print(f"   ✓ MAE: {test_mae:.4f}")
        
        return model
    
    def train_logistic_regression_classifier(self):
        """
        Train Logistic Regression for classification (Pass/Fail)
        """
        print("\n🔹 Training Logistic Regression Classifier...")
        
        # Create binary target (Pass: >= 40, Fail: < 40)
        y_train_class = (self.y_train >= 40).astype(int)
        y_test_class = (self.y_test >= 40).astype(int)
        
        model = LogisticRegression(random_state=config.RANDOM_STATE, max_iter=1000)
        model.fit(self.X_train, y_train_class)
        
        # Predictions
        train_accuracy = model.score(self.X_train, y_train_class)
        test_accuracy = model.score(self.X_test, y_test_class)
        
        self.trained_models['Logistic Regression'] = model
        self.model_scores['Logistic Regression'] = {
            'train_accuracy': train_accuracy,
            'test_accuracy': test_accuracy
        }
        
        print(f"   ✓ Train Accuracy: {train_accuracy:.4f}")
        print(f"   ✓ Test Accuracy: {test_accuracy:.4f}")
        
        return model
    
    def train_all_models(self):
        """
        Train all models and compare performance
        """
        print("\n" + "="*60)
        print("🤖 MODEL TRAINING STARTED")
        print("="*60)
        
        # Train regression models
        self.train_linear_regression()
        self.train_random_forest()
        self.train_xgboost()
        
        # Train classification model
        self.train_logistic_regression_classifier()
        
        # Determine best regression model
        regression_models = ['Linear Regression', 'Random Forest', 'XGBoost']
        best_model_name = max(regression_models, 
                             key=lambda x: self.model_scores[x]['test_r2'])
        self.best_model = self.trained_models[best_model_name]
        
        print("\n" + "="*60)
        print(f"🏆 BEST MODEL: {best_model_name}")
        print(f"   R² Score: {self.model_scores[best_model_name]['test_r2']:.4f}")
        print("="*60 + "\n")
        
        return self.trained_models
    
    def save_models(self):
        """
        Save all trained models to disk
        """
        print("💾 Saving models...")
        
        for model_name, model in self.trained_models.items():
            filename = model_name.lower().replace(' ', '_') + '.pkl'
            filepath = os.path.join(config.MODELS_DIR, filename)
            joblib.dump(model, filepath)
            print(f"   ✓ {model_name} saved: {filepath}")
        
        # Save model scores
        scores_path = os.path.join(config.MODELS_DIR, 'model_scores.pkl')
        joblib.dump(self.model_scores, scores_path)
        
        # Save best model info as JSON for dashboard
        import json
        regression_models = ['Linear Regression', 'Random Forest', 'XGBoost']
        best_model_name = max(regression_models, 
                             key=lambda x: self.model_scores[x]['test_r2'])
        best_model_info = {
            'best_model_name': best_model_name,
            'metrics': self.model_scores[best_model_name]
        }
        json_path = os.path.join(config.MODELS_DIR, 'best_model_info.json')
        with open(json_path, 'w') as f:
            json.dump(best_model_info, f, indent=4)
        print(f"   ✓ Best model info saved: {json_path}")
        print(f"   ✓ Model scores saved: {scores_path}")
    
    def load_model(self, model_name):
        """
        Load a saved model
        
        Args:
            model_name: Name of the model to load
            
        Returns:
            Loaded model
        """
        filename = model_name.lower().replace(' ', '_') + '.pkl'
        filepath = os.path.join(config.MODELS_DIR, filename)
        
        if os.path.exists(filepath):
            model = joblib.load(filepath)
            print(f"✅ Model loaded: {model_name}")
            return model
        else:
            print(f"❌ Model not found: {filepath}")
            return None
    
    def get_feature_importance(self, model_name='Random Forest', top_n=10):
        """
        Get feature importance from tree-based models
        
        Args:
            model_name: Name of the model
            top_n: Number of top features to return
            
        Returns:
            DataFrame with feature importance
        """
        if model_name in self.model_scores and 'feature_importance' in self.model_scores[model_name]:
            importance_dict = self.model_scores[model_name]['feature_importance']
            importance_df = pd.DataFrame({
                'Feature': importance_dict.keys(),
                'Importance': importance_dict.values()
            }).sort_values('Importance', ascending=False).head(top_n)
            
            return importance_df
        else:
            print(f"⚠️ Feature importance not available for {model_name}")
            return None
