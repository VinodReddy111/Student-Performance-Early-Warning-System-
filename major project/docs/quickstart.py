"""
Quick Start Guide for Student Performance Early Warning System
"""

print("""
╔═══════════════════════════════════════════════════════════════════════╗
║     STUDENT PERFORMANCE EARLY WARNING SYSTEM - QUICK START            ║
║                    Final Year Major Project                           ║
╚═══════════════════════════════════════════════════════════════════════╝

📋 SETUP INSTRUCTIONS:

1️⃣ Install Dependencies:
   Run in terminal:
   pip install -r requirements.txt

2️⃣ Run Main Application:
   python run_main.py
   
   This will:
   ✅ Generate/load student data
   ✅ Perform EDA
   ✅ Train ML models
   ✅ Generate predictions
   ✅ Create visualizations

3️⃣ Launch Interactive Dashboard:
   python run_dashboard.py
   
   Opens web browser at http://localhost:8050
   with interactive Dash dashboard

📂 OUTPUT LOCATIONS:

   📁 data/raw/              - Original dataset
   📁 data/processed/        - Cleaned data
   📁 models/                - Trained ML models
   📁 results/               - Predictions & alerts
   📁 results/visualizations/- All charts & graphs

🎯 KEY FILES:

   📄 run_main.py            - Execute main pipeline
   📄 run_dashboard.py       - Launch web dashboard
   📄 src/main.py            - Main execution script
   📄 src/dashboard_dash.py  - Dash web application
   📄 src/config.py          - Configuration settings
   📄 src/modules/           - 7 core modules
   📄 README.md              - Complete documentation

🎓 FOR VIVA/PRESENTATION:

   - Show architecture diagram
   - Demo the dashboard
   - Explain model selection (Best model auto-selected by R² score)
   - Discuss real-world applications

💡 TROUBLESHOOTING:

   If you get import errors:
   python -m pip install --upgrade -r requirements.txt
   
   If models don't train:
   Check that data/raw/student_data.csv exists
   The system will auto-generate sample data if missing

📞 NEED HELP?
   
   Check README.md for detailed documentation
   All modules are well-commented for easy understanding

═══════════════════════════════════════════════════════════════════════

Ready to start? Run: python run_main.py
Launch dashboard: python run_dashboard.py

═══════════════════════════════════════════════════════════════════════
""")
