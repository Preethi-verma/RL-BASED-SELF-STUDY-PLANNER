#!/usr/bin/env python
"""
Quick start script for RL Study Optimizer
"""

import os
import sys
import subprocess

def main():
    print("🧠 RL Study Optimizer - Quick Start")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"])
        print("✅ Dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return
    
    # Create directories
    print("\n📁 Creating directories...")
    os.makedirs("models", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    print("✅ Directories created")
    
    # Launch Streamlit
    print("\n🚀 Launching dashboard...")
    print("Opening http://localhost:8501")
    print("Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            "app/dashboard.py",
            "--logger.level=warning"
        ])
    except KeyboardInterrupt:
        print("\n✅ Goodbye!")

if __name__ == "__main__":
    main()
