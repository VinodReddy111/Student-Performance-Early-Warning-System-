"""
Module 7: Visualization Dashboard
Creates comprehensive visualization dashboards and reports
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import config
import dash
from dash import dcc, html

class VisualizationDashboard:
    """
    Creates interactive and static visualizations for the system
    """
    
    def __init__(self):
        sns.set_style("whitegrid")
        
    def plot_risk_distribution(self, df_predictions, save_path=None):
        """
        Plot distribution of students across risk levels
        
        Args:
            df_predictions: DataFrame with risk predictions
            save_path: Path to save visualization
        """
        risk_counts = df_predictions['risk_level'].value_counts()
        
        # Define colors and labels
        risk_labels = {
            'LOW_RISK': '🟢 Low Risk',
            'MEDIUM_RISK': '🟡 Medium Risk',
            'HIGH_RISK': '🔴 High Risk'
        }
        colors = {'LOW_RISK': '#2ecc71', 'MEDIUM_RISK': '#f39c12', 'HIGH_RISK': '#e74c3c'}
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # Pie chart
        labels = [risk_labels[level] for level in risk_counts.index]
        colors_list = [colors[level] for level in risk_counts.index]
        
        axes[0].pie(risk_counts.values, labels=labels, autopct='%1.1f%%',
                   colors=colors_list, startangle=90, textprops={'fontsize': 11})
        axes[0].set_title('Risk Level Distribution (Pie Chart)', fontsize=14, fontweight='bold', pad=20)
        
        # Bar chart
        bars = axes[1].bar(labels, risk_counts.values, color=colors_list, edgecolor='black', linewidth=1.5)
        axes[1].set_ylabel('Number of Students', fontsize=12)
        axes[1].set_title('Risk Level Distribution (Bar Chart)', fontsize=14, fontweight='bold', pad=20)
        axes[1].grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            axes[1].text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}',
                        ha='center', va='bottom', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'risk_distribution.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Risk distribution chart saved: {save_path}")
        plt.close()
    
    def plot_feature_vs_risk(self, df_predictions, feature='attendance_percentage', save_path=None):
        """
        Plot how a specific feature relates to risk levels
        
        Args:
            df_predictions: DataFrame with predictions
            feature: Feature to analyze
            save_path: Path to save plot
        """
        if feature not in df_predictions.columns:
            print(f"⚠️ Feature '{feature}' not found in data")
            return
        
        plt.figure(figsize=(12, 6))
        
        # Box plot
        risk_order = ['HIGH_RISK', 'MEDIUM_RISK', 'LOW_RISK']
        risk_labels = ['🔴 High Risk', '🟡 Medium Risk', '🟢 Low Risk']
        colors_palette = ['#e74c3c', '#f39c12', '#2ecc71']
        
        data_to_plot = [df_predictions[df_predictions['risk_level'] == risk][feature].values 
                       for risk in risk_order]
        
        bp = plt.boxplot(data_to_plot, labels=risk_labels, patch_artist=True,
                        notch=True, showmeans=True)
        
        # Color the boxes
        for patch, color in zip(bp['boxes'], colors_palette):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        plt.ylabel(feature.replace('_', ' ').title(), fontsize=12)
        plt.title(f'{feature.replace("_", " ").title()} by Risk Level', 
                 fontsize=14, fontweight='bold', pad=20)
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 
                                    f'{feature}_by_risk_level.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Feature vs risk plot saved: {save_path}")
        plt.close()
    
    def plot_student_wise_predictions(self, df_predictions, top_n=20, save_path=None):
        """
        Plot student-wise prediction report (top N at-risk students)
        
        Args:
            df_predictions: DataFrame with predictions
            top_n: Number of students to show
            save_path: Path to save plot
        """
        # Get top N at-risk students
        at_risk = df_predictions.nsmallest(top_n, 'predicted_grade')
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Prepare data
        students = at_risk['student_id'].values if 'student_id' in at_risk.columns else [f'S{i}' for i in range(len(at_risk))]
        predicted = at_risk['predicted_grade'].values
        actual = at_risk['final_grade'].values if 'final_grade' in at_risk.columns else None
        
        x = np.arange(len(students))
        width = 0.35
        
        # Plot bars
        bars1 = ax.bar(x - width/2, predicted, width, label='Predicted Grade', 
                      color='#e74c3c', alpha=0.8, edgecolor='black')
        
        if actual is not None:
            bars2 = ax.bar(x + width/2, actual, width, label='Actual Grade', 
                         color='#3498db', alpha=0.8, edgecolor='black')
        
        ax.set_xlabel('Student ID', fontsize=12)
        ax.set_ylabel('Grade', fontsize=12)
        ax.set_title(f'Top {top_n} At-Risk Students - Predicted vs Actual Grades', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(students, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        ax.axhline(y=40, color='orange', linestyle='--', linewidth=2, label='Passing Grade')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'student_wise_predictions.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Student-wise predictions saved: {save_path}")
        plt.close()
    
    def plot_trend_analysis(self, df_predictions, save_path=None):
        """
        Plot trend analysis of various metrics
        
        Args:
            df_predictions: DataFrame with predictions
            save_path: Path to save plot
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Grade distribution
        axes[0, 0].hist(df_predictions['predicted_grade'], bins=30, color='skyblue', 
                       edgecolor='black', alpha=0.7, label='Predicted')
        if 'final_grade' in df_predictions.columns:
            axes[0, 0].hist(df_predictions['final_grade'], bins=30, color='coral', 
                          edgecolor='black', alpha=0.5, label='Actual')
        axes[0, 0].set_xlabel('Grade', fontsize=11)
        axes[0, 0].set_ylabel('Frequency', fontsize=11)
        axes[0, 0].set_title('Grade Distribution', fontsize=12, fontweight='bold')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Attendance vs Predicted Grade
        if 'attendance_percentage' in df_predictions.columns:
            scatter = axes[0, 1].scatter(df_predictions['attendance_percentage'], 
                                       df_predictions['predicted_grade'],
                                       c=df_predictions['predicted_grade'],
                                       cmap='RdYlGn', alpha=0.6, edgecolors='black', linewidth=0.5)
            axes[0, 1].set_xlabel('Attendance %', fontsize=11)
            axes[0, 1].set_ylabel('Predicted Grade', fontsize=11)
            axes[0, 1].set_title('Attendance vs Predicted Performance', fontsize=12, fontweight='bold')
            axes[0, 1].grid(True, alpha=0.3)
            plt.colorbar(scatter, ax=axes[0, 1], label='Grade')
        
        # 3. Risk Score Distribution
        if 'composite_risk_score' in df_predictions.columns:
            axes[1, 0].hist(df_predictions['composite_risk_score'], bins=30, 
                          color='purple', edgecolor='black', alpha=0.7)
            axes[1, 0].set_xlabel('Composite Risk Score', fontsize=11)
            axes[1, 0].set_ylabel('Frequency', fontsize=11)
            axes[1, 0].set_title('Risk Score Distribution', fontsize=12, fontweight='bold')
            axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Performance by Risk Level
        risk_order = ['HIGH_RISK', 'MEDIUM_RISK', 'LOW_RISK']
        risk_labels = ['High Risk', 'Medium Risk', 'Low Risk']
        avg_grades = [df_predictions[df_predictions['risk_level'] == risk]['predicted_grade'].mean() 
                     for risk in risk_order]
        colors = ['#e74c3c', '#f39c12', '#2ecc71']
        
        bars = axes[1, 1].bar(risk_labels, avg_grades, color=colors, edgecolor='black', linewidth=1.5)
        axes[1, 1].set_ylabel('Average Predicted Grade', fontsize=11)
        axes[1, 1].set_title('Average Grade by Risk Level', fontsize=12, fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            axes[1, 1].text(bar.get_x() + bar.get_width()/2., height,
                          f'{height:.1f}',
                          ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.suptitle('Comprehensive Trend Analysis', fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'trend_analysis.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Trend analysis saved: {save_path}")
        plt.close()
    
    def create_interactive_dashboard(self, df_predictions, save_path=None):
        """
        Create interactive Plotly dashboard
        
        Args:
            df_predictions: DataFrame with predictions
            save_path: Path to save HTML dashboard
        """
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Risk Level Distribution', 'Grade vs Attendance',
                          'Predicted Grade Distribution', 'Risk Score by Category'),
            specs=[[{'type': 'pie'}, {'type': 'scatter'}],
                   [{'type': 'histogram'}, {'type': 'bar'}]]
        )
        
        # 1. Pie chart - Risk distribution
        risk_counts = df_predictions['risk_level'].value_counts()
        colors_map = {'LOW_RISK': '#2ecc71', 'MEDIUM_RISK': '#f39c12', 'HIGH_RISK': '#e74c3c'}
        colors = [colors_map[level] for level in risk_counts.index]
        
        fig.add_trace(go.Pie(labels=risk_counts.index, values=risk_counts.values,
                            marker=dict(colors=colors)), row=1, col=1)
        
        # 2. Scatter - Grade vs Attendance
        if 'attendance_percentage' in df_predictions.columns:
            fig.add_trace(go.Scatter(
                x=df_predictions['attendance_percentage'],
                y=df_predictions['predicted_grade'],
                mode='markers',
                marker=dict(color=df_predictions['predicted_grade'], 
                          colorscale='RdYlGn', showscale=True),
                text=df_predictions.get('student_id', ''),
                hovertemplate='<b>%{text}</b><br>Attendance: %{x}%<br>Grade: %{y:.1f}<extra></extra>'
            ), row=1, col=2)
        
        # 3. Histogram - Predicted grades
        fig.add_trace(go.Histogram(x=df_predictions['predicted_grade'], 
                                  marker_color='skyblue'), row=2, col=1)
        
        # 4. Bar chart - Average grade by risk
        risk_order = ['HIGH_RISK', 'MEDIUM_RISK', 'LOW_RISK']
        avg_grades = [df_predictions[df_predictions['risk_level'] == risk]['predicted_grade'].mean() 
                     for risk in risk_order]
        fig.add_trace(go.Bar(x=risk_order, y=avg_grades, 
                           marker_color=['#e74c3c', '#f39c12', '#2ecc71']), row=2, col=2)
        
        # Update layout
        fig.update_layout(
            title_text="Student Performance Early Warning System - Interactive Dashboard",
            title_font_size=18,
            showlegend=False,
            height=800
        )
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'interactive_dashboard.html')
        
        fig.write_html(save_path)
        print(f"✅ Interactive dashboard saved: {save_path}")
    
    def generate_complete_dashboard(self, df_predictions):
        """
        Generate complete visualization dashboard
        
        Args:
            df_predictions: DataFrame with predictions
        """
        print("\n" + "="*60)
        print("📊 GENERATING VISUALIZATION DASHBOARD")
        print("="*60 + "\n")
        
        self.plot_risk_distribution(df_predictions)
        
        # Plot key features vs risk
        key_features = ['attendance_percentage', 'internal_marks', 'study_hours']
        for feature in key_features:
            if feature in df_predictions.columns:
                self.plot_feature_vs_risk(df_predictions, feature)
        
        self.plot_student_wise_predictions(df_predictions)
        self.plot_trend_analysis(df_predictions)
        self.create_interactive_dashboard(df_predictions)
        
        print("\n" + "="*60)
        print("✅ VISUALIZATION DASHBOARD COMPLETED")
        print("="*60 + "\n")


