#!/usr/bin/env python3
"""
NumPy Compatibility Fix Script

This script fixes the NumPy version compatibility issue by downgrading
to a compatible version for MediaPipe and other packages.
"""

import subprocess
import sys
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


def main() -> None:
    """Main fix function."""
    print("NumPy Compatibility Fix")
    print("=" * 30)
    
    # First, uninstall current NumPy
    print("Step 1: Uninstalling current NumPy...")
    run_command([sys.executable, "-m", "pip", "uninstall", "numpy", "-y"], 
                "Uninstalling current NumPy")
    
    # Install compatible NumPy version
    print("\nStep 2: Installing compatible NumPy version...")
    success = run_command(
        [sys.executable, "-m", "pip", "install", "numpy>=1.24.0,<2.0.0"],
        "Installing NumPy 1.x"
    )
    
    if success:
        print("\n✓ NumPy compatibility fix completed!")
        print("You can now run the application:")
        print("  python hand_detection_notepad.py")
    else:
        print("\n✗ Fix failed. Please try running manually:")
        print("  pip uninstall numpy -y")
        print("  pip install 'numpy>=1.24.0,<2.0.0'")


if __name__ == "__main__":
    main()
