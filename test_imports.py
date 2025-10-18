#!/usr/bin/env python3
"""
Test script to verify all imports work correctly.
"""

def test_imports():
    """Test all required imports for the hand detection notepad."""
    print("Testing imports...")
    
    try:
        import tkinter as tk
        print("✓ tkinter imported successfully")
    except ImportError as e:
        print(f"✗ tkinter import failed: {e}")
        return False
    
    try:
        from tkinter import ttk, scrolledtext, messagebox
        print("✓ tkinter submodules imported successfully")
    except ImportError as e:
        print(f"✗ tkinter submodules import failed: {e}")
        return False
    
    try:
        import cv2
        print("✓ OpenCV imported successfully")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✓ NumPy imported successfully (version: {np.__version__})")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    try:
        import mediapipe as mp
        print("✓ MediaPipe imported successfully")
    except ImportError as e:
        print(f"✗ MediaPipe import failed: {e}")
        return False
    
    try:
        import pyperclip
        print("✓ pyperclip imported successfully")
    except ImportError as e:
        print(f"✗ pyperclip import failed: {e}")
        return False
    
    try:
        from PIL import Image, ImageTk
        print("✓ Pillow imported successfully")
    except ImportError as e:
        print(f"✗ Pillow import failed: {e}")
        return False
    
    try:
        import threading
        print("✓ threading imported successfully")
    except ImportError as e:
        print(f"✗ threading import failed: {e}")
        return False
    
    try:
        from typing import Optional, Tuple
        print("✓ typing imported successfully")
    except ImportError as e:
        print(f"✗ typing import failed: {e}")
        return False
    
    try:
        import logging
        print("✓ logging imported successfully")
    except ImportError as e:
        print(f"✗ logging import failed: {e}")
        return False
    
    print("\n🎉 All imports successful! The application should run without issues.")
    return True


if __name__ == "__main__":
    test_imports()
