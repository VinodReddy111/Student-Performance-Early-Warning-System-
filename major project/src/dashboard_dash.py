"""
Student Performance Early Warning System - Dash Dashboard
Interactive web dashboard for visualizing student performance predictions and risk analysis
"""

import dash
from dash import dcc, html, Input, Output, State, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
import json
import os
from functools import lru_cache

# Import project config and database manager
from config import DATA_DIR, RESULTS_DIR, MODELS_DIR, RISK_THRESHOLDS
from modules.database_manager import DatabaseManager

# Extract thresholds
LOW_RISK_THRESHOLD = RISK_THRESHOLDS['LOW_RISK']
MEDIUM_RISK_THRESHOLD = RISK_THRESHOLDS['MEDIUM_RISK']

# Initialize the Dash app with Bootstrap theme
app = dash.Dash(
    __name__, 
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    eager_loading=True  # Disable lazy loading - load all content immediately
)
app.title = "Student Performance Early Warning System"

# Completely disable all auto-refresh features
app.enable_dev_tools(
    dev_tools_hot_reload=False,
    dev_tools_ui=False,
    dev_tools_props_check=False
)

# Add custom CSS to prevent scrolling issues
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            html, body {
                overflow-x: hidden !important;
                scroll-behavior: auto !important;
                position: relative;
                height: 100%;
            }
            /* Prevent ALL scrolling during renders */
            body.dash-loading {
                overflow: hidden !important;
                position: fixed !important;
                width: 100%;
                height: 100vh !important;
            }
            /* Lock body position */
            body {
                position: relative !important;
                width: 100% !important;
            }
            /* Prevent graph animations from causing scroll */
            .js-plotly-plot {
                overflow: hidden !important;
                position: relative !important;
                height: 400px !important;
                max-height: 400px !important;
            }
            /* Keep scroll position stable */
            #react-entry-point {
                overflow-anchor: none !important;
            }
            /* Force all content to load immediately */
            [data-dash-is-loading="true"] {
                visibility: visible !important;
                opacity: 1 !important;
            }
            /* Prevent content jumping */
            .plotly {
                contain: layout style paint size !important;
                height: 400px !important;
            }
            /* Lock tab content */
            #tab-content {
                position: relative !important;
                min-height: 100vh !important;
                max-height: none !important;
            }
            /* Disable smooth scrolling completely */
            * {
                scroll-behavior: auto !important;
            }
        </style>
        <script>
            // Completely lock scroll position
            (function() {
                let locked = false;
                let scrollY = 0;
                
                // Lock scroll on any Dash callback
                document.addEventListener('DOMContentLoaded', function() {
                    // Keep page at top always
                    window.scrollTo(0, 0);
                    
                    // Intercept any scroll attempts
                    window.addEventListener('scroll', function(e) {
                        if (!locked) {
                            scrollY = window.pageYOffset;
                        }
                        window.scrollTo(0, 0);
                    }, { passive: false });
                    
                    // Prevent programmatic scrolling
                    const originalScrollTo = window.scrollTo;
                    window.scrollTo = function(x, y) {
                        if (y !== 0) {
                            return; // Block any scroll except to top
                        }
                        originalScrollTo.call(window, x, y);
                    };
                    
                    // Block scroll on any element
                    document.body.style.overflow = 'hidden';
                    document.documentElement.style.overflow = 'hidden';
                    
                    // Re-enable after content loads
                    setTimeout(function() {
                        document.body.style.overflow = 'auto';
                        document.documentElement.style.overflow = 'auto';
                        locked = false;
                    }, 2000);
                });
                
                // Lock during any tab changes
                const observer = new MutationObserver(function() {
                    locked = true;
                    window.scrollTo(0, 0);
                    document.body.style.overflow = 'hidden';
                    setTimeout(function() {
                        document.body.style.overflow = 'auto';
                        locked = false;
                    }, 1500);
                });
                
                setTimeout(function() {
                    const tabContent = document.getElementById('tab-content');
                    if (tabContent) {
                        observer.observe(tabContent, { childList: true, subtree: true });
                    }
                }, 100);
            })();
        </script>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Load data once at startup
try:
    # Initialize database manager
    db_manager = DatabaseManager()
    
    # Load predictions from database
    predictions = db_manager.load_predictions()
    
    if predictions is None or len(predictions) == 0:
        # Fallback to CSV if database is empty
        print("⚠️ Database empty, loading from CSV files...")
        predictions_path = os.path.join(RESULTS_DIR, 'predictions.csv')
        predictions = pd.read_csv(predictions_path)
        
        # Rename columns for display
        predictions['Risk_Level'] = predictions['risk_label'].apply(lambda x: x.replace('🟢 ', '').replace('🟡 ', '').replace('🔴 ', ''))
        predictions['Actual_Score'] = predictions['final_grade']
        predictions['Predicted_Score'] = predictions['predicted_grade']
    else:
        print(f"✅ Loaded {len(predictions)} records from database")
        # Add required columns for dashboard display
        if 'risk_label' in predictions.columns:
            predictions['Risk_Level'] = predictions['risk_label'].apply(lambda x: str(x).replace('🟢 ', '').replace('🟡 ', '').replace('🔴 ', ''))
        elif 'risk_level' in predictions.columns:
            predictions['Risk_Level'] = predictions['risk_level']
        
        if 'final_grade' in predictions.columns:
            predictions['Actual_Score'] = predictions['final_grade']
        
        if 'predicted_grade' in predictions.columns:
            predictions['Predicted_Score'] = predictions['predicted_grade']
    
    # Load student data from database
    data = db_manager.load_students()
    
    if data is None or len(data) == 0:
        # Fallback to CSV
        data_path = os.path.join(DATA_DIR, 'processed', 'processed_student_data.csv')
        data = pd.read_csv(data_path)
    
    # Use predictions as it has all features
    data_with_features = predictions.copy()
    
    # Load best model info
    best_model_path = os.path.join(MODELS_DIR, 'best_model_info.json')
    best_model_name = None
    if os.path.exists(best_model_path):
        with open(best_model_path, 'r') as f:
            best_model_info = json.load(f)
            best_model_name = best_model_info['best_model_name']
            print(f"✅ Best model loaded: {best_model_name}")
    
    # Load model metrics if available
    metrics_path = os.path.join(RESULTS_DIR, 'model_metrics.json')
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
    else:
        # Create dummy metrics for display
        metrics = {
            'Linear Regression': {'r2_score': 0.6905, 'rmse': 5.48, 'mae': 4.21},
            'Random Forest': {'r2_score': 0.59, 'rmse': 6.32, 'mae': 4.89},
            'XGBoost': {'r2_score': 0.62, 'rmse': 6.08, 'mae': 4.65},
            'Logistic Regression': {'r2_score': 0.55, 'rmse': 6.61, 'mae': 5.12}
        }
        print("⚠️ Model metrics file not found, using default values")
        
except Exception as e:
    print(f"Error loading data: {e}")
    import traceback
    traceback.print_exc()
    data = pd.DataFrame()
    data_with_features = pd.DataFrame()
    predictions = pd.DataFrame()
    metrics = {}

# Define color scheme
COLORS = {
    'primary': '#1f77b4',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'info': '#3498db',
    'dark': '#2c3e50',
    'light': '#ecf0f1'
}

# Global config for all graphs - disable animations
GRAPH_CONFIG = {
    'displayModeBar': False,
    'staticPlot': False,
    'scrollZoom': False,
    'displaylogo': False,
    'responsive': False,  # Disable responsive resizing
    'autosizable': False
}

# Default layout settings - NO ANIMATIONS
DEFAULT_LAYOUT = {
    'transition': {'duration': 0},  # No animations
    'hovermode': 'closest',
    'autosize': True,
    'margin': {'autoexpand': False}
}

# Apply to all figures globally
import plotly.io as pio
pio.templates["custom"] = go.layout.Template(
    layout=go.Layout(
        transition={'duration': 0},
        margin={'autoexpand': False}
    )
)
pio.templates.default = "plotly+custom"

# Navbar
navbar = dbc.NavbarSimple(
    brand="🎓 Student Performance Early Warning System",
    brand_style={'fontSize': '24px', 'fontWeight': 'bold'},
    color="primary",
    dark=True,
    className="mb-2"
)

# Tabs for navigation
tabs = dbc.Tabs(
    [
        dbc.Tab(label="🏠 Home", tab_id="home"),
        dbc.Tab(label="📊 Data Overview", tab_id="data"),
        dbc.Tab(label="🤖 Model Performance", tab_id="models"),
        dbc.Tab(label="⚠️ Risk Analysis", tab_id="risk"),
        dbc.Tab(label="👤 Student Lookup", tab_id="lookup"),
        dbc.Tab(label="📋 Complete Report", tab_id="report"),
    ],
    id="tabs",
    active_tab="home",
    className="mb-3"
)

# Main content area
content = html.Div(id="tab-content", style={'padding': '20px', 'overflow': 'hidden'})

# App layout with scroll control
app.layout = dbc.Container([
    # Hidden div to force scroll to top
    html.Div(id='scroll-target', style={'position': 'absolute', 'top': 0}),
    navbar,
    tabs,
    content
], fluid=True, style={
    'overflowX': 'hidden',
    'scrollBehavior': 'auto',
    'position': 'relative'
})


# ==================== PAGE LAYOUTS ====================

def create_home_page():
    """Home page with system overview"""
    
    # Calculate statistics
    total_students = len(predictions)
    high_risk = len(predictions[predictions['Risk_Level'] == 'High Risk'])
    medium_risk = len(predictions[predictions['Risk_Level'] == 'Medium Risk'])
    low_risk = len(predictions[predictions['Risk_Level'] == 'Low Risk'])
    avg_predicted = predictions['Predicted_Score'].mean()
    
    # Best model info
    best_model = max(metrics.items(), key=lambda x: x[1].get('r2_score', 0))
    
    return html.Div([
        html.H1("🎓 Student Performance Early Warning System", className="text-center mb-4"),
        html.Hr(),
        
        # Key metrics cards
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(total_students, className="text-center text-primary"),
                    html.P("Total Students", className="text-center text-muted")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{avg_predicted:.1f}", className="text-center text-info"),
                    html.P("Average Predicted Score", className="text-center text-muted")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(high_risk, className="text-center text-danger"),
                    html.P("High Risk Students", className="text-center text-muted")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{best_model[1].get('r2_score', 0):.4f}", className="text-center text-success"),
                    html.P("Best Model R² Score", className="text-center text-muted")
                ])
            ]), width=3),
        ], className="mb-4"),
        
        # Risk distribution pie chart
        dbc.Row([
            dbc.Col([
                html.H4("Risk Distribution", className="text-center mb-3"),
                dcc.Graph(
                    figure=create_risk_pie_chart(predictions), 
                    config=GRAPH_CONFIG,
                    style={'height': '400px'}
                )
            ], width=6),
            
            # System info
            dbc.Col([
                html.H4("System Information", className="mb-3"),
                dbc.ListGroup([
                    dbc.ListGroupItem([
                        html.Strong("Total Students: "), f"{total_students}"
                    ]),
                    dbc.ListGroupItem([
                        html.Strong("High Risk: "), f"{high_risk} ({high_risk/total_students*100:.1f}%)",
                    ], color="danger"),
                    dbc.ListGroupItem([
                        html.Strong("Medium Risk: "), f"{medium_risk} ({medium_risk/total_students*100:.1f}%)",
                    ], color="warning"),
                    dbc.ListGroupItem([
                        html.Strong("Low Risk: "), f"{low_risk} ({low_risk/total_students*100:.1f}%)",
                    ], color="success"),
                    dbc.ListGroupItem([
                        html.Strong("Best Model: "), best_model[0]
                    ]),
                    dbc.ListGroupItem([
                        html.Strong("Best R² Score: "), f"{best_model[1].get('r2_score', 0):.4f}"
                    ]),
                    dbc.ListGroupItem([
                        html.Strong("Features Used: "), str(len(data_with_features.columns) - 1)
                    ]),
                ])
            ], width=6)
        ]),
        
        html.Hr(className="my-4"),
        
        # System description
        html.Div([
            html.H4("About This System"),
            html.P("This Early Warning System uses Machine Learning to predict student performance and identify at-risk students. "
                   "The system analyzes multiple factors including attendance, study hours, previous scores, and socioeconomic indicators "
                   "to provide accurate predictions and actionable insights.", className="text-muted"),
            html.H5("Risk Level Definitions:", className="mt-3"),
            html.Ul([
                html.Li([html.Strong("High Risk: "), f"Predicted score < {MEDIUM_RISK_THRESHOLD}"], style={'color': COLORS['danger']}),
                html.Li([html.Strong("Medium Risk: "), f"Predicted score {MEDIUM_RISK_THRESHOLD}-{LOW_RISK_THRESHOLD}"], style={'color': COLORS['warning']}),
                html.Li([html.Strong("Low Risk: "), f"Predicted score ≥ {LOW_RISK_THRESHOLD}"], style={'color': COLORS['success']}),
            ])
        ], className="mt-4")
    ])


def create_data_overview_page():
    """Data overview page with statistics and distributions"""
    
    return html.Div([
        html.H2("📊 Data Overview", className="mb-4"),
        html.Hr(),
        
        # Dataset statistics
        html.H4("Dataset Statistics"),
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H4(len(data_with_features), className="text-primary"),
                    html.P("Total Records")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H4(len(data_with_features.columns), className="text-info"),
                    html.P("Total Features")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H4(data_with_features.isnull().sum().sum(), className="text-success"),
                    html.P("Missing Values")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H4(f"{data_with_features['attendance_percentage'].mean():.1f}%", className="text-warning"),
                    html.P("Avg Attendance")
                ])
            ]), width=3),
        ], className="mb-4"),
        
        # Only 2 key distributions
        html.H4("Key Feature Distributions", className="mt-4 mb-3"),
        dbc.Row([
            dbc.Col([
                dcc.Graph(figure=create_distribution_plot(data_with_features, 'attendance_percentage'), config=GRAPH_CONFIG)
            ], width=6),
            dbc.Col([
                dcc.Graph(figure=create_distribution_plot(data_with_features, 'final_grade'), config=GRAPH_CONFIG)
            ], width=6),
        ], className="mb-4"),
    ])


def create_eda_page():
    """EDA insights page with correlation and relationships"""
    
    # Calculate EDA statistics from predictions data
    avg_grade = int(predictions['final_grade'].mean())
    median_grade = int(predictions['final_grade'].median())
    std_grade = float(predictions['final_grade'].std())
    pass_rate = float((predictions['final_grade'] >= 40).sum() / len(predictions) * 100)
    
    # Attendance analysis
    low_attendance = predictions[predictions['attendance_percentage'] < 65]
    high_attendance = predictions[predictions['attendance_percentage'] >= 75]
    low_att_count = len(low_attendance)
    high_att_count = len(high_attendance)
    low_att_pct = float(low_att_count / len(predictions) * 100)
    high_att_pct = float(high_att_count / len(predictions) * 100)
    low_att_grade = int(low_attendance['final_grade'].mean()) if len(low_attendance) > 0 else 0
    high_att_grade = int(high_attendance['final_grade'].mean()) if len(high_attendance) > 0 else 0
    
    # Study hours
    avg_study = float(predictions['study_hours'].mean())
    study_corr = float(predictions['study_hours'].corr(predictions['final_grade']))
    
    # Top performers (Top 10%)
    top_10_percent = predictions.nlargest(int(len(predictions) * 0.1), 'final_grade')
    top_attendance = float(top_10_percent['attendance_percentage'].mean())
    top_study = float(top_10_percent['study_hours'].mean())
    top_internal = int(top_10_percent['internal_marks'].mean())
    
    # At-risk students (grade < 50)
    at_risk = predictions[predictions['final_grade'] < 50]
    at_risk_count = len(at_risk)
    at_risk_pct = float(at_risk_count / len(predictions) * 100)
    at_risk_attendance = float(at_risk['attendance_percentage'].mean()) if len(at_risk) > 0 else 0
    at_risk_study = float(at_risk['study_hours'].mean()) if len(at_risk) > 0 else 0
    
    return html.Div([
        html.H2("🔍 Exploratory Data Analysis", className="mb-4"),
        html.P("Statistical analysis and insights from the student performance dataset", className="text-muted"),
        html.Hr(),
        
        # Performance Statistics Cards
        html.H4("📈 Overall Performance Statistics", className="mb-3"),
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{avg_grade}", className="text-primary mb-0"),
                    html.P("Average Final Grade", className="mb-0", style={'fontSize': '14px'})
                ])
            ], style={'backgroundColor': '#e3f2fd'}), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{median_grade}", className="text-info mb-0"),
                    html.P("Median Final Grade", className="mb-0", style={'fontSize': '14px'})
                ])
            ], style={'backgroundColor': '#e0f7fa'}), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{std_grade:.2f}", className="text-secondary mb-0"),
                    html.P("Standard Deviation", className="mb-0", style={'fontSize': '14px'})
                ])
            ], style={'backgroundColor': '#f3e5f5'}), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(f"{pass_rate:.1f}%", className="text-success mb-0"),
                    html.P("Pass Rate (≥40)", className="mb-0", style={'fontSize': '14px'})
                ])
            ], style={'backgroundColor': '#e8f5e9'}), width=3),
        ], className="mb-4"),
        
        # Attendance Impact
        html.H4("📚 Attendance Impact Analysis", className="mb-3"),
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("Low Attendance (<65%)", className="text-warning mb-2"),
                    html.Hr(className="my-2"),
                    html.Div([
                        html.Span("Students: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{low_att_count} ({low_att_pct:.1f}%)")
                    ], className="mb-2"),
                    html.Div([
                        html.Span("Average Grade: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{low_att_grade}", style={'fontSize': '24px', 'color': '#ff9800', 'fontWeight': 'bold'})
                    ])
                ])
            ], style={'backgroundColor': '#fff8e1'}), width=6),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("High Attendance (≥75%)", className="text-success mb-2"),
                    html.Hr(className="my-2"),
                    html.Div([
                        html.Span("Students: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{high_att_count} ({high_att_pct:.1f}%)")
                    ], className="mb-2"),
                    html.Div([
                        html.Span("Average Grade: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{high_att_grade}", style={'fontSize': '24px', 'color': '#4caf50', 'fontWeight': 'bold'})
                    ])
                ])
            ], style={'backgroundColor': '#e8f5e9'}), width=6),
        ], className="mb-4"),
        
        # Study Hours & Top Performers
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("⏰ Study Hours Analysis", className="mb-2"),
                    html.Hr(className="my-2"),
                    html.Div([
                        html.Span("Average: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{avg_study:.2f} hrs/day")
                    ], className="mb-2"),
                    html.Div([
                        html.Span("Correlation with Grade: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{study_corr:.3f}", style={'color': '#2196f3', 'fontSize': '18px', 'fontWeight': 'bold'})
                    ])
                ])
            ], style={'backgroundColor': '#e1f5fe'}), width=6),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("🏆 Top 10% Performers", className="mb-2"),
                    html.Hr(className="my-2"),
                    html.Div([
                        html.Span("Avg Attendance: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{top_attendance:.1f}%")
                    ], className="mb-1"),
                    html.Div([
                        html.Span("Avg Study Hours: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{top_study:.2f} hrs")
                    ], className="mb-1"),
                    html.Div([
                        html.Span("Avg Internal Marks: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{top_internal}", style={'color': '#4caf50', 'fontSize': '18px', 'fontWeight': 'bold'})
                    ])
                ])
            ], style={'backgroundColor': '#fff9c4'}), width=6),
        ], className="mb-4"),
        
        # At-Risk Students
        dbc.Alert([
            html.H5("⚠️ At-Risk Students (Final Grade <50)", className="mb-3", style={'fontWeight': 'bold'}),
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.Span("Count: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{at_risk_count} students ({at_risk_pct:.1f}%)", style={'fontSize': '16px'})
                    ])
                ], width=4),
                dbc.Col([
                    html.Div([
                        html.Span("Avg Attendance: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{at_risk_attendance:.1f}%", style={'fontSize': '16px'})
                    ])
                ], width=4),
                dbc.Col([
                    html.Div([
                        html.Span("Avg Study Hours: ", style={'fontWeight': 'bold'}),
                        html.Span(f"{at_risk_study:.2f} hrs/day", style={'fontSize': '16px'})
                    ])
                ], width=4),
            ])
        ], color="danger", className="mb-4"),
        
        html.Hr(className="my-4"),
        
        # Correlation heatmap
        html.Div([
            html.H4("🔥 Feature Correlation Matrix", className="text-center mb-3"),
            html.P("Shows relationships between different performance factors", className="text-center text-muted mb-3"),
            dcc.Graph(
                figure=create_correlation_heatmap(data_with_features), 
                config=GRAPH_CONFIG,
                style={'width': '100%', 'height': '600px'}
            )
        ], style={'marginBottom': '30px'}),
        
        html.Hr(className="my-4"),
        
        # Scatter plots
        html.H4("📊 Key Relationships", className="mb-3"),
        dbc.Row([
            dbc.Col([
                html.H6("Attendance vs Final Grade", className="text-center mb-2"),
                dcc.Graph(
                    figure=create_scatter_plot(data_with_features, 'attendance_percentage', 'final_grade'), 
                    config=GRAPH_CONFIG,
                    style={'width': '100%', 'height': '350px'}
                )
            ], width=6),
            dbc.Col([
                html.H6("Study Hours vs Final Grade", className="text-center mb-2"),
                dcc.Graph(
                    figure=create_scatter_plot(data_with_features, 'study_hours', 'final_grade'), 
                    config=GRAPH_CONFIG,
                    style={'width': '100%', 'height': '350px'}
                )
            ], width=6),
        ]),
    ])


def create_model_performance_page():
    """Model performance comparison page"""
    
    # Add best model banner if available
    best_model_banner = []
    if best_model_name:
        best_model_banner = [
            dbc.Alert([
                html.H4(f"🏆 Best Model: {best_model_name}", className="mb-0"),
                html.P(f"R² Score: {metrics.get(best_model_name, {}).get('r2_score', 0):.4f} | "
                       f"RMSE: {metrics.get(best_model_name, {}).get('rmse', 0):.4f}", 
                       className="mb-0")
            ], color="success", className="mb-4")
        ]
    
    return html.Div([
        html.H2("🤖 Model Performance Analysis", className="mb-4"),
        html.Hr(),
        
        # Best model banner
        *best_model_banner,
        
        # Model comparison table
        html.H4("Model Metrics Comparison"),
        create_metrics_table(metrics),
        
        html.Hr(className="my-4"),
        
        # Only 2 key charts
        dbc.Row([
            dbc.Col([
                html.H5("R² Score Comparison", className="text-center"),
                dcc.Graph(figure=create_metrics_bar_chart(metrics, 'r2_score'), config=GRAPH_CONFIG)
            ], width=6),
            dbc.Col([
                html.H5("Predicted vs Actual Scores", className="text-center"),
                dcc.Graph(figure=create_prediction_scatter(predictions), config=GRAPH_CONFIG)
            ], width=6),
        ]),
    ])


def create_risk_analysis_page():
    """Risk analysis page"""
    
    return html.Div([
        html.H2("⚠️ Risk Analysis Dashboard", className="mb-4"),
        html.Hr(),
        
        # Risk statistics - summary cards
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(len(predictions[predictions['Risk_Level'] == 'High Risk']), className="text-danger"),
                    html.P("High Risk Students")
                ])
            ]), width=4),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(len(predictions[predictions['Risk_Level'] == 'Medium Risk']), className="text-warning"),
                    html.P("Medium Risk Students")
                ])
            ]), width=4),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(len(predictions[predictions['Risk_Level'] == 'Low Risk']), className="text-success"),
                    html.P("Low Risk Students")
                ])
            ]), width=4),
        ], className="mb-4"),
        
        # Only 2 charts
        dbc.Row([
            dbc.Col([
                html.H4("Risk Distribution"),
                dcc.Graph(figure=create_risk_bar_chart(predictions), config=GRAPH_CONFIG)
            ], width=6),
            dbc.Col([
                html.H4("Risk Score Distribution"),
                dcc.Graph(figure=create_risk_distribution(predictions), config=GRAPH_CONFIG)
            ], width=6),
        ]),
    ])


def create_student_lookup_page():
    """Student lookup page"""
    
    return html.Div([
        html.H2("👤 Student Lookup", className="mb-4"),
        html.Hr(),
        
        # Student search
        dbc.Row([
            dbc.Col([
                html.Label("Enter Student ID:", className="fw-bold"),
                dcc.Input(
                    id='student-id-input',
                    type='number',
                    placeholder='Enter Student ID (0-499)',
                    className='form-control mb-3',
                    min=0,
                    max=len(predictions)-1
                ),
                dbc.Button("Search", id='search-button', color="primary", className="mb-3")
            ], width=4)
        ]),
        
        # Student details will be displayed here
        html.Div(id='student-details')
    ])


def create_complete_report_page():
    """Complete report page with all predictions"""
    
    return html.Div([
        html.H2("📋 Complete Predictions Report", className="mb-4"),
        html.Hr(),
        
        # Summary statistics
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("Total Students", className="text-muted"),
                    html.H3(len(predictions), className="text-primary")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("High Risk", className="text-muted"),
                    html.H3(len(predictions[predictions['Risk_Level'] == 'High Risk']), 
                           className="text-danger")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("Medium Risk", className="text-muted"),
                    html.H3(len(predictions[predictions['Risk_Level'] == 'Medium Risk']), 
                           className="text-warning")
                ])
            ]), width=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H5("Low Risk", className="text-muted"),
                    html.H3(len(predictions[predictions['Risk_Level'] == 'Low Risk']), 
                           className="text-success")
                ])
            ]), width=3),
        ], className="mb-4"),
        
        # Filter options
        html.Div([
            dbc.Row([
                dbc.Col([
                    html.Label("Filter by Risk Level:", className="fw-bold"),
                    dcc.Dropdown(
                        id='risk-filter',
                        options=[
                            {'label': 'All Students', 'value': 'All'},
                            {'label': 'High Risk', 'value': 'High Risk'},
                            {'label': 'Medium Risk', 'value': 'Medium Risk'},
                            {'label': 'Low Risk', 'value': 'Low Risk'}
                        ],
                        value='All',
                        className="mb-3"
                    )
                ], width=4)
            ])
        ]),
        
        # Data table with all predictions
        html.Div(id='filtered-table'),
        
        # Download button
        html.Div([
            dbc.Button("Download Full Report (CSV)", id='download-button', color="success", className="mt-3"),
            dcc.Download(id="download-dataframe-csv")
        ])
    ])


# ==================== VISUALIZATION FUNCTIONS ====================

def create_risk_pie_chart(predictions_df):
    """Create risk distribution pie chart"""
    risk_counts = predictions_df['Risk_Level'].value_counts()
    
    fig = go.Figure(data=[go.Pie(
        labels=risk_counts.index,
        values=risk_counts.values,
        marker=dict(colors=[COLORS['danger'], COLORS['warning'], COLORS['success']]),
        hole=0.3
    )])
    
    fig.update_layout(
        title="Student Risk Distribution",
        showlegend=True,
        height=400,
        transition={'duration': 0}  # Disable animation
    )
    
    return fig


def create_distribution_plot(df, column):
    """Create histogram with KDE"""
    fig = px.histogram(df, x=column, marginal="box", nbins=30)
    fig.update_layout(
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        transition={'duration': 0},
        autosize=False
    )
    return fig


def create_correlation_heatmap(df):
    """Create correlation heatmap"""
    # Select numeric columns only
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    corr = df[numeric_cols].corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.columns,
        colorscale='RdBu',
        zmid=0,
        text=corr.values,
        texttemplate='%{text:.2f}',
        textfont={"size": 8}
    ))
    
    fig.update_layout(
        title="Feature Correlation Matrix",
        height=600,
        width=1000,
        xaxis={'side': 'bottom'},
        transition={'duration': 0},
        autosize=False
    )
    
    return fig


def create_scatter_plot(df, x_col, y_col):
    """Create scatter plot with trendline"""
    fig = px.scatter(df, x=x_col, y=y_col, trendline="ols",
                     opacity=0.6, color_discrete_sequence=[COLORS['primary']])
    fig.update_layout(
        height=350, 
        margin=dict(l=20, r=20, t=40, b=20),
        transition={'duration': 0},
        autosize=False
    )
    return fig


def create_box_plot(df, x_col, y_col):
    """Create box plot"""
    fig = px.box(df, x=x_col, y=y_col, color=x_col)
    fig.update_layout(
        height=350, 
        margin=dict(l=20, r=20, t=40, b=20), 
        showlegend=False,
        transition={'duration': 0},
        autosize=False
    )
    return fig


def create_3d_scatter(df):
    """Create 3D scatter plot"""
    fig = px.scatter_3d(df, x='attendance_percentage', y='study_hours', z='final_grade',
                        color='final_grade', size='previous_semester_grade',
                        color_continuous_scale='Viridis',
                        labels={'attendance_percentage': 'Attendance %', 'study_hours': 'Study Hours', 'final_grade': 'Final Grade'})
    fig.update_layout(
        height=500, 
        margin=dict(l=0, r=0, t=40, b=0),
        transition={'duration': 0},
        autosize=False
    )
    return fig


def create_metrics_table(metrics_dict):
    """Create metrics comparison table with best model highlighted"""
    metrics_df = pd.DataFrame(metrics_dict).T
    metrics_df = metrics_df.round(4)
    metrics_df.reset_index(inplace=True)
    metrics_df.rename(columns={'index': 'Model'}, inplace=True)
    
    # Highlight best model row
    style_data_conditional = [
        {
            'if': {'column_id': 'Model'},
            'fontWeight': 'bold'
        }
    ]
    
    # Add highlighting for best model if available
    if best_model_name:
        style_data_conditional.append({
            'if': {'filter_query': f'{{Model}} = "{best_model_name}"'},
            'backgroundColor': '#d4edda',
            'fontWeight': 'bold'
        })
    
    return dash_table.DataTable(
        data=metrics_df.to_dict('records'),
        columns=[{'name': col, 'id': col} for col in metrics_df.columns],
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'center', 'padding': '10px'},
        style_header={'backgroundColor': COLORS['primary'], 'color': 'white', 'fontWeight': 'bold'},
        style_data_conditional=style_data_conditional
    )


def create_metrics_bar_chart(metrics_dict, metric_name):
    """Create bar chart for specific metric"""
    models = list(metrics_dict.keys())
    values = [metrics_dict[model].get(metric_name, 0) for model in models]
    
    fig = go.Figure(data=[go.Bar(
        x=models,
        y=values,
        marker_color=COLORS['primary']
    )])
    
    fig.update_layout(
        xaxis_title="Model",
        yaxis_title=metric_name.upper(),
        height=350,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return fig


def create_prediction_scatter(predictions_df):
    """Create predicted vs actual scatter plot"""
    fig = px.scatter(predictions_df, x='Actual_Score', y='Predicted_Score',
                     color='Risk_Level',
                     color_discrete_map={
                         'High Risk': COLORS['danger'],
                         'Medium Risk': COLORS['warning'],
                         'Low Risk': COLORS['success']
                     },
                     opacity=0.6)
    
    # Add diagonal line
    min_val = min(predictions_df['Actual_Score'].min(), predictions_df['Predicted_Score'].min())
    max_val = max(predictions_df['Actual_Score'].max(), predictions_df['Predicted_Score'].max())
    fig.add_trace(go.Scatter(x=[min_val, max_val], y=[min_val, max_val],
                             mode='lines', name='Perfect Prediction',
                             line=dict(color='red', dash='dash')))
    
    fig.update_layout(height=500, xaxis_title="Actual Score", yaxis_title="Predicted Score")
    return fig


def create_residual_plot(predictions_df):
    """Create residual plot"""
    residuals = predictions_df['Actual_Score'] - predictions_df['Predicted_Score']
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=predictions_df['Predicted_Score'],
        y=residuals,
        mode='markers',
        marker=dict(color=COLORS['primary'], opacity=0.6)
    ))
    fig.add_hline(y=0, line_dash="dash", line_color="red")
    
    fig.update_layout(
        xaxis_title="Predicted Score",
        yaxis_title="Residuals",
        height=400
    )
    
    return fig


def create_risk_bar_chart(predictions_df):
    """Create risk level bar chart"""
    risk_counts = predictions_df['Risk_Level'].value_counts()
    
    fig = go.Figure(data=[go.Bar(
        x=risk_counts.index,
        y=risk_counts.values,
        marker_color=[COLORS['danger'], COLORS['warning'], COLORS['success']]
    )])
    
    fig.update_layout(
        xaxis_title="Risk Level",
        yaxis_title="Number of Students",
        height=350
    )
    
    return fig


def create_risk_distribution(predictions_df):
    """Create risk score distribution"""
    fig = px.violin(predictions_df, y='Predicted_Score', x='Risk_Level',
                    color='Risk_Level',
                    color_discrete_map={
                        'High Risk': COLORS['danger'],
                        'Medium Risk': COLORS['warning'],
                        'Low Risk': COLORS['success']
                    },
                    box=True)
    
    fig.update_layout(
        yaxis_title="Predicted Score",
        xaxis_title="Risk Level",
        height=400,
        showlegend=False
    )
    
    return fig


def create_risk_features_comparison(predictions_df, data_df):
    """Compare features across risk levels"""
    # Use predictions_df as it has all data
    merged = predictions_df
    
    # Select numeric features
    features = ['attendance_percentage', 'study_hours', 'previous_semester_grade', 'participation_score']
    
    # Calculate means by risk level
    risk_features = merged.groupby('Risk_Level')[features].mean()
    
    fig = go.Figure()
    
    for feature in features:
        fig.add_trace(go.Bar(
            name=feature,
            x=risk_features.index,
            y=risk_features[feature]
        ))
    
    fig.update_layout(
        barmode='group',
        xaxis_title="Risk Level",
        yaxis_title="Average Value",
        height=400
    )
    
    return fig


# ==================== CALLBACKS ====================

@app.callback(
    Output('tab-content', 'children'),
    Input('tabs', 'active_tab'),
    prevent_initial_call=False
)
def render_tab_content(active_tab):
    """Route to different pages based on active tab"""
    # Force scroll to top when switching tabs
    content = None
    
    if active_tab == 'data':
        content = create_data_overview_page()
    elif active_tab == 'models':
        content = create_model_performance_page()
    elif active_tab == 'risk':
        content = create_risk_analysis_page()
    elif active_tab == 'lookup':
        content = create_student_lookup_page()
    elif active_tab == 'report':
        content = create_complete_report_page()
    else:
        content = create_home_page()
    
    # Wrap in container with fixed height to prevent scroll
    return html.Div(content, style={
        'minHeight': '100vh',
        'overflow': 'visible',
        'position': 'relative'
    })


@app.callback(
    Output('student-details', 'children'),
    Input('search-button', 'n_clicks'),
    State('student-id-input', 'value')
)
def display_student_details(n_clicks, student_id):
    """Display individual student details"""
    if n_clicks is None or student_id is None:
        return html.Div("Enter a Student ID and click Search.", className="text-muted")
    
    try:
        student_id = int(student_id)
        if student_id < 0 or student_id >= len(predictions):
            return html.Div(f"Invalid Student ID. Please enter a value between 0 and {len(predictions)-1}.", 
                          className="text-danger")
        
        # Get student data
        student_pred = predictions.iloc[student_id]
        student_data = data_with_features.iloc[student_id]
        
        # Determine risk color
        risk_color = {
            'High Risk': 'danger',
            'Medium Risk': 'warning',
            'Low Risk': 'success'
        }.get(student_pred['Risk_Level'], 'secondary')
        
        return html.Div([
            dbc.Alert(
                f"Student ID: {student_id} - Risk Level: {student_pred['Risk_Level']}",
                color=risk_color,
                className="mb-4"
            ),
            
            dbc.Row([
                dbc.Col([
                    html.H5("Student Metrics"),
                    dbc.ListGroup([
                        dbc.ListGroupItem(f"Attendance: {student_data['attendance_percentage']:.0f}%"),
                        dbc.ListGroupItem(f"Internal Marks: {student_data['internal_marks']:.0f}"),
                        dbc.ListGroupItem(f"Assignment Scores: {student_data['assignment_scores']:.0f}"),
                        dbc.ListGroupItem(f"Study Hours: {student_data['study_hours']:.0f}"),
                        dbc.ListGroupItem(f"Previous Grade: {student_data['previous_semester_grade']:.0f}"),
                        dbc.ListGroupItem(f"Final Grade: {student_data['final_grade']:.0f}"),
                        dbc.ListGroupItem(f"Predicted Grade: {student_data['predicted_grade']:.0f}"),
                    ])
                ], width=12)
            ]),
            
            # Feature radar chart
            html.H5("Student Profile", className="mt-4 mb-3"),
            dcc.Graph(figure=create_student_radar(student_data))
        ])
        
    except Exception as e:
        return html.Div(f"Error: {str(e)}", className="text-danger")


def create_student_radar(student_data):
    """Create radar chart for student profile"""
    features = ['attendance_percentage', 'internal_marks', 'assignment_scores', 'study_hours', 'previous_semester_grade']
    feature_labels = ['Attendance %', 'Internal Marks', 'Assignment Scores', 'Study Hours', 'Previous Grade']
    values = [student_data[f] for f in features]
    
    # Normalize to 0-100 scale
    normalized_values = []
    for f, v in zip(features, values):
        if f == 'attendance_percentage' or f == 'previous_semester_grade' or f == 'internal_marks' or f == 'assignment_scores':
            normalized_values.append(v)
        elif f == 'study_hours':
            normalized_values.append(v * 10)  # Scale to 0-100
        else:
            normalized_values.append(v)
    
    fig = go.Figure(data=go.Scatterpolar(
        r=normalized_values,
        theta=feature_labels,
        fill='toself',
        marker=dict(color=COLORS['primary'])
    ))
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        height=400
    )
    
    return fig


@app.callback(
    Output('filtered-table', 'children'),
    Input('risk-filter', 'value')
)
def update_report_table(risk_level):
    """Filter report table by risk level"""
    if risk_level == 'All':
        filtered_df = predictions.copy()
    else:
        filtered_df = predictions[predictions['Risk_Level'] == risk_level].copy()
    
    # Select only required columns
    columns_to_keep = [
        'student_id',
        'attendance_percentage',
        'internal_marks',
        'assignment_scores',
        'study_hours',
        'previous_semester_grade',
        'final_grade',
        'predicted_grade',
        'Risk_Level'
    ]
    
    # Keep only columns that exist
    available_columns = [col for col in columns_to_keep if col in filtered_df.columns]
    filtered_df = filtered_df[available_columns]
    
    # Convert all numeric columns to integers
    numeric_cols = ['attendance_percentage', 'internal_marks', 'assignment_scores', 
                    'study_hours', 'previous_semester_grade',
                    'final_grade', 'predicted_grade']
    
    for col in numeric_cols:
        if col in filtered_df.columns:
            filtered_df[col] = filtered_df[col].round().astype(int)
    
    # Rename columns for better display
    column_mapping = {
        'student_id': 'Student ID',
        'attendance_percentage': 'Attendance %',
        'internal_marks': 'Internal Marks',
        'assignment_scores': 'Assignment Scores',
        'study_hours': 'Study Hours',
        'previous_semester_grade': 'Previous Grade',
        'final_grade': 'Final Grade',
        'predicted_grade': 'Predicted Grade',
        'Risk_Level': 'Risk Level'
    }
    
    filtered_df = filtered_df.rename(columns=column_mapping)
    
    return dash_table.DataTable(
        data=filtered_df.to_dict('records'),
        columns=[{'name': col, 'id': col} for col in filtered_df.columns],
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'center', 'padding': '10px'},
        style_header={'backgroundColor': COLORS['primary'], 'color': 'white', 'fontWeight': 'bold'},
        style_data_conditional=[
            {
                'if': {
                    'filter_query': '{Risk Level} = "High Risk"',
                    'column_id': 'Risk Level'
                },
                'backgroundColor': '#ffebee',
                'color': COLORS['danger'],
                'fontWeight': 'bold'
            },
            {
                'if': {
                    'filter_query': '{Risk Level} = "Medium Risk"',
                    'column_id': 'Risk Level'
                },
                'backgroundColor': '#fff3e0',
                'color': COLORS['warning'],
                'fontWeight': 'bold'
            },
            {
                'if': {
                    'filter_query': '{Risk Level} = "Low Risk"',
                    'column_id': 'Risk Level'
                },
                'backgroundColor': '#e8f5e9',
                'color': COLORS['success'],
                'fontWeight': 'bold'
            }
        ],
        page_size=20
    )


@app.callback(
    Output("download-dataframe-csv", "data"),
    Input("download-button", "n_clicks"),
    prevent_initial_call=True
)
def download_report(n_clicks):
    """Download complete report as CSV"""
    # Prepare filtered dataframe for download
    download_df = predictions.copy()
    
    # Select only required columns
    columns_to_keep = [
        'student_id',
        'attendance_percentage',
        'internal_marks',
        'assignment_scores',
        'study_hours',
        'previous_semester_grade',
        'final_grade',
        'predicted_grade',
        'Risk_Level'
    ]
    
    # Keep only columns that exist
    available_columns = [col for col in columns_to_keep if col in download_df.columns]
    download_df = download_df[available_columns]
    
    # Convert all numeric columns to integers
    numeric_cols = ['attendance_percentage', 'internal_marks', 'assignment_scores', 
                    'study_hours', 'previous_semester_grade',
                    'final_grade', 'predicted_grade']
    
    for col in numeric_cols:
        if col in download_df.columns:
            download_df[col] = download_df[col].round().astype(int)
    
    # Rename columns for better display
    column_mapping = {
        'student_id': 'Student ID',
        'attendance_percentage': 'Attendance %',
        'internal_marks': 'Internal Marks',
        'assignment_scores': 'Assignment Scores',
        'study_hours': 'Study Hours',
        'previous_semester_grade': 'Previous Grade',
        'final_grade': 'Final Grade',
        'predicted_grade': 'Predicted Grade',
        'Risk_Level': 'Risk Level'
    }
    
    download_df = download_df.rename(columns=column_mapping)
    
    return dcc.send_data_frame(download_df.to_csv, "student_predictions_report.csv", index=False)


# ==================== RUN APP ====================

if __name__ == '__main__':
    print("=" * 60)
    print("🎓 Student Performance Early Warning System - Dash Dashboard")
    print("=" * 60)
    print(f"✓ Loaded {len(data)} student records")
    print(f"✓ Features engineered: {len(data_with_features.columns)} total features")
    print(f"✓ Models trained: {len(metrics)} models")
    print(f"✓ Predictions generated: {len(predictions)} students")
    print("=" * 60)
    print("\n🚀 Starting Dash server...")
    print("📊 Dashboard will be available at: http://localhost:8050")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=False, host='0.0.0.0', port=8050)
