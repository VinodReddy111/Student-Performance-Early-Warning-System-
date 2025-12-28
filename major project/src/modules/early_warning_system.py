"""
Module 5: Prediction & Early Warning System
Classifies students into risk levels and generates warnings
"""

import pandas as pd
import numpy as np
import config
import os

class EarlyWarningSystem:
    """
    Early warning system for at-risk student identification
    """
    
    def __init__(self, model=None):
        self.model = model
        self.risk_levels = {
            'LOW_RISK': '🟢 Low Risk',
            'MEDIUM_RISK': '🟡 Medium Risk',
            'HIGH_RISK': '🔴 High Risk'
        }
    
    def classify_risk_level(self, predicted_grade):
        """
        Classify student into risk levels based on predicted grade
        
        Args:
            predicted_grade: Predicted final grade
            
        Returns:
            Risk level string
        """
        if predicted_grade >= config.RISK_THRESHOLDS['LOW_RISK']:
            return 'LOW_RISK'
        elif predicted_grade >= config.RISK_THRESHOLDS['MEDIUM_RISK']:
            return 'MEDIUM_RISK'
        else:
            return 'HIGH_RISK'
    
    def predict_performance(self, X):
        """
        Predict student performance
        
        Args:
            X: Feature matrix
            
        Returns:
            Array of predictions
        """
        if self.model is None:
            raise ValueError("Model not set. Please provide a trained model.")
        
        predictions = self.model.predict(X)
        return predictions
    
    def generate_risk_predictions(self, df, feature_columns):
        """
        Generate risk predictions for all students
        
        Args:
            df: Input DataFrame
            feature_columns: List of feature column names
            
        Returns:
            DataFrame with predictions and risk levels
        """
        df_result = df.copy()
        
        # Prepare features
        X = df[feature_columns]
        
        # Predict
        predictions = self.predict_performance(X)
        
        # Add predictions to dataframe
        df_result['predicted_grade'] = predictions
        
        # Classify risk levels
        df_result['risk_level'] = df_result['predicted_grade'].apply(self.classify_risk_level)
        df_result['risk_label'] = df_result['risk_level'].map(self.risk_levels)
        
        # Calculate prediction confidence (simple heuristic)
        if 'final_grade' in df_result.columns:
            df_result['prediction_error'] = abs(df_result['final_grade'] - df_result['predicted_grade'])
        
        return df_result
    
    def identify_at_risk_students(self, df_predictions, risk_level='HIGH_RISK'):
        """
        Identify students at specified risk level
        
        Args:
            df_predictions: DataFrame with predictions
            risk_level: Risk level to filter
            
        Returns:
            DataFrame of at-risk students
        """
        at_risk = df_predictions[df_predictions['risk_level'] == risk_level].copy()
        
        # Sort by predicted grade (most at-risk first)
        at_risk = at_risk.sort_values('predicted_grade')
        
        return at_risk
    
    def generate_early_warning_report(self, df_predictions):
        """
        Generate comprehensive early warning report
        
        Args:
            df_predictions: DataFrame with predictions and risk levels
            
        Returns:
            Dictionary with warning statistics
        """
        total_students = len(df_predictions)
        
        # Count students by risk level
        risk_counts = df_predictions['risk_level'].value_counts().to_dict()
        
        high_risk_count = risk_counts.get('HIGH_RISK', 0)
        medium_risk_count = risk_counts.get('MEDIUM_RISK', 0)
        low_risk_count = risk_counts.get('LOW_RISK', 0)
        
        # Calculate percentages
        high_risk_pct = (high_risk_count / total_students) * 100
        medium_risk_pct = (medium_risk_count / total_students) * 100
        low_risk_pct = (low_risk_count / total_students) * 100
        
        # Identify critical cases (very low predicted grades)
        critical_threshold = 30
        critical_cases = df_predictions[df_predictions['predicted_grade'] < critical_threshold]
        
        # Generate report
        print("\n" + "="*60)
        print("⚠️  EARLY WARNING SYSTEM REPORT")
        print("="*60)
        print(f"\n📊 Total Students Analyzed: {total_students}")
        print(f"\n🔴 HIGH RISK Students: {high_risk_count} ({high_risk_pct:.1f}%)")
        print(f"   Predicted Grade < {config.RISK_THRESHOLDS['MEDIUM_RISK']}")
        print(f"\n🟡 MEDIUM RISK Students: {medium_risk_count} ({medium_risk_pct:.1f}%)")
        print(f"   Predicted Grade: {config.RISK_THRESHOLDS['MEDIUM_RISK']}-{config.RISK_THRESHOLDS['LOW_RISK']}")
        print(f"\n🟢 LOW RISK Students: {low_risk_count} ({low_risk_pct:.1f}%)")
        print(f"   Predicted Grade >= {config.RISK_THRESHOLDS['LOW_RISK']}")
        
        if len(critical_cases) > 0:
            print(f"\n🚨 CRITICAL CASES: {len(critical_cases)} students")
            print(f"   Predicted Grade < {critical_threshold} (Immediate intervention required)")
        
        print("\n" + "="*60 + "\n")
        
        return {
            'total_students': total_students,
            'high_risk': high_risk_count,
            'medium_risk': medium_risk_count,
            'low_risk': low_risk_count,
            'critical_cases': len(critical_cases),
            'high_risk_pct': high_risk_pct,
            'medium_risk_pct': medium_risk_pct,
            'low_risk_pct': low_risk_pct
        }
    
    def generate_student_alerts(self, at_risk_students, output_path=None):
        """
        Generate individual student alerts
        
        Args:
            at_risk_students: DataFrame of at-risk students
            output_path: Path to save alerts
            
        Returns:
            DataFrame with alert details
        """
        alerts = []
        
        for idx, student in at_risk_students.iterrows():
            alert = {
                'student_id': student.get('student_id', f'Unknown_{idx}'),
                'predicted_grade': student['predicted_grade'],
                'risk_level': student['risk_label'],
                'alert_message': self._generate_alert_message(student),
                'recommended_actions': self._recommend_actions(student)
            }
            alerts.append(alert)
        
        alerts_df = pd.DataFrame(alerts)
        
        if output_path is None:
            output_path = os.path.join(config.RESULTS_DIR, 'student_alerts.csv')
        
        alerts_df.to_csv(output_path, index=False)
        print(f"✅ Student alerts saved: {output_path}")
        
        return alerts_df
    
    def _generate_alert_message(self, student):
        """
        Generate personalized alert message for student
        """
        pred_grade = student['predicted_grade']
        risk = student['risk_level']
        
        if risk == 'HIGH_RISK':
            return f"URGENT: Student predicted to score {pred_grade:.1f}. Immediate intervention required."
        elif risk == 'MEDIUM_RISK':
            return f"WARNING: Student predicted to score {pred_grade:.1f}. Monitor closely and provide support."
        else:
            return f"Student performing well. Predicted score: {pred_grade:.1f}"
    
    def _recommend_actions(self, student):
        """
        Recommend actions based on student data
        """
        actions = []
        
        # Check attendance
        if 'attendance_percentage' in student and student['attendance_percentage'] < config.ATTENDANCE_RISK_THRESHOLD:
            actions.append("Improve attendance (currently below 65%)")
        
        # Check internal marks
        if 'internal_marks' in student and student['internal_marks'] < 50:
            actions.append("Focus on internal assessments")
        
        # Check study hours
        if 'study_hours' in student and student['study_hours'] < 3:
            actions.append("Increase study hours (recommend 4-5 hours/day)")
        
        # Check participation
        if 'participation_score' in student and student['participation_score'] < 5:
            actions.append("Increase class participation and engagement")
        
        if not actions:
            actions.append("Continue current efforts")
        
        return " | ".join(actions)
    
    def save_predictions(self, df_predictions, filename='predictions.csv'):
        """
        Save prediction results
        
        Args:
            df_predictions: DataFrame with predictions
            filename: Output filename
        """
        output_path = os.path.join(config.RESULTS_DIR, filename)
        df_predictions.to_csv(output_path, index=False)
        print(f"✅ Predictions saved: {output_path}")
