"""
Test Script for Student Performance Early Warning System
Run this to verify all modules are working correctly
"""

import sys
import os

def test_imports():
    """Test if all required packages are installed"""
    print("=" * 60)
    print("TEST 1: Checking Package Imports")
    print("=" * 60)
    
    required_packages = {
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'sklearn': 'scikit-learn',
        'xgboost': 'XGBoost',
        'matplotlib': 'Matplotlib',
        'seaborn': 'Seaborn',
        'plotly': 'Plotly',
        'dash': 'Dash'
    }
    
    failed = []
    
    for package, name in required_packages.items():
        try:
            __import__(package)
            print(f"✅ {name} - OK")
        except ImportError:
            print(f"❌ {name} - NOT FOUND")
            failed.append(name)
    
    if failed:
        print(f"\n⚠️ Missing packages: {', '.join(failed)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages installed successfully!\n")
        return True

def test_modules():
    """Test if all project modules can be imported"""
    print("=" * 60)
    print("TEST 2: Checking Project Modules")
    print("=" * 60)
    
    modules = [
        'modules.data_manager',
        'modules.eda_analyzer',
        'modules.feature_engineer',
        'modules.model_trainer',
        'modules.early_warning_system',
        'modules.performance_evaluator',
        'modules.visualization_dashboard'
    ]
    
    failed = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module} - OK")
        except ImportError as e:
            print(f"❌ {module} - FAILED")
            print(f"   Error: {e}")
            failed.append(module)
    
    if failed:
        print(f"\n⚠️ Failed to import: {', '.join(failed)}")
        return False
    else:
        print("\n✅ All project modules loaded successfully!\n")
        return True

def test_data_generation():
    """Test data generation"""
    print("=" * 60)
    print("TEST 3: Testing Data Generation")
    print("=" * 60)
    
    try:
        from modules.data_manager import DataManager
        
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=100)
        
        print(f"✅ Generated dataset with {len(df)} rows")
        print(f"✅ Features: {list(df.columns)}")
        print(f"✅ Missing values: {df.isnull().sum().sum()}")
        
        return True
    except Exception as e:
        print(f"❌ Data generation failed: {e}")
        return False

def test_preprocessing():
    """Test data preprocessing"""
    print("\n" + "=" * 60)
    print("TEST 4: Testing Data Preprocessing")
    print("=" * 60)
    
    try:
        from modules.data_manager import DataManager
        
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=50)
        df_processed = dm.preprocess_data(df)
        
        print(f"✅ Preprocessing completed")
        print(f"✅ Output shape: {df_processed.shape}")
        
        return True
    except Exception as e:
        print(f"❌ Preprocessing failed: {e}")
        return False

def test_feature_engineering():
    """Test feature engineering"""
    print("\n" + "=" * 60)
    print("TEST 5: Testing Feature Engineering")
    print("=" * 60)
    
    try:
        from modules.data_manager import DataManager
        from modules.feature_engineer import FeatureEngineer
        
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=50)
        df = dm.preprocess_data(df)
        
        fe = FeatureEngineer()
        df_engineered = fe.create_all_features(df)
        
        new_features = [col for col in df_engineered.columns if col not in df.columns]
        
        print(f"✅ Feature engineering completed")
        print(f"✅ New features created: {len(new_features)}")
        print(f"   {new_features}")
        
        return True
    except Exception as e:
        print(f"❌ Feature engineering failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_training():
    """Test model training"""
    print("\n" + "=" * 60)
    print("TEST 6: Testing Model Training")
    print("=" * 60)
    
    try:
        from modules.data_manager import DataManager
        from modules.feature_engineer import FeatureEngineer
        from modules.model_trainer import ModelTrainer
        
        # Prepare data
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=100)
        df = dm.preprocess_data(df)
        
        fe = FeatureEngineer()
        df = fe.create_all_features(df)
        
        # Train models
        trainer = ModelTrainer()
        trainer.prepare_data(df)
        trainer.train_linear_regression()
        
        print(f"✅ Model training successful")
        print(f"✅ Linear Regression R²: {trainer.model_scores['Linear Regression']['test_r2']:.4f}")
        
        return True
    except Exception as e:
        print(f"❌ Model training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prediction():
    """Test prediction system"""
    print("\n" + "=" * 60)
    print("TEST 7: Testing Prediction System")
    print("=" * 60)
    
    try:
        from modules.data_manager import DataManager
        from modules.feature_engineer import FeatureEngineer
        from modules.model_trainer import ModelTrainer
        from modules.early_warning_system import EarlyWarningSystem
        
        # Prepare data and train model
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=100)
        df = dm.preprocess_data(df)
        
        fe = FeatureEngineer()
        df = fe.create_all_features(df)
        
        trainer = ModelTrainer()
        X_train, X_test, y_train, y_test = trainer.prepare_data(df)
        trainer.train_random_forest()
        
        # Test prediction
        ews = EarlyWarningSystem(model=trainer.best_model)
        df_pred = ews.generate_risk_predictions(df, X_train.columns.tolist())
        
        risk_counts = df_pred['risk_level'].value_counts()
        
        print(f"✅ Predictions generated for {len(df_pred)} students")
        print(f"✅ Risk distribution:")
        for risk, count in risk_counts.items():
            print(f"   {risk}: {count}")
        
        return True
    except Exception as e:
        print(f"❌ Prediction failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_visualization():
    """Test visualization creation"""
    print("\n" + "=" * 60)
    print("TEST 8: Testing Visualization System")
    print("=" * 60)
    
    try:
        import matplotlib
        matplotlib.use('Agg')  # Non-interactive backend
        
        from modules.data_manager import DataManager
        from modules.eda_analyzer import EDAAnalyzer
        
        dm = DataManager()
        df = dm.generate_sample_dataset(n_samples=50)
        df = dm.preprocess_data(df)
        
        eda = EDAAnalyzer()
        eda.analyze_attendance_vs_performance(df)
        
        print(f"✅ Visualization created successfully")
        
        return True
    except Exception as e:
        print(f"❌ Visualization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║   STUDENT PERFORMANCE EARLY WARNING SYSTEM - TEST SUITE       ║")
    print("╚═══════════════════════════════════════════════════════════════╝")
    print("\n")
    
    tests = [
        ("Package Imports", test_imports),
        ("Project Modules", test_modules),
        ("Data Generation", test_data_generation),
        ("Data Preprocessing", test_preprocessing),
        ("Feature Engineering", test_feature_engineering),
        ("Model Training", test_model_training),
        ("Prediction System", test_prediction),
        ("Visualization", test_visualization)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ {test_name} - CRITICAL ERROR")
            print(f"   {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    print("\n" + "=" * 60)
    print(f"FINAL RESULT: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is ready to use.")
        print("\nRun: python main.py")
    else:
        print("\n⚠️ Some tests failed. Please check the errors above.")
        print("Try running: pip install -r requirements.txt")
    
    print("\n")

if __name__ == "__main__":
    run_all_tests()
