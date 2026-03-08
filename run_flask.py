#!/usr/bin/env python3
"""
Simple script to run the Flask soil analysis application
"""
import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    try:
        import flask
        import pdfplumber
        import werkzeug
        print("✅ All required packages are already installed")
    except ImportError as e:
        print(f"Installing missing package: {e.name}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "pdfplumber", "werkzeug"])

def run_flask_app():
    """Run the Flask application"""
    print("🌱 Starting Soil Analysis Flask Application...")
    print("📄 PDF processing with pdfplumber enabled")
    print("📋 Manual assessment forms available") 
    print("🔒 Authentication system active")
    print("\n🚀 Application will be available at: http://localhost:8080")
    print("Demo accounts: farmer@demo.com, admin@demo.com, agency@demo.com, farmer.tamil@demo.com")
    print("Password for all accounts: password123\n")
    
    # Import and run the Flask app
    from soil_analysis_app import app
    app.run(debug=True, host='0.0.0.0', port=8080)

if __name__ == "__main__":
    install_requirements()
    run_flask_app()