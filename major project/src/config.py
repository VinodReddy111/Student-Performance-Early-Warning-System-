"""
Configuration file for Student Performance Early Warning System
"""

import os

# Project Paths - Navigate up from src/ to project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
RESULTS_DIR = os.path.join(BASE_DIR, 'results')
VISUALIZATIONS_DIR = os.path.join(RESULTS_DIR, 'visualizations')

# Database Path
DATABASE_PATH = os.path.join(DATA_DIR, 'student_performance.db')

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, RESULTS_DIR, VISUALIZATIONS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Risk Level Thresholds
RISK_THRESHOLDS = {
    'LOW_RISK': 70,      # Score >= 70
    'MEDIUM_RISK': 50,   # 50 <= Score < 70
    'HIGH_RISK': 50      # Score < 50
}

# Attendance Threshold
ATTENDANCE_RISK_THRESHOLD = 65  # Below 65% is high risk

# Feature Names
FEATURE_COLUMNS = [
    'attendance_percentage',
    'internal_marks',
    'assignment_scores',
    'study_hours',
    'previous_semester_grade',
    'participation_score'
]

TARGET_COLUMN = 'final_grade'

# Model Parameters
RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5

# Model Names
MODELS = {
    'Linear Regression': 'linear_regression',
    'Logistic Regression': 'logistic_regression',
    'Random Forest': 'random_forest',
    'XGBoost': 'xgboost'
}
