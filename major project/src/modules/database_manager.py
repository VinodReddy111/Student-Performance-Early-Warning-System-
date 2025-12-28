"""
Database Manager Module - SQLite Integration
Handles all database operations for the Student Performance Early Warning System
"""

import sqlite3
import pandas as pd
import os
from pathlib import Path

class DatabaseManager:
    """
    Manages SQLite database operations for student data and predictions
    """
    
    def __init__(self, db_path='data/student_performance.db'):
        """Initialize database connection"""
        self.db_path = db_path
        self.ensure_database_directory()
        self.conn = None
        self.create_tables()
    
    def ensure_database_directory(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
    
    def connect(self):
        """Create database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            return self.conn
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")
            return None
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def create_tables(self):
        """Create all required tables"""
        conn = self.connect()
        if not conn:
            return
        
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                attendance_percentage INTEGER,
                internal_marks INTEGER,
                assignment_scores INTEGER,
                study_hours INTEGER,
                previous_semester_grade INTEGER,
                participation_score INTEGER,
                final_grade INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT,
                predicted_grade INTEGER,
                risk_level TEXT,
                risk_label TEXT,
                prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')
        
        # Model performance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS model_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name TEXT,
                r2_score REAL,
                rmse REAL,
                mae REAL,
                train_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Engineered features table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS engineered_features (
                student_id TEXT PRIMARY KEY,
                attendance_risk_score REAL,
                academic_consistency_index REAL,
                engagement_score REAL,
                study_efficiency_score REAL,
                composite_risk_score REAL,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')
        
        conn.commit()
        self.close()
        print("✅ Database tables created successfully")
    
    def save_students(self, df):
        """Save student data to database"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            # Select only base student columns
            student_cols = ['student_id', 'attendance_percentage', 'internal_marks', 
                          'assignment_scores', 'study_hours', 'previous_semester_grade',
                          'participation_score', 'final_grade']
            
            student_df = df[student_cols].copy()
            
            # Clear existing data
            cursor = conn.cursor()
            cursor.execute('DELETE FROM students')
            
            # Insert new data
            student_df.to_sql('students', conn, if_exists='append', index=False)
            conn.commit()
            
            print(f"✅ Saved {len(student_df)} students to database")
            return True
            
        except Exception as e:
            print(f"Error saving students: {e}")
            conn.rollback()
            return False
        finally:
            self.close()
    
    def save_engineered_features(self, df):
        """Save engineered features to database"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            # Select only engineered feature columns
            feature_cols = ['student_id', 'attendance_risk_score', 'academic_consistency_index',
                          'engagement_score', 'study_efficiency_score', 'composite_risk_score']
            
            # Check which columns exist
            available_cols = [col for col in feature_cols if col in df.columns]
            
            if len(available_cols) > 1:  # At least student_id + one feature
                feature_df = df[available_cols].copy()
                
                # Clear existing data
                cursor = conn.cursor()
                cursor.execute('DELETE FROM engineered_features')
                
                # Insert new data
                feature_df.to_sql('engineered_features', conn, if_exists='append', index=False)
                conn.commit()
                
                print(f"✅ Saved engineered features to database")
                return True
            
        except Exception as e:
            print(f"Error saving engineered features: {e}")
            conn.rollback()
            return False
        finally:
            self.close()
    
    def save_predictions(self, df):
        """Save predictions to database"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            # Select prediction columns
            pred_cols = ['student_id', 'predicted_grade', 'risk_level', 'risk_label']
            
            # Check which columns exist
            available_cols = [col for col in pred_cols if col in df.columns]
            
            if 'student_id' in available_cols and 'predicted_grade' in available_cols:
                pred_df = df[available_cols].copy()
                
                # Clear existing predictions
                cursor = conn.cursor()
                cursor.execute('DELETE FROM predictions')
                
                # Insert new predictions
                pred_df.to_sql('predictions', conn, if_exists='append', index=False)
                conn.commit()
                
                print(f"✅ Saved {len(pred_df)} predictions to database")
                return True
            
        except Exception as e:
            print(f"Error saving predictions: {e}")
            conn.rollback()
            return False
        finally:
            self.close()
    
    def save_model_performance(self, model_name, r2_score, rmse, mae):
        """Save model performance metrics"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO model_performance (model_name, r2_score, rmse, mae)
                VALUES (?, ?, ?, ?)
            ''', (model_name, r2_score, rmse, mae))
            
            conn.commit()
            print(f"✅ Saved {model_name} performance to database")
            return True
            
        except Exception as e:
            print(f"Error saving model performance: {e}")
            conn.rollback()
            return False
        finally:
            self.close()
    
    def load_students(self):
        """Load student data from database"""
        conn = self.connect()
        if not conn:
            return pd.DataFrame()
        
        try:
            df = pd.read_sql_query('SELECT * FROM students', conn)
            print(f"✅ Loaded {len(df)} students from database")
            return df
        except Exception as e:
            print(f"Error loading students: {e}")
            return pd.DataFrame()
        finally:
            self.close()
    
    def load_predictions(self):
        """Load predictions with student data"""
        conn = self.connect()
        if not conn:
            return pd.DataFrame()
        
        try:
            query = '''
                SELECT 
                    s.*,
                    p.predicted_grade,
                    p.risk_level,
                    p.risk_label,
                    p.prediction_date
                FROM students s
                LEFT JOIN predictions p ON s.student_id = p.student_id
            '''
            df = pd.read_sql_query(query, conn)
            print(f"✅ Loaded {len(df)} predictions from database")
            return df
        except Exception as e:
            print(f"Error loading predictions: {e}")
            return pd.DataFrame()
        finally:
            self.close()
    
    def load_complete_data(self):
        """Load complete dataset with all features"""
        conn = self.connect()
        if not conn:
            return pd.DataFrame()
        
        try:
            query = '''
                SELECT 
                    s.*,
                    f.attendance_risk_score,
                    f.academic_consistency_index,
                    f.engagement_score,
                    f.study_efficiency_score,
                    f.composite_risk_score,
                    p.predicted_grade,
                    p.risk_level,
                    p.risk_label
                FROM students s
                LEFT JOIN engineered_features f ON s.student_id = f.student_id
                LEFT JOIN predictions p ON s.student_id = p.student_id
            '''
            df = pd.read_sql_query(query, conn)
            print(f"✅ Loaded complete data for {len(df)} students from database")
            return df
        except Exception as e:
            print(f"Error loading complete data: {e}")
            return pd.DataFrame()
        finally:
            self.close()
    
    def get_high_risk_students(self):
        """Get list of high-risk students"""
        conn = self.connect()
        if not conn:
            return pd.DataFrame()
        
        try:
            query = '''
                SELECT 
                    s.student_id,
                    s.attendance_percentage,
                    s.study_hours,
                    s.final_grade,
                    p.predicted_grade,
                    p.risk_level
                FROM students s
                JOIN predictions p ON s.student_id = p.student_id
                WHERE p.risk_level = 'High Risk'
                ORDER BY p.predicted_grade ASC
            '''
            df = pd.read_sql_query(query, conn)
            return df
        except Exception as e:
            print(f"Error loading high-risk students: {e}")
            return pd.DataFrame()
        finally:
            self.close()
    
    def get_model_history(self):
        """Get model performance history"""
        conn = self.connect()
        if not conn:
            return pd.DataFrame()
        
        try:
            query = 'SELECT * FROM model_performance ORDER BY train_date DESC'
            df = pd.read_sql_query(query, conn)
            return df
        except Exception as e:
            print(f"Error loading model history: {e}")
            return pd.DataFrame()
        finally:
            self.close()
    
    def get_student_by_id(self, student_id):
        """Get individual student data"""
        conn = self.connect()
        if not conn:
            return None
        
        try:
            query = '''
                SELECT 
                    s.*,
                    f.attendance_risk_score,
                    f.academic_consistency_index,
                    f.engagement_score,
                    f.study_efficiency_score,
                    f.composite_risk_score,
                    p.predicted_grade,
                    p.risk_level,
                    p.risk_label
                FROM students s
                LEFT JOIN engineered_features f ON s.student_id = f.student_id
                LEFT JOIN predictions p ON s.student_id = p.student_id
                WHERE s.student_id = ?
            '''
            df = pd.read_sql_query(query, conn, params=(student_id,))
            return df.iloc[0] if len(df) > 0 else None
        except Exception as e:
            print(f"Error loading student: {e}")
            return None
        finally:
            self.close()
    
    def get_statistics(self):
        """Get database statistics"""
        conn = self.connect()
        if not conn:
            return {}
        
        try:
            cursor = conn.cursor()
            
            stats = {}
            
            # Total students
            cursor.execute('SELECT COUNT(*) FROM students')
            stats['total_students'] = cursor.fetchone()[0]
            
            # Risk distribution
            cursor.execute('''
                SELECT risk_level, COUNT(*) 
                FROM predictions 
                GROUP BY risk_level
            ''')
            stats['risk_distribution'] = dict(cursor.fetchall())
            
            # Average grades
            cursor.execute('SELECT AVG(final_grade) FROM students')
            stats['avg_grade'] = cursor.fetchone()[0]
            
            # Average predicted grade
            cursor.execute('SELECT AVG(predicted_grade) FROM predictions')
            stats['avg_predicted'] = cursor.fetchone()[0]
            
            return stats
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
        finally:
            self.close()
    
    def clear_all_data(self):
        """Clear all data from database (useful for testing)"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM predictions')
            cursor.execute('DELETE FROM engineered_features')
            cursor.execute('DELETE FROM students')
            cursor.execute('DELETE FROM model_performance')
            conn.commit()
            print("✅ All data cleared from database")
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            conn.rollback()
            return False
        finally:
            self.close()
    
    def export_to_csv(self, output_dir='results'):
        """Export all database tables to CSV files"""
        conn = self.connect()
        if not conn:
            return False
        
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Export students
            students_df = pd.read_sql_query('SELECT * FROM students', conn)
            students_df.to_csv(f'{output_dir}/students_export.csv', index=False)
            
            # Export predictions
            predictions_df = pd.read_sql_query('SELECT * FROM predictions', conn)
            predictions_df.to_csv(f'{output_dir}/predictions_export.csv', index=False)
            
            # Export complete data
            complete_df = self.load_complete_data()
            complete_df.to_csv(f'{output_dir}/complete_data_export.csv', index=False)
            
            print(f"✅ Database exported to CSV files in {output_dir}/")
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
        finally:
            self.close()
