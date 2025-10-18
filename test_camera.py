#!/usr/bin/env python3
"""
Camera Test Script

This script helps identify which camera is the system webcam
and tests camera functionality.
"""

import cv2
import sys
from typing import List, Tuple


def test_camera(index: int) -> Tuple[bool, str]:
    """
    Test a camera at the given index.
    
    Args:
        index: Camera index to test
        
    Returns:
        Tuple of (success, info_message)
    """
    try:
        cap = cv2.VideoCapture(index)
        if not cap.isOpened():
            return False, f"Camera {index}: Could not open"
        
        # Try to read a frame
        ret, frame = cap.read()
        if not ret or frame is None:
            cap.release()
            return False, f"Camera {index}: Could not read frame"
        
        # Get camera properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        cap.release()
        return True, f"Camera {index}: Working - {width}x{height} @ {fps:.1f}fps"
        
    except Exception as e:
        return False, f"Camera {index}: Error - {e}"


def find_system_webcam() -> int:
    """
    Find the system webcam by testing available cameras.
    
    Returns:
        Index of the system webcam (usually 0)
    """
    print("Testing available cameras...")
    print("=" * 50)
    
    working_cameras = []
    
    # Test cameras 0-4 (most systems have webcam at 0)
    for i in range(5):
        success, info = test_camera(i)
        print(info)
        if success:
            working_cameras.append(i)
    
    print("=" * 50)
    
    if not working_cameras:
        print("❌ No working cameras found!")
        return -1
    
    # Camera 0 is usually the system webcam
    if 0 in working_cameras:
        print(f"✅ System webcam found at index 0")
        return 0
    
    # If 0 doesn't work, use the first working camera
    system_cam = working_cameras[0]
    print(f"⚠️  Camera 0 not available, using camera {system_cam} as system webcam")
    return system_cam


def test_camera_preview(index: int, duration: int = 5) -> None:
    """
    Show a preview of the camera for the specified duration.
    
    Args:
        index: Camera index to preview
        duration: Duration in seconds
    """
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        print(f"❌ Could not open camera {index}")
        return
    
    print(f"📹 Showing camera {index} preview for {duration} seconds...")
    print("Press 'q' to quit early or wait for auto-close")
    
    import time
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add text overlay
        cv2.putText(frame, f"Camera {index} - System Webcam", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to quit", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow(f"Camera {index} Preview", frame)
        
        # Check for quit or timeout
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        if time.time() - start_time > duration:
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Camera preview closed")


def main() -> None:
    """Main function."""
    print("System Webcam Detection Tool")
    print("=" * 30)
    
    # Find system webcam
    system_cam_index = find_system_webcam()
    
    if system_cam_index == -1:
        print("\n❌ No cameras found. Please check:")
        print("   - Camera is connected")
        print("   - Camera permissions are granted")
        print("   - No other applications are using the camera")
        sys.exit(1)
    
    print(f"\n✅ System webcam identified: Camera {system_cam_index}")
    
    # Ask if user wants to see preview
    try:
        response = input("\nWould you like to see a camera preview? (y/n): ").lower().strip()
        if response in ['y', 'yes']:
            test_camera_preview(system_cam_index, 5)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    
    print(f"\n🎯 The hand detection notepad will use camera {system_cam_index}")


if __name__ == "__main__":
    main()
