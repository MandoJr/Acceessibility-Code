import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"  # Fix OpenMP crash

import cv2
import easyocr
import pyttsx3
import time

# -----------------------------
# Initialize Text-to-Speech
# -----------------------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speech speed
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # Default voice

# -----------------------------
# Initialize EasyOCR
# -----------------------------
reader = easyocr.Reader(['en'])  # English

# -----------------------------
# Open Camera
# -----------------------------
cap = cv2.VideoCapture(0)  # 0 is default webcam
if not cap.isOpened():
    print("❌ Cannot access camera")
    raise SystemExit

print("✅ Reading text from camera in real-time. Press 'q' in window or Ctrl+C in console to stop.")

# -----------------------------
# Variables
# -----------------------------
previous_text = ""  # Avoid repeating same text
frame_count = 0
overlay_text = ""   # Text to display on camera

# -----------------------------
# Main Loop
# -----------------------------
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame.")
            break

        # Resize frame to reduce CPU usage
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Run OCR every 10 frames
        if frame_count % 10 == 0:
            results = reader.readtext(rgb_frame, detail=0)
            text = " ".join(results).strip()

            if text and text != previous_text:
                print("📢 Detected text:", text)
                overlay_text = text  # update overlay
                engine.say(text)
                engine.runAndWait()
                previous_text = text

        # Overlay detected text on camera
        if overlay_text:
            cv2.putText(small_frame, overlay_text, (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Show live camera feed
        cv2.imshow("Camera Feed - Press 'q' to quit", small_frame)

        frame_count += 1

        # Exit if user presses 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n👋 Exiting program...")
            break

        time.sleep(0.05)  # Small delay to reduce CPU usage

except KeyboardInterrupt:
    print("\n👋 Exiting program...")

finally:
    cap.release()
    cv2.destroyAllWindows()
    engine.stop()
