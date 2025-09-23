import sys
from PySide6 import QtWidgets
from lane_detection.gui import Application

######################################################################################
# Version 4.0
# Program for lane detection and overlaying a compass rose on a video feed.
#
# perspective()
#       Parameters: image frame
#       Return: perspective transformed image and inverse transformation matrix
#
# color_mask()
#       Parameters: image frame
#       Return: color masked image
#
# process_image()
#       Parameters: image frame
#       Return: edge-detected image
#
# compute_avg_distance()
#       Parameters: left lane points, right lane points
#       Return: average lane width
#
# create_points()
#       Parameters: lane points, average distance
#       Return: generated points for missing lanes
#
# compute_average_slope()
#       Parameters: lane x-coordinates, lane y-coordinates
#       Return: average slope of lane
#
# hough_lines()
#       Parameters: edge-detected image
#       Return: detected lines using Hough Transform
#
# get_histogram()
#       Parameters: image frame
#       Return: histogram of pixel intensities in lower half of image
#
# plot_histogram()
#       Parameters: histogram
#       Return: None (displays histogram plot)
#
# calculate_centerline()
#       Parameters: left lane curve, right lane curve, y-coordinates
#       Return: centerline points
#
# arrow_overlay()
#       Parameters: image frame, arrow image, position
#       Return: image with arrow overlayed
#
# sliding_window_search()
#       Parameters: binary warped image, original image, inverse matrix
#       Return: image with detected lanes and centerline
#
# arrow_motion()
#       Parameters: image frame
#       Return: image with rotated directional arrow overlay
#
# main()
#       Parameters: None
#       Return: None (executes video processing loop)
#
######################################################################################


################################## PSEUDOCODE #######################################
#
# 1. Open video file
# 2. Load arrow image and resize
# 3. While video is playing:
#       a. Read frame
#       b. Resize frame
#       c. Apply perspective transformation
#       d. Process image for lane detection
#       e. Detect lanes using sliding window method
#       f. Overlay arrow indicating direction
#       g. Display processed frames
#       h. Exit on key press
# 4. Release video and close all windows
#
######################################################################################

def main():
    app = QtWidgets.QApplication(sys.argv)
    if sys.platform == "win32":
        app.setStyle("Fusion")
    widget = Application("assets/drivingPWP.mp4")
    widget.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
