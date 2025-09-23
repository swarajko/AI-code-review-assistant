#!/usr/bin/env python3
"""
Deployment script for AI Code Review Assistant
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_requirements():
    """Check if all requirements are met for deployment"""
    print("🔍 Checking deployment requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check if requirements.txt exists
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found")
        return False
    
    print("✅ requirements.txt found")
    
    # Check if main files exist
    required_files = ["app.py", "code_reviewer.py", "api.py", "README.md"]
    for file in required_files:
        if not Path(file).exists():
            print(f"❌ {file} not found")
            return False
        print(f"✅ {file} found")
    
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ["models", "logs", "temp", "uploads"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created {directory}/")
    
    return True

def run_tests():
    """Run basic tests"""
    print("\n🧪 Running tests...")
    
    try:
        result = subprocess.run([sys.executable, "test_app.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Tests passed")
            return True
        else:
            print(f"❌ Tests failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Tests timed out")
        return False
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        return False

def create_startup_scripts():
    """Create startup scripts for different platforms"""
    print("\n📝 Creating startup scripts...")
    
    # Windows batch file
    windows_script = """@echo off
echo Starting AI Code Review Assistant...
python run.py both
pause
"""
    Path("start.bat").write_text(windows_script)
    print("✅ Created start.bat")
    
    # Unix shell script
    unix_script = """#!/bin/bash
echo "Starting AI Code Review Assistant..."
python3 run.py both
"""
    unix_script_path = Path("start.sh")
    unix_script_path.write_text(unix_script)
    unix_script_path.chmod(0o755)
    print("✅ Created start.sh")
    
    return True

def create_docker_setup():
    """Create Docker setup if Docker is available"""
    print("\n🐳 Setting up Docker...")
    
    try:
        # Check if Docker is available
        subprocess.run(["docker", "--version"], check=True, capture_output=True)
        print("✅ Docker is available")
        
        # Build Docker image
        print("🔨 Building Docker image...")
        subprocess.run(["docker", "build", "-t", "ai-code-reviewer", "."], 
                      check=True, capture_output=True)
        print("✅ Docker image built successfully")
        
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Docker not available, skipping Docker setup")
        return True

def main():
    """Main deployment function"""
    print("🚀 AI Code Review Assistant - Deployment Script")
    print("=" * 60)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Deployment requirements not met. Please fix the issues above.")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies. Please check your Python environment.")
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("\n❌ Failed to create directories.")
        sys.exit(1)
    
    # Run tests
    if not run_tests():
        print("\n⚠️  Tests failed, but continuing with deployment...")
    
    # Create startup scripts
    if not create_startup_scripts():
        print("\n❌ Failed to create startup scripts.")
        sys.exit(1)
    
    # Setup Docker (optional)
    create_docker_setup()
    
    print("\n" + "=" * 60)
    print("🎉 Deployment completed successfully!")
    print("\n📱 To start the application:")
    print("   • Web Interface: python run.py web")
    print("   • API Server: python run.py api")
    print("   • Both: python run.py both")
    print("   • Windows: start.bat")
    print("   • Unix/Linux: ./start.sh")
    print("\n🌐 Access URLs:")
    print("   • Web Interface: http://localhost:8501")
    print("   • API Documentation: http://localhost:8000/docs")
    print("   • API Health Check: http://localhost:8000/health")
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()
