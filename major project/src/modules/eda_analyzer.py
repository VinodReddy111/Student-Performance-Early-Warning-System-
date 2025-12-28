"""
Module 2: Exploratory Data Analysis (EDA)
Performs comprehensive analysis and visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import config

class EDAAnalyzer:
    """
    Performs Exploratory Data Analysis with visualizations
    """
    
    def __init__(self):
        # Set style for better visualizations
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        
    def analyze_attendance_vs_performance(self, df, save_path=None):
        """
        Analyze relationship between attendance and final performance
        """
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Scatter plot
        axes[0].scatter(df['attendance_percentage'], df['final_grade'], alpha=0.6, color='steelblue')
        axes[0].set_xlabel('Attendance Percentage', fontsize=12)
        axes[0].set_ylabel('Final Grade', fontsize=12)
        axes[0].set_title('Attendance vs Final Performance', fontsize=14, fontweight='bold')
        axes[0].grid(True, alpha=0.3)
        
        # Add trend line
        z = np.polyfit(df['attendance_percentage'], df['final_grade'], 1)
        p = np.poly1d(z)
        axes[0].plot(df['attendance_percentage'], p(df['attendance_percentage']), 
                     "r--", linewidth=2, label='Trend')
        axes[0].legend()
        
        # Box plot by attendance categories
        df['attendance_category'] = pd.cut(df['attendance_percentage'], 
                                           bins=[0, 50, 75, 100],
                                           labels=['Low (<50%)', 'Medium (50-75%)', 'High (>75%)'])
        
        df.boxplot(column='final_grade', by='attendance_category', ax=axes[1])
        axes[1].set_xlabel('Attendance Category', fontsize=12)
        axes[1].set_ylabel('Final Grade', fontsize=12)
        axes[1].set_title('Performance by Attendance Category', fontsize=14, fontweight='bold')
        plt.suptitle('')  # Remove default title
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'attendance_vs_performance.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Attendance analysis saved: {save_path}")
        plt.close()
        
        # Drop temporary column
        df.drop('attendance_category', axis=1, inplace=True)
        
    def visualize_marks_distribution(self, df, save_path=None):
        """
        Visualize distribution of various marks
        """
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        
        marks_columns = ['attendance_percentage', 'internal_marks', 'assignment_scores', 
                        'previous_semester_grade', 'participation_score', 'final_grade']
        
        for idx, col in enumerate(marks_columns):
            row = idx // 3
            col_idx = idx % 3
            
            axes[row, col_idx].hist(df[col], bins=30, color='skyblue', edgecolor='black', alpha=0.7)
            axes[row, col_idx].set_xlabel(col.replace('_', ' ').title(), fontsize=11)
            axes[row, col_idx].set_ylabel('Frequency', fontsize=11)
            axes[row, col_idx].set_title(f'Distribution of {col.replace("_", " ").title()}', 
                                        fontsize=12, fontweight='bold')
            axes[row, col_idx].grid(True, alpha=0.3)
            
            # Add mean line
            mean_val = df[col].mean()
            axes[row, col_idx].axvline(mean_val, color='red', linestyle='--', 
                                       linewidth=2, label=f'Mean: {mean_val:.2f}')
            axes[row, col_idx].legend()
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'marks_distribution.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Marks distribution saved: {save_path}")
        plt.close()
        
    def generate_correlation_heatmap(self, df, save_path=None):
        """
        Generate correlation heatmap for all numerical features
        """
        # Select only numerical columns
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        correlation_matrix = df[numerical_cols].corr()
        
        plt.figure(figsize=(12, 10))
        sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        
        plt.title('Correlation Heatmap - Student Performance Features', 
                 fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'correlation_heatmap.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Correlation heatmap saved: {save_path}")
        plt.close()
        
        return correlation_matrix
    
    def identify_performance_patterns(self, df):
        """
        Identify key performance patterns and statistics
        """
        print("\n" + "="*60)
        print("📊 PERFORMANCE PATTERN ANALYSIS")
        print("="*60)
        
        # Overall statistics
        print("\n📈 Overall Performance Statistics:")
        print(f"   Average Final Grade: {df['final_grade'].mean():.2f}")
        print(f"   Median Final Grade: {df['final_grade'].median():.2f}")
        print(f"   Std Dev: {df['final_grade'].std():.2f}")
        
        # Pass/Fail analysis (assuming 40 is passing grade)
        passing_grade = 40
        pass_rate = (df['final_grade'] >= passing_grade).sum() / len(df) * 100
        print(f"\n   Pass Rate (>= {passing_grade}): {pass_rate:.2f}%")
        
        # Attendance impact
        low_attendance = df[df['attendance_percentage'] < 65]
        high_attendance = df[df['attendance_percentage'] >= 75]
        
        print(f"\n📚 Attendance Impact:")
        print(f"   Students with Low Attendance (<65%): {len(low_attendance)} ({len(low_attendance)/len(df)*100:.1f}%)")
        print(f"   Their Avg Grade: {low_attendance['final_grade'].mean():.2f}")
        print(f"   Students with High Attendance (>=75%): {len(high_attendance)} ({len(high_attendance)/len(df)*100:.1f}%)")
        print(f"   Their Avg Grade: {high_attendance['final_grade'].mean():.2f}")
        
        # Study hours impact
        print(f"\n⏰ Study Hours Analysis:")
        print(f"   Avg Study Hours: {df['study_hours'].mean():.2f} hrs/day")
        print(f"   Correlation with Final Grade: {df['study_hours'].corr(df['final_grade']):.3f}")
        
        # Top performers
        top_10_percent = df.nlargest(int(len(df) * 0.1), 'final_grade')
        print(f"\n🏆 Top 10% Performers Characteristics:")
        print(f"   Avg Attendance: {top_10_percent['attendance_percentage'].mean():.2f}%")
        print(f"   Avg Study Hours: {top_10_percent['study_hours'].mean():.2f} hrs/day")
        print(f"   Avg Internal Marks: {top_10_percent['internal_marks'].mean():.2f}")
        
        # At-risk students
        at_risk = df[df['final_grade'] < 50]
        print(f"\n⚠️ At-Risk Students (<50 grade):")
        print(f"   Count: {len(at_risk)} ({len(at_risk)/len(df)*100:.1f}%)")
        print(f"   Avg Attendance: {at_risk['attendance_percentage'].mean():.2f}%")
        print(f"   Avg Study Hours: {at_risk['study_hours'].mean():.2f} hrs/day")
        
        print("="*60 + "\n")
        
        return {
            'pass_rate': pass_rate,
            'low_attendance_count': len(low_attendance),
            'at_risk_count': len(at_risk)
        }
    
    def perform_complete_eda(self, df):
        """
        Perform complete EDA analysis
        """
        print("\n" + "="*60)
        print("🔍 EXPLORATORY DATA ANALYSIS STARTED")
        print("="*60 + "\n")
        
        # Generate all visualizations
        self.analyze_attendance_vs_performance(df)
        self.visualize_marks_distribution(df)
        correlation_matrix = self.generate_correlation_heatmap(df)
        patterns = self.identify_performance_patterns(df)
        
        print("="*60)
        print("✅ EXPLORATORY DATA ANALYSIS COMPLETED")
        print("="*60 + "\n")
        
        return correlation_matrix, patterns
