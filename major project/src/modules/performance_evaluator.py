"""
Module 6: Performance Evaluation
Evaluates model performance with comprehensive metrics
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report,
    mean_squared_error, mean_absolute_error, r2_score
)
import os
import config

class PerformanceEvaluator:
    """
    Evaluates and visualizes model performance
    """
    
    def __init__(self):
        pass
    
    def evaluate_regression_model(self, y_true, y_pred, model_name='Model'):
        """
        Evaluate regression model performance
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Name of the model
            
        Returns:
            Dictionary with metrics
        """
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_true, y_pred)
        r2 = r2_score(y_true, y_pred)
        
        # Calculate MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        print(f"\n📊 {model_name} - Regression Metrics:")
        print(f"   R² Score: {r2:.4f}")
        print(f"   RMSE: {rmse:.4f}")
        print(f"   MAE: {mae:.4f}")
        print(f"   MAPE: {mape:.2f}%")
        
        return {
            'r2_score': r2,
            'rmse': rmse,
            'mae': mae,
            'mape': mape,
            'mse': mse
        }
    
    def evaluate_classification_model(self, y_true, y_pred, model_name='Model'):
        """
        Evaluate classification model performance
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            model_name: Name of the model
            
        Returns:
            Dictionary with metrics
        """
        # Convert to binary (Pass/Fail) if continuous
        if not np.array_equal(y_true, y_true.astype(bool)):
            y_true_binary = (y_true >= 40).astype(int)
            y_pred_binary = (y_pred >= 40).astype(int)
        else:
            y_true_binary = y_true
            y_pred_binary = y_pred
        
        accuracy = accuracy_score(y_true_binary, y_pred_binary)
        precision = precision_score(y_true_binary, y_pred_binary, average='binary', zero_division=0)
        recall = recall_score(y_true_binary, y_pred_binary, average='binary', zero_division=0)
        f1 = f1_score(y_true_binary, y_pred_binary, average='binary', zero_division=0)
        
        print(f"\n📊 {model_name} - Classification Metrics:")
        print(f"   Accuracy: {accuracy:.4f}")
        print(f"   Precision: {precision:.4f}")
        print(f"   Recall: {recall:.4f}")
        print(f"   F1-Score: {f1:.4f}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1
        }
    
    def plot_confusion_matrix(self, y_true, y_pred, model_name='Model', save_path=None):
        """
        Plot confusion matrix for classification
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            model_name: Model name for title
            save_path: Path to save plot
        """
        # Convert to binary classification
        y_true_binary = (y_true >= 40).astype(int)
        y_pred_binary = (y_pred >= 40).astype(int)
        
        cm = confusion_matrix(y_true_binary, y_pred_binary)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Fail', 'Pass'],
                   yticklabels=['Fail', 'Pass'],
                   cbar_kws={'label': 'Count'})
        
        plt.title(f'Confusion Matrix - {model_name}', fontsize=14, fontweight='bold', pad=20)
        plt.ylabel('Actual', fontsize=12)
        plt.xlabel('Predicted', fontsize=12)
        
        # Add statistics
        total = np.sum(cm)
        accuracy = np.trace(cm) / total
        plt.text(1, -0.3, f'Accuracy: {accuracy:.2%}', 
                ha='center', fontsize=11, transform=plt.gca().transAxes)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 
                                    f'confusion_matrix_{model_name.lower().replace(" ", "_")}.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Confusion matrix saved: {save_path}")
        plt.close()
    
    def plot_prediction_vs_actual(self, y_true, y_pred, model_name='Model', save_path=None):
        """
        Plot predicted vs actual values
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Model name for title
            save_path: Path to save plot
        """
        plt.figure(figsize=(10, 6))
        
        # Scatter plot
        plt.scatter(y_true, y_pred, alpha=0.6, color='steelblue', edgecolors='black', linewidth=0.5)
        
        # Perfect prediction line
        min_val = min(y_true.min(), y_pred.min())
        max_val = max(y_true.max(), y_pred.max())
        plt.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='Perfect Prediction')
        
        plt.xlabel('Actual Grade', fontsize=12)
        plt.ylabel('Predicted Grade', fontsize=12)
        plt.title(f'Predicted vs Actual Grades - {model_name}', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Add R² score
        r2 = r2_score(y_true, y_pred)
        plt.text(0.05, 0.95, f'R² = {r2:.4f}', 
                transform=plt.gca().transAxes,
                fontsize=12, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 
                                    f'prediction_vs_actual_{model_name.lower().replace(" ", "_")}.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Prediction plot saved: {save_path}")
        plt.close()
    
    def plot_residuals(self, y_true, y_pred, model_name='Model', save_path=None):
        """
        Plot residuals (prediction errors)
        
        Args:
            y_true: True values
            y_pred: Predicted values
            model_name: Model name
            save_path: Path to save plot
        """
        residuals = y_true - y_pred
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Residual plot
        axes[0].scatter(y_pred, residuals, alpha=0.6, color='purple', edgecolors='black', linewidth=0.5)
        axes[0].axhline(y=0, color='r', linestyle='--', linewidth=2)
        axes[0].set_xlabel('Predicted Values', fontsize=12)
        axes[0].set_ylabel('Residuals', fontsize=12)
        axes[0].set_title('Residual Plot', fontsize=12, fontweight='bold')
        axes[0].grid(True, alpha=0.3)
        
        # Residual distribution
        axes[1].hist(residuals, bins=30, color='skyblue', edgecolor='black', alpha=0.7)
        axes[1].set_xlabel('Residuals', fontsize=12)
        axes[1].set_ylabel('Frequency', fontsize=12)
        axes[1].set_title('Residual Distribution', fontsize=12, fontweight='bold')
        axes[1].axvline(x=0, color='r', linestyle='--', linewidth=2)
        axes[1].grid(True, alpha=0.3)
        
        plt.suptitle(f'Residual Analysis - {model_name}', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 
                                    f'residuals_{model_name.lower().replace(" ", "_")}.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Residual plot saved: {save_path}")
        plt.close()
    
    def compare_models(self, model_scores, save_path=None):
        """
        Compare performance of multiple models
        
        Args:
            model_scores: Dictionary of model scores
            save_path: Path to save comparison plot
        """
        # Filter regression models only
        regression_models = {k: v for k, v in model_scores.items() 
                           if 'test_r2' in v}
        
        if not regression_models:
            print("⚠️ No regression models to compare")
            return
        
        models = list(regression_models.keys())
        r2_scores = [regression_models[m]['test_r2'] for m in models]
        rmse_scores = [regression_models[m]['test_rmse'] for m in models]
        
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # R² Score comparison
        bars1 = axes[0].bar(models, r2_scores, color=['steelblue', 'orange', 'green'])
        axes[0].set_ylabel('R² Score', fontsize=12)
        axes[0].set_title('Model Comparison - R² Score', fontsize=14, fontweight='bold')
        axes[0].set_ylim([0, 1])
        axes[0].grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            axes[0].text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.4f}',
                        ha='center', va='bottom', fontsize=10)
        
        # RMSE comparison
        bars2 = axes[1].bar(models, rmse_scores, color=['steelblue', 'orange', 'green'])
        axes[1].set_ylabel('RMSE', fontsize=12)
        axes[1].set_title('Model Comparison - RMSE', fontsize=14, fontweight='bold')
        axes[1].grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars2:
            height = bar.get_height()
            axes[1].text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.4f}',
                        ha='center', va='bottom', fontsize=10)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(config.VISUALIZATIONS_DIR, 'model_comparison.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Model comparison saved: {save_path}")
        plt.close()
    
    def generate_evaluation_report(self, model_name, y_true, y_pred):
        """
        Generate complete evaluation report with all visualizations
        
        Args:
            model_name: Name of the model
            y_true: True values
            y_pred: Predicted values
        """
        print("\n" + "="*60)
        print(f"📈 EVALUATION REPORT: {model_name}")
        print("="*60)
        
        # Regression metrics
        reg_metrics = self.evaluate_regression_model(y_true, y_pred, model_name)
        
        # Classification metrics
        class_metrics = self.evaluate_classification_model(y_true, y_pred, model_name)
        
        # Generate plots
        self.plot_confusion_matrix(y_true, y_pred, model_name)
        self.plot_prediction_vs_actual(y_true, y_pred, model_name)
        self.plot_residuals(y_true, y_pred, model_name)
        
        print("\n" + "="*60 + "\n")
        
        return {**reg_metrics, **class_metrics}
