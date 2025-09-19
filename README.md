# Lane Detection and Compass Overlay using OpenCV & PySide6

## Version 
**4.0**

## Overview

This project is a real-time lane detection and visualization system using Python, OpenCV, and PySide6.
It processes video input, detects road lanes through perspective transformation and sliding window search, and overlays a dynamic compass arrow that indicates direction.
The system runs inside a GUI application, allowing playback control, live lane visualization, and logging of processed frames.

---

## Features

- Video-based lane detection with perspective transform
- Sliding window search to track left/right lanes
- Dynamic lane centerline calculation
- Compass arrow overlay with rotation (left, right, forward)
- PySide6 GUI with play/pause and directional controls
- Real-time logging of processed frames

---

## Dependencies

- Python 3.10+
- OpenCV (cv2)
- PySide6
- NumPy
- Matplotlib
- scikit-image

---

## Instructions

- Run main.py
- The application window will open:
    - Left panel shows the raw video feed
    - Bottom panel shows the lane detection overlay
    - Right panel provides playback and arrow controls
    - Logs of processed frames appear in the text box
- Press the pause/play button to toggle playback
- Close the window to exit

---

## Module Descriptions

main.py
- Entry point of the application.
- Initializes the GUI (Application) with video input and starts the PySide6 event loop.

lane_detection/gui.py
- Contains the Application class (Qt GUI).
- Handles video playback, user controls, logging, and frame display.
- Connects image processing functions with the interface.

lane_detection/processing.py
- Core lane detection logic:
    - perspective(img): applies perspective warp
    - process_image(img): applies color masking, edge detection, blurring
    - sliding_window_search(): detects lanes and calculates centerline

lane_detection/overlay.py
- Manages arrow overlays:
    - arrow_overlay(img, arrow, pos): overlays arrow with transparency
    - arrow_motion(frame, sl, arrow): rotates arrow left/right/forward

lane_detection/utils.py
- Helper functions:
    - Lane distance calculation (compute_avg_distance)
    - Point generation (create_points)
    - Average slope (compute_average_slope)
    - Lane histogram (get_histogram, plot_histogram)

---

## Notes

- Place input assets (video + arrow images) in the assets/ folder.
- For different road environments, tune HSV thresholds in color_mask().
- Arrow detection logic (arrow_motion) can be extended to support more road signs.

---

## License

This project is licensed under the MIT License.
See the LICENSE file for details.