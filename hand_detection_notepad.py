#!/usr/bin/env python3
"""
Hand Detection Notepad Application

A GUI application that displays a camera feed with hand detection capabilities.
When a raised hand is detected, it copies all text from the notepad area to clipboard.

Author: AI Assistant
Date: 2024
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import cv2
import numpy as np
import mediapipe as mp
import pyperclip
from PIL import Image, ImageTk
import threading
from typing import Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class HandDetectionNotepad:
    """
    Main application class for the hand detection notepad.
    
    This class manages the GUI, camera feed, hand detection, and text copying functionality.
    """
    
    def __init__(self) -> None:
        """Initialize the application."""
        self.root = tk.Tk()
        self.root.title("Hand Detection Notepad")
        self.root.geometry("650x800")
        self.root.resizable(True, True)
        
        # Camera and detection variables
        self.cap: Optional[cv2.VideoCapture] = None
        self.camera_index: Optional[int] = None
        self.is_running = False
        self.camera_thread: Optional[threading.Thread] = None
        
        # MediaPipe setup
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Hand detection state
        self.last_hand_detected = False
        self.hand_detection_cooldown = 0
        self.cooldown_frames = 30  # 1 second at 30 FPS
        
        # Gesture detection state
        self.current_gesture = "No Hand"
        self.gesture_cooldown = 0
        self.gesture_cooldown_frames = 10  # Prevent rapid gesture changes
        
        # Open-Close gesture sequence detection
        self.last_gesture = "No Hand"
        self.open_close_sequence_active = False
        self.sequence_timeout = 0
        self.sequence_timeout_frames = 60  # 2 seconds at 30 FPS
        
        self.setup_ui()
        self.setup_camera()
        
    def setup_ui(self) -> None:
        """Set up the user interface components."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Camera frame
        camera_frame = ttk.LabelFrame(main_frame, text="Camera Feed (600x350)", padding="5")
        camera_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Camera display label
        self.camera_label = ttk.Label(camera_frame, text="Initializing camera...")
        self.camera_label.grid(row=0, column=0, padx=5, pady=5)
        
        # Control buttons frame
        control_frame = ttk.Frame(camera_frame)
        control_frame.grid(row=1, column=0, pady=(5, 0))
        
        # Start/Stop button
        self.start_button = ttk.Button(
            control_frame, 
            text="Start Camera", 
            command=self.toggle_camera
        )
        self.start_button.grid(row=0, column=0, padx=(0, 5))
        
        # Status label
        self.status_label = ttk.Label(control_frame, text="Camera: Stopped")
        self.status_label.grid(row=0, column=1, padx=(5, 0))
        
        # Camera info label
        self.camera_info_label = ttk.Label(control_frame, text="", font=("Arial", 9))
        self.camera_info_label.grid(row=1, column=0, columnspan=2, pady=(2, 0))
        
        # Gesture status frame
        gesture_frame = ttk.Frame(camera_frame)
        gesture_frame.grid(row=2, column=0, pady=(5, 0), sticky=(tk.W, tk.E))
        
        # Gesture status label
        ttk.Label(gesture_frame, text="Hand Gesture:", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=(0, 5))
        self.gesture_status_label = ttk.Label(
            gesture_frame, 
            text="No Hand", 
            font=("Arial", 10, "bold"),
            foreground="gray"
        )
        self.gesture_status_label.grid(row=0, column=1)
        
        # Sequence status label
        ttk.Label(gesture_frame, text="Sequence:", font=("Arial", 9)).grid(row=1, column=0, padx=(0, 5), pady=(2, 0))
        self.sequence_status_label = ttk.Label(
            gesture_frame, 
            text="Ready", 
            font=("Arial", 9),
            foreground="blue"
        )
        self.sequence_status_label.grid(row=1, column=1, pady=(2, 0))
        
        # Notepad frame
        notepad_frame = ttk.LabelFrame(main_frame, text="Notepad", padding="5")
        notepad_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        notepad_frame.columnconfigure(0, weight=1)
        notepad_frame.rowconfigure(0, weight=1)
        
        # Text area with scrollbar
        self.text_area = scrolledtext.ScrolledText(
            notepad_frame,
            wrap=tk.WORD,
            width=60,
            height=20,
            font=("Arial", 12)
        )
        self.text_area.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Instructions
        instructions = ttk.Label(
            notepad_frame,
            text="Instructions: Show OPEN hand, then CLOSE hand to copy all text to clipboard",
            font=("Arial", 10, "italic"),
            foreground="gray"
        )
        instructions.grid(row=1, column=0, pady=(5, 0))
        
    def setup_camera(self) -> None:
        """Initialize the camera capture with system webcam detection."""
        try:
            # Try to find the system webcam (usually index 0)
            self.cap = self.find_system_webcam()
            if self.cap is None:
                raise Exception("Could not find or open system webcam")
            
            # Set camera properties for optimal performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)  # Enable autofocus
            
            # Test camera by reading a frame
            ret, test_frame = self.cap.read()
            if not ret:
                raise Exception("Camera opened but cannot read frames")
            
            logger.info("System webcam initialized successfully")
            
            # Update camera info display
            camera_info = f"Using system webcam (index {self.camera_index})"
            self.camera_info_label.config(text=camera_info)
            
        except Exception as e:
            logger.error(f"Failed to initialize system webcam: {e}")
            messagebox.showerror("Camera Error", f"Failed to initialize system webcam: {e}")
            
    def find_system_webcam(self) -> Optional[cv2.VideoCapture]:
        """
        Find and return the system webcam.
        
        Returns:
            VideoCapture object for system webcam or None if not found
        """
        # Try common camera indices (0 is usually the system webcam)
        camera_indices = [0, 1, 2]
        
        for index in camera_indices:
            try:
                cap = cv2.VideoCapture(index)
                if cap.isOpened():
                    # Test if we can read a frame
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        logger.info(f"Found system webcam at index {index}")
                        self.camera_index = index
                        return cap
                    else:
                        cap.release()
                else:
                    cap.release()
            except Exception as e:
                logger.warning(f"Failed to test camera index {index}: {e}")
                continue
        
        logger.error("No working system webcam found")
        return None
            
    def toggle_camera(self) -> None:
        """Toggle camera on/off."""
        if not self.is_running:
            self.start_camera()
        else:
            self.stop_camera()
            
    def start_camera(self) -> None:
        """Start the camera feed and hand detection."""
        if self.cap is None or not self.cap.isOpened():
            messagebox.showerror("Error", "Camera not available")
            return
            
        self.is_running = True
        self.start_button.config(text="Stop Camera")
        self.status_label.config(text="Camera: Running")
        
        # Start camera thread
        self.camera_thread = threading.Thread(target=self.camera_loop, daemon=True)
        self.camera_thread.start()
        
        logger.info("Camera started")
        
    def stop_camera(self) -> None:
        """Stop the camera feed."""
        self.is_running = False
        self.start_button.config(text="Start Camera")
        self.status_label.config(text="Camera: Stopped")
        
        # Clear camera display
        self.camera_label.config(image="", text="Camera stopped")
        
        logger.info("Camera stopped")
        
    def camera_loop(self) -> None:
        """Main camera processing loop."""
        while self.is_running and self.cap is not None:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    continue
                    
                # Process frame for hand detection
                processed_frame = self.process_frame(frame)
                
                # Resize frame to fit the display (full width x 350)
                display_frame = cv2.resize(processed_frame, (600, 350))
                
                # Convert to PhotoImage for tkinter
                image = Image.fromarray(cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB))
                photo = ImageTk.PhotoImage(image)
                
                # Update GUI in main thread
                self.root.after(0, self.update_camera_display, photo)
                
            except Exception as e:
                logger.error(f"Error in camera loop: {e}")
                break
                
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Process frame for hand detection and gesture recognition.
        
        Args:
            frame: Input frame from camera
            
        Returns:
            Processed frame with hand landmarks and detection info
        """
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process frame with MediaPipe
        results = self.hands.process(rgb_frame)
        
        # Draw hand landmarks and detect gestures
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
                
                # Detect hand gestures
                gesture = self.detect_hand_gesture(hand_landmarks)
                self.update_gesture_status(gesture)
                
                # Check for open-close sequence (for text copying)
                self.check_open_close_sequence(gesture)
        else:
            # No hand detected
            self.update_gesture_status("No Hand")
                    
        # Add status text
        status_text = "Hand detected" if results.multi_hand_landmarks else "No hand detected"
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Add gesture information to the frame
        gesture_text = f"Gesture: {self.current_gesture}"
        color_map = {
            "No Hand": (128, 128, 128),
            "Open Hand": (0, 255, 0),
            "Closed Hand": (0, 0, 255),
            "Partial Hand": (0, 165, 255)
        }
        color = color_map.get(self.current_gesture, (128, 128, 128))
        cv2.putText(frame, gesture_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame
        
    def detect_hand_gesture(self, landmarks) -> str:
        """
        Detect whether the hand is open or closed.
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            String indicating the gesture: "Open Hand", "Closed Hand", or "No Hand"
        """
        # Get finger tip and MCP (knuckle) positions
        finger_tips = [
            self.mp_hands.HandLandmark.THUMB_TIP,
            self.mp_hands.HandLandmark.INDEX_FINGER_TIP,
            self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
            self.mp_hands.HandLandmark.RING_FINGER_TIP,
            self.mp_hands.HandLandmark.PINKY_TIP
        ]
        
        finger_mcps = [
            self.mp_hands.HandLandmark.THUMB_MCP,
            self.mp_hands.HandLandmark.INDEX_FINGER_MCP,
            self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP,
            self.mp_hands.HandLandmark.RING_FINGER_MCP,
            self.mp_hands.HandLandmark.PINKY_MCP
        ]
        
        extended_fingers = 0
        
        # Check each finger (except thumb - different logic)
        for i in range(1, 5):  # Index, Middle, Ring, Pinky
            tip = landmarks.landmark[finger_tips[i]]
            mcp = landmarks.landmark[finger_mcps[i]]
            
            # Finger is extended if tip is above MCP
            if tip.y < mcp.y:
                extended_fingers += 1
        
        # Check thumb separately (horizontal movement)
        thumb_tip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        thumb_ip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_IP]
        
        # Thumb is extended if it's spread out (tip is further from palm)
        thumb_extended = abs(thumb_tip.x - thumb_ip.x) > 0.05
        
        if thumb_extended:
            extended_fingers += 1
        
        # Determine gesture based on number of extended fingers
        if extended_fingers >= 4:
            return "Open Hand"
        elif extended_fingers <= 1:
            return "Closed Hand"
        else:
            return "Partial Hand"  # Some fingers extended, some not
        
    def update_gesture_status(self, gesture: str) -> None:
        """
        Update the gesture status display with cooldown to prevent flickering.
        
        Args:
            gesture: The detected gesture
        """
        # Apply cooldown to prevent rapid status changes
        if self.gesture_cooldown > 0:
            self.gesture_cooldown -= 1
            return
        
        # Only update if gesture actually changed
        if gesture != self.current_gesture:
            self.current_gesture = gesture
            
            # Update the display
            color_map = {
                "No Hand": "gray",
                "Open Hand": "green",
                "Closed Hand": "red",
                "Partial Hand": "orange"
            }
            
            color = color_map.get(gesture, "gray")
            self.gesture_status_label.config(text=gesture, foreground=color)
            
            # Set cooldown
            self.gesture_cooldown = self.gesture_cooldown_frames
            
            logger.info(f"Gesture detected: {gesture}")
    
    def check_open_close_sequence(self, gesture: str) -> None:
        """
        Check for open hand followed by closed hand sequence to trigger text copying.
        
        Args:
            gesture: Current detected gesture
        """
        # Handle sequence timeout
        if self.sequence_timeout > 0:
            self.sequence_timeout -= 1
            if self.sequence_timeout == 0:
                self.open_close_sequence_active = False
                logger.info("Open-close sequence timeout")
        
        # Check for sequence progression
        if gesture != self.last_gesture:
            if gesture == "Open Hand" and not self.open_close_sequence_active:
                # Start the sequence with open hand
                self.open_close_sequence_active = True
                self.sequence_timeout = self.sequence_timeout_frames
                self.sequence_status_label.config(text="Open Hand ✓", foreground="green")
                logger.info("Open-close sequence started: Open Hand detected")
                
            elif gesture == "Closed Hand" and self.open_close_sequence_active:
                # Complete the sequence with closed hand
                self.open_close_sequence_active = False
                self.sequence_timeout = 0
                self.sequence_status_label.config(text="Copied! ✓", foreground="blue")
                logger.info("Open-close sequence completed: Closed Hand detected")
                self.handle_text_copy()
                
            elif gesture == "No Hand" and self.open_close_sequence_active:
                # Reset sequence if hand disappears
                self.open_close_sequence_active = False
                self.sequence_timeout = 0
                self.sequence_status_label.config(text="Reset", foreground="red")
                logger.info("Open-close sequence reset: No Hand detected")
        
        self.last_gesture = gesture
    
    def handle_text_copy(self) -> None:
        """Handle text copying when open-close sequence is completed."""
        # Get text from notepad
        text_content = self.text_area.get("1.0", tk.END).strip()
        
        if text_content:
            try:
                # Copy to clipboard
                pyperclip.copy(text_content)
                
                # Update status
                self.status_label.config(text="Camera: Running - Text copied!")
                
                # Reset status after 2 seconds
                self.root.after(2000, lambda: self.status_label.config(text="Camera: Running"))
                self.root.after(2000, lambda: self.sequence_status_label.config(text="Ready", foreground="blue"))
                
                logger.info("Text copied to clipboard via open-close sequence")
                
            except Exception as e:
                logger.error(f"Failed to copy text: {e}")
                messagebox.showerror("Copy Error", f"Failed to copy text: {e}")
        else:
            logger.info("No text to copy")
        
    def detect_raised_hand(self, landmarks) -> bool:
        """
        Detect if hand is raised (palm facing camera with fingers extended).
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            True if raised hand is detected
        """
        # Get key landmark points
        wrist = landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
        middle_finger_tip = landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        middle_finger_mcp = landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
        
        # Check if middle finger tip is above the MCP joint (finger extended)
        finger_extended = middle_finger_tip.y < middle_finger_mcp.y
        
        # Check if hand is raised (wrist is in upper portion of frame)
        hand_raised = wrist.y < 0.6  # Adjust threshold as needed
        
        # Check if palm is facing camera (thumb side visible)
        thumb_tip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        thumb_ip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_IP]
        palm_facing = thumb_tip.x > thumb_ip.x  # Simplified check
        
        return finger_extended and hand_raised and palm_facing
        
    def handle_raised_hand(self) -> None:
        """Handle raised hand detection by copying text to clipboard."""
        # Implement cooldown to prevent multiple rapid copies
        if self.hand_detection_cooldown > 0:
            self.hand_detection_cooldown -= 1
            return
            
        # Get text from notepad
        text_content = self.text_area.get("1.0", tk.END).strip()
        
        if text_content:
            try:
                # Copy to clipboard
                pyperclip.copy(text_content)
                
                # Update status
                self.status_label.config(text="Camera: Running - Text copied!")
                
                # Reset status after 2 seconds
                self.root.after(2000, lambda: self.status_label.config(text="Camera: Running"))
                
                # Set cooldown
                self.hand_detection_cooldown = self.cooldown_frames
                
                logger.info("Text copied to clipboard")
                
            except Exception as e:
                logger.error(f"Failed to copy text: {e}")
                messagebox.showerror("Copy Error", f"Failed to copy text: {e}")
        else:
            logger.info("No text to copy")
            
    def update_camera_display(self, photo: ImageTk.PhotoImage) -> None:
        """
        Update the camera display in the GUI.
        
        Args:
            photo: PhotoImage to display
        """
        self.camera_label.config(image=photo, text="")
        self.camera_label.image = photo  # Keep a reference
        
    def on_closing(self) -> None:
        """Handle application closing."""
        self.stop_camera()
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
        self.root.destroy()
        
    def run(self) -> None:
        """Run the application."""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()


def main() -> None:
    """Main entry point of the application."""
    try:
        app = HandDetectionNotepad()
        app.run()
    except Exception as e:
        logger.error(f"Application error: {e}")
        messagebox.showerror("Application Error", f"An error occurred: {e}")


if __name__ == "__main__":
    main()
