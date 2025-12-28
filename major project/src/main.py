import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Import all modules
from modules.data_manager import DataManager
from modules.database_manager import DatabaseManager
from modules.eda_analyzer import EDAAnalyzer
from modules.feature_engineer import FeatureEngineer
from modules.model_trainer import ModelTrainer
from modules.early_warning_system import EarlyWarningSystem
from modules.performance_evaluator import PerformanceEvaluator
from modules.visualization_dashboard import VisualizationDashboard
import config

def print_header():
    """Print application header"""
    print("\n" + "="*70)
    print(" " * 15 + "STUDENT PERFORMANCE EARLY WARNING SYSTEM")
    print(" " * 20 + "Major Project - Final Year")
    print(" " * 25 + "with SQLite Database")
    print("="*70 + "\n")

def main():
    """
    Main execution pipeline for the Student Performance Early Warning System
    """
    print_header()
    
    # =========================================================================
    # DATABASE INITIALIZATION
    # =========================================================================
    print("💾 Initializing SQLite Database")
    print("-" * 70)
    
    db_manager = DatabaseManager()
    print("✅ Database initialized successfully\n")
    
    # =========================================================================
    # MODULE 1: DATA COLLECTION & MANAGEMENT
    # =========================================================================
    print("🚀 Starting Module 1: Data Collection & Management")
    print("-" * 70)
    
    data_manager = DataManager()
    
    # Load or generate data
    df_raw = data_manager.load_data()
    
    # Display data summary
    print("\n📋 Data Summary:")
    print(df_raw.head())
    print(f"\nShape: {df_raw.shape}")
    print(f"Columns: {list(df_raw.columns)}")
    
    # Preprocess data
    df_processed = data_manager.preprocess_data(df_raw)
    
    # Save to database
    db_manager.save_students(df_processed)
    print("💾 Student data saved to database")
    
    # =========================================================================
    # MODULE 2: EXPLORATORY DATA ANALYSIS
    # =========================================================================
    print("\n🚀 Starting Module 2: Exploratory Data Analysis")
    print("-" * 70)
    
    eda_analyzer = EDAAnalyzer()
    correlation_matrix, patterns = eda_analyzer.perform_complete_eda(df_processed)
    
    # =========================================================================
    # MODULE 3: FEATURE ENGINEERING
    # =========================================================================
    print("\n🚀 Starting Module 3: Feature Engineering")
    print("-" * 70)
    
    feature_engineer = FeatureEngineer()
    df_engineered = feature_engineer.create_all_features(df_processed)
    
    print(f"✅ Feature engineering completed. New shape: {df_engineered.shape}")
    print(f"   New features: {[col for col in df_engineered.columns if col not in df_processed.columns]}")
    
    # Save to database
    db_manager.save_engineered_features(df_engineered)
    print("💾 Engineered features saved to database")
    
    # =========================================================================
    # MODULE 4: MODEL TRAINING
    # =========================================================================
    print("\n🚀 Starting Module 4: Machine Learning Model Training")
    print("-" * 70)
    
    model_trainer = ModelTrainer()
    
    # Prepare data for training
    X_train, X_test, y_train, y_test = model_trainer.prepare_data(df_engineered)
    
    # Train all models
    trained_models = model_trainer.train_all_models()
    
    # Save models
    model_trainer.save_models()
    
    # Save model performance to database
    for model_name, metrics in model_trainer.model_scores.items():
        if 'test_r2' in metrics:  # For regression models
            db_manager.save_model_performance(
                model_name, 
                metrics['test_r2'], 
                metrics['test_rmse'], 
                metrics['test_mae']
            )
    print("💾 Model performance saved to database")
    
    # Display feature importance (Random Forest)
    print("\n📊 Feature Importance (Random Forest):")
    feature_importance = model_trainer.get_feature_importance('Random Forest', top_n=10)
    if feature_importance is not None:
        print(feature_importance.to_string(index=False))
    
    # =========================================================================
    # MODULE 5: EARLY WARNING SYSTEM
    # =========================================================================
    print("\n🚀 Starting Module 5: Prediction & Early Warning System")
    print("-" * 70)
    
    # Use best model for predictions
    best_model = model_trainer.best_model
    early_warning = EarlyWarningSystem(model=best_model)
    
    # Get feature columns (same as used in training)
    feature_cols = X_train.columns.tolist()
    
    # Generate predictions for all students
    df_predictions = early_warning.generate_risk_predictions(df_engineered, feature_cols)
    
    # Generate early warning report
    warning_stats = early_warning.generate_early_warning_report(df_predictions)
    
    # Identify high-risk students
    high_risk_students = early_warning.identify_at_risk_students(df_predictions, 'HIGH_RISK')
    print(f"\n🔴 High Risk Students Identified: {len(high_risk_students)}")
    
    # Generate student alerts
    if len(high_risk_students) > 0:
        alerts = early_warning.generate_student_alerts(high_risk_students)
        print(f"   Alerts generated for {len(alerts)} students")
    
    # Save predictions
    early_warning.save_predictions(df_predictions)
    
    # Save predictions to database
    db_manager.save_predictions(df_predictions)
    print("💾 Predictions saved to database")
    
    # =========================================================================
    # MODULE 6: PERFORMANCE EVALUATION
    # =========================================================================
    print("\n🚀 Starting Module 6: Performance Evaluation")
    print("-" * 70)
    
    evaluator = PerformanceEvaluator()
    
    # Evaluate best model on test set
    y_pred_test = best_model.predict(X_test)
    evaluation_metrics = evaluator.generate_evaluation_report('Best Model (Random Forest)', 
                                                              y_test, y_pred_test)
    
    # Compare all models
    evaluator.compare_models(model_trainer.model_scores)
    
    # =========================================================================
    # MODULE 7: VISUALIZATION DASHBOARD
    # =========================================================================
    print("\n🚀 Starting Module 7: Visualization Dashboard")
    print("-" * 70)
    
    dashboard = VisualizationDashboard()
    dashboard.generate_complete_dashboard(df_predictions)
    
    # =========================================================================
    # FINAL SUMMARY
    # =========================================================================
    print("\n" + "="*70)
    print("🎉 STUDENT PERFORMANCE EARLY WARNING SYSTEM - EXECUTION COMPLETED")
    print("="*70)
    
    print("\n📊 FINAL SUMMARY:")
    print(f"   Total Students Analyzed: {len(df_predictions)}")
    print(f"   High Risk Students: {warning_stats['high_risk']} ({warning_stats['high_risk_pct']:.1f}%)")
    print(f"   Medium Risk Students: {warning_stats['medium_risk']} ({warning_stats['medium_risk_pct']:.1f}%)")
    print(f"   Low Risk Students: {warning_stats['low_risk']} ({warning_stats['low_risk_pct']:.1f}%)")
    print(f"   Critical Cases: {warning_stats['critical_cases']}")
    
    # Determine best model name
    regression_models = ['Linear Regression', 'Random Forest', 'XGBoost']
    best_model_name = max(regression_models, 
                         key=lambda x: model_trainer.model_scores[x]['test_r2'])
    
    print(f"\n🏆 Best Model Performance:")
    print(f"   Model: {best_model_name}")
    print(f"   R² Score: {model_trainer.model_scores[best_model_name]['test_r2']:.4f}")
    print(f"   RMSE: {model_trainer.model_scores[best_model_name]['test_rmse']:.4f}")
    
    print(f"\n� Database Storage:")
    print(f"   Location: {config.DATABASE_PATH}")
    print(f"   Tables: students, predictions, engineered_features, model_performance")
    
    print(f"\n�📂 All Results Saved In:")
    print(f"   Data: {config.PROCESSED_DATA_DIR}")
    print(f"   Models: {config.MODELS_DIR}")
    print(f"   Results: {config.RESULTS_DIR}")
    print(f"   Visualizations: {config.VISUALIZATIONS_DIR}")
    
    print("\n" + "="*70)
    print("✅ PROJECT EXECUTION SUCCESSFUL!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
