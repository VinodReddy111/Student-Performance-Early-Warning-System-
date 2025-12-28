"""
Launcher script for Dash Dashboard
Runs the dashboard from project root and opens browser
"""
import sys
import os
import webbrowser
import time

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run dashboard
if __name__ == "__main__":
    # Open browser after short delay
    def open_browser():
        time.sleep(2)
        webbrowser.open('http://localhost:8050')
    
    import threading
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Import and run dashboard (this will block)
    import dashboard_dash
