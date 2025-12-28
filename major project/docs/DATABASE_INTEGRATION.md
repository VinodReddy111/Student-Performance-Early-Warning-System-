# Database Integration Guide

## Overview

The Student Performance Early Warning System now uses **SQLite** database for structured data storage and management. This provides better query capabilities, data integrity, and professional data management compared to CSV files alone.

## Database Details

### Location
```
data/student_performance.db
```

### Database Engine
- **SQLite3** (built into Python, no installation required)
- Zero-configuration, file-based database
- ACID-compliant transactions
- Perfect for academic projects and prototypes

## Database Schema

### 1. **students** Table
Stores core student academic data.

| Column | Type | Description |
|--------|------|-------------|
| student_id | TEXT PRIMARY KEY | Unique student identifier |
| attendance_percentage | REAL | Percentage attendance (0-100) |
| internal_marks | REAL | Internal exam marks |
| assignment_scores | REAL | Assignment scores |
| study_hours | REAL | Daily study hours |
| previous_semester_grade | REAL | Previous semester grade |
| participation_score | REAL | Class participation score |
| final_grade | REAL | Final grade/score |

### 2. **predictions** Table
Stores ML model predictions and risk classifications.

| Column | Type | Description |
|--------|------|-------------|
| student_id | TEXT PRIMARY KEY | Foreign key to students table |
| predicted_grade | REAL | Predicted grade from ML model |
| risk_level | TEXT | Risk level (HIGH_RISK, MEDIUM_RISK, LOW_RISK) |
| risk_label | TEXT | Formatted risk label with emoji |

### 3. **engineered_features** Table
Stores computed feature engineering results.

| Column | Type | Description |
|--------|------|-------------|
| student_id | TEXT PRIMARY KEY | Foreign key to students table |
| attendance_risk_score | REAL | Computed attendance risk |
| academic_consistency_index | REAL | Academic consistency metric |
| engagement_score | REAL | Student engagement score |
| study_efficiency_score | REAL | Study efficiency metric |
| composite_risk_score | REAL | Overall composite risk |

### 4. **model_performance** Table
Stores ML model training metrics history.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PRIMARY KEY | Auto-increment ID |
| model_name | TEXT | Name of ML model |
| r2_score | REAL | R² coefficient score |
| rmse | REAL | Root Mean Square Error |
| mae | REAL | Mean Absolute Error |
| timestamp | TEXT | Training timestamp |

## Integration Points

### 1. Main Pipeline (`main.py`)

The main pipeline saves data to database after each module:

```python
# Initialize database
db_manager = DatabaseManager()

# Module 1: Save student data
db_manager.save_students(df_processed)

# Module 3: Save engineered features
db_manager.save_engineered_features(df_engineered)

# Module 4: Save model performance
for model_name, metrics in model_trainer.model_scores.items():
    db_manager.save_model_performance(
        model_name, 
        metrics['test_r2'], 
        metrics['test_rmse'], 
        metrics['test_mae']
    )

# Module 5: Save predictions
db_manager.save_predictions(df_predictions)
```

### 2. Dashboard (`dashboard_dash.py`)

The dashboard loads data from database:

```python
# Initialize database manager
db_manager = DatabaseManager()

# Load predictions
predictions = db_manager.load_predictions()

# Load student data
data = db_manager.load_students()

# Load complete data with features
data_with_features = predictions.copy()
```

### 3. Fallback Mechanism

Both systems have CSV fallback if database is empty:

```python
if predictions is None or len(predictions) == 0:
    # Fallback to CSV
    predictions = pd.read_csv(predictions_path)
```

## DatabaseManager Methods

### Save Methods

#### `save_students(df)`
Saves student data to students table.
- **Parameters**: DataFrame with student data
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.save_students(df_processed)
  ```

#### `save_predictions(df)`
Saves prediction results to predictions table.
- **Parameters**: DataFrame with predictions
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.save_predictions(df_predictions)
  ```

#### `save_engineered_features(df)`
Saves engineered features to engineered_features table.
- **Parameters**: DataFrame with features
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.save_engineered_features(df_engineered)
  ```

#### `save_model_performance(model_name, r2_score, rmse, mae)`
Saves model metrics to model_performance table.
- **Parameters**: 
  - model_name (str): Name of the model
  - r2_score (float): R² score
  - rmse (float): Root Mean Square Error
  - mae (float): Mean Absolute Error
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.save_model_performance('Linear Regression', 0.69, 5.48, 4.46)
  ```

### Load Methods

#### `load_students()`
Loads all student data.
- **Returns**: DataFrame or None
- **Example**:
  ```python
  students = db.load_students()
  ```

#### `load_predictions()`
Loads all predictions with risk levels.
- **Returns**: DataFrame or None
- **Example**:
  ```python
  predictions = db.load_predictions()
  ```

#### `load_complete_data()`
Loads combined data from all tables.
- **Returns**: DataFrame with all student info, features, and predictions
- **Example**:
  ```python
  complete_data = db.load_complete_data()
  ```

### Query Methods

#### `get_high_risk_students()`
Gets students classified as HIGH_RISK.
- **Returns**: DataFrame of high-risk students
- **Example**:
  ```python
  high_risk = db.get_high_risk_students()
  ```

#### `get_student_by_id(student_id)`
Gets complete data for a specific student.
- **Parameters**: student_id (str)
- **Returns**: DataFrame with single student
- **Example**:
  ```python
  student = db.get_student_by_id('STU0001')
  ```

#### `get_statistics()`
Gets comprehensive database statistics.
- **Returns**: Dictionary with stats for all tables
- **Example**:
  ```python
  stats = db.get_statistics()
  print(f"Total students: {stats['students']['total_count']}")
  print(f"High risk: {stats['predictions']['high_risk']}")
  ```

### Utility Methods

#### `export_to_csv(output_dir)`
Exports all tables to CSV files.
- **Parameters**: output_dir (str) - directory for CSV files
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.export_to_csv('data/exports')
  ```

#### `clear_all_data()`
⚠️ **WARNING**: Deletes all data from all tables.
- **Returns**: Boolean (success/failure)
- **Example**:
  ```python
  db.clear_all_data()
  ```

## Database Management Utility

A command-line utility is provided for database operations.

### Launch Database Manager

**Windows Batch:**
```bash
manage_database.bat
```

**PowerShell:**
```bash
.\manage_database.ps1
```

### Available Operations

1. **View Database Statistics**
   - Total students, predictions, features
   - Risk distribution (high/medium/low)
   - Best model information
   - Average grades and metrics

2. **List All Students**
   - Display first 10 students
   - Key columns: ID, attendance, marks, grades

3. **Get High-Risk Students**
   - Filter students with HIGH_RISK classification
   - Display risk metrics and predictions

4. **Search Student by ID**
   - Enter student ID
   - View complete student profile

5. **Export Data to CSV**
   - Export all tables
   - Export students only
   - Export predictions only
   - Saved to `data/exports/` directory

6. **Clear All Data** ⚠️
   - Requires confirmation: "DELETE ALL"
   - Permanently removes all data

7. **View Database Info**
   - Database location
   - File size
   - Table structure

### Example Usage

```
📋 Available Operations:
----------------------------------------------------------------------
1. View database statistics
2. List all students
3. Get high-risk students
4. Search student by ID
5. Export data to CSV
6. Clear all data (⚠️ WARNING)
7. View database info
0. Exit
----------------------------------------------------------------------

Enter your choice (0-7): 1

📊 Database Statistics:
----------------------------------------------------------------------

📚 Students:
   Total Count: 500
   Average Grade: 66.01
   Min Grade: 40
   Max Grade: 92

🎯 Predictions:
   Total Predictions: 500
   High Risk: 12 (2.4%)
   Medium Risk: 348 (69.6%)
   Low Risk: 140 (28.0%)

⚙️ Engineered Features:
   Total Records: 500

🤖 Model Performance:
   Models Trained: 3
   Best Model: Linear Regression
   Best R² Score: 0.6905
```

## Advantages of Database Integration

### 1. **Structured Storage**
- Proper data relationships (foreign keys)
- Data integrity constraints
- Type validation

### 2. **Query Capabilities**
- Fast lookups by student ID
- Filter by risk level
- Aggregate statistics
- Complex joins

### 3. **Data Management**
- Easy backups (single file)
- Transaction support
- Concurrent access
- Version tracking

### 4. **Scalability**
- Can handle thousands of records
- Indexed searches
- Efficient storage

### 5. **Professional Approach**
- Industry-standard practice
- Better than CSV for complex data
- Prepared for future enhancements

## Maintenance

### Backup Database

Simply copy the database file:
```bash
copy data\student_performance.db data\backups\student_performance_backup.db
```

### Reset Database

Delete the database file to recreate:
```bash
del data\student_performance.db
python src\main.py  # Will create new database
```

### Check Database Size

```python
import os
size = os.path.getsize('data/student_performance.db')
print(f"Database size: {size / 1024:.2f} KB")
```

## Future Enhancements

### Possible Additions:

1. **User Authentication**
   - Add users table
   - Role-based access
   - Login history

2. **Historical Tracking**
   - Student progress over time
   - Model performance trends
   - Intervention outcomes

3. **Advanced Queries**
   - Cohort analysis
   - Comparative statistics
   - Trend predictions

4. **Data Visualization**
   - Query-based dashboards
   - Real-time statistics
   - Custom reports

5. **Migration to PostgreSQL/MySQL**
   - Easy migration path
   - Same SQLAlchemy ORM
   - Cloud database support

## Troubleshooting

### Database Locked Error

If you get "database is locked":
- Close all programs accessing the database
- Restart Python kernel
- Check for background processes

### Empty Results

If queries return empty:
- Run `main.py` first to populate database
- Check database file exists
- Verify table creation

### Corrupted Database

If database is corrupted:
1. Delete `data/student_performance.db`
2. Run `main.py` to recreate
3. Dashboard will automatically load new data

## Summary

The SQLite integration provides:
- ✅ Professional data storage
- ✅ Fast queries and lookups
- ✅ Data integrity and validation
- ✅ Easy backup and restore
- ✅ Command-line management utility
- ✅ Seamless CSV fallback
- ✅ Zero additional dependencies
- ✅ Perfect for academic projects

The system maintains **backward compatibility** with CSV files while providing modern database capabilities for better data management.
