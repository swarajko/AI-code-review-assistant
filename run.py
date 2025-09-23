#!/usr/bin/env python3
"""
AI Code Review Assistant - Main Runner
This script provides easy commands to run different components of the application.
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path

def run_streamlit():
    """Run the Streamlit web interface"""
    print("🚀 Starting AI Code Review Assistant Web Interface...")
    print("📱 Open your browser and navigate to: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--server.headless=true"
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down web interface...")

def run_api():
    """Run the FastAPI server"""
    print("🔧 Starting AI Code Review API Server...")
    print("📡 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn", "api:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down API server...")

def run_both():
    """Run both web interface and API server"""
    print("🚀 Starting both Web Interface and API Server...")
    print("📱 Web Interface: http://localhost:8501")
    print("📡 API Server: http://localhost:8000")
    print("⏹️  Press Ctrl+C to stop both servers")
    print("-" * 50)
    
    import threading
    import time
    
    def run_streamlit_thread():
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--server.headless=true"
        ])
    
    def run_api_thread():
        subprocess.run([
            sys.executable, "-m", "uvicorn", "api:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    
    # Start both servers in separate threads
    streamlit_thread = threading.Thread(target=run_streamlit_thread)
    api_thread = threading.Thread(target=run_api_thread)
    
    streamlit_thread.daemon = True
    api_thread.daemon = True
    
    streamlit_thread.start()
    time.sleep(2)  # Give Streamlit time to start
    api_thread.start()
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down both servers...")

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'streamlit', 'transformers', 'torch', 'fastapi', 'uvicorn',
        'numpy', 'pandas', 'plotly', 'scikit-learn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("📦 Install them with: pip install -r requirements.txt")
        return False
    else:
        print("\n🎉 All dependencies are installed!")
        return True

def setup_environment():
    """Set up the environment and create necessary directories"""
    print("🔧 Setting up environment...")
    
    # Create necessary directories
    directories = ['models', 'logs', 'temp', 'uploads']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"📁 Created directory: {directory}")
    
    # Create .env file if it doesn't exist
    env_file = Path('.env')
    if not env_file.exists():
        env_content = """# AI Code Review Assistant Configuration
MODEL_CACHE_DIR=./models
USE_GPU=false
API_HOST=0.0.0.0
API_PORT=8000
STREAMLIT_PORT=8501
STREAMLIT_HOST=localhost
"""
        env_file.write_text(env_content)
        print("📄 Created .env file")
    
    print("✅ Environment setup complete!")

def main():
    parser = argparse.ArgumentParser(
        description="AI Code Review Assistant - Intelligent Code Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py web          # Run web interface only
  python run.py api          # Run API server only
  python run.py both         # Run both web and API
  python run.py check        # Check dependencies
  python run.py setup        # Setup environment
        """
    )
    
    parser.add_argument(
        'command',
        choices=['web', 'api', 'both', 'check', 'setup'],
        help='Command to run'
    )
    
    args = parser.parse_args()
    
    print("🔍 AI Code Review Assistant")
    print("=" * 50)
    
    if args.command == 'web':
        if check_dependencies():
            run_streamlit()
    
    elif args.command == 'api':
        if check_dependencies():
            run_api()
    
    elif args.command == 'both':
        if check_dependencies():
            run_both()
    
    elif args.command == 'check':
        check_dependencies()
    
    elif args.command == 'setup':
        setup_environment()

if __name__ == "__main__":
    main()
