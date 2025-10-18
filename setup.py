#!/usr/bin/env python3
"""
Setup script for Hand Detection Notepad Application

This script helps install dependencies and set up the environment.
"""

import subprocess
import sys
import os
from typing import List


def run_command(command: List[str], description: str) -> bool:
    """
    Run a command and return success status.
    
    Args:
        command: Command to run as list of strings
        description: Description of what the command does
        
    Returns:
        True if command succeeded, False otherwise
    """
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        if e.stdout:
            print(f"stdout: {e.stdout}")
        if e.stderr:
            print(f"stderr: {e.stderr}")
        return False


def check_python_version() -> bool:
    """Check if Python version is 3.8 or higher."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"✗ Python 3.8+ required, but found {version.major}.{version.minor}")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} detected")
    return True


def install_dependencies() -> bool:
    """Install required dependencies."""
    if not os.path.exists("requirements.txt"):
        print("✗ requirements.txt not found")
        return False
        
    return run_command(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
        "Installing dependencies from requirements.txt"
    )


def main() -> None:
    """Main setup function."""
    print("Hand Detection Notepad - Setup Script")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n✗ Setup failed. Please check the error messages above.")
        sys.exit(1)
    
    print("\n✓ Setup completed successfully!")
    print("\nTo run the application:")
    print("  python hand_detection_notepad.py")
    print("\nMake sure you have a camera connected to your computer.")


if __name__ == "__main__":
    main()
