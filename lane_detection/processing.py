import cv2
import numpy as np
from lane_detection.utils import (
    compute_avg_distance,
    create_points,
    compute_average_slope,
    get_histogram,
    calculate_centerline,
)


def perspective(img):
    """Apply perspective warp."""
    tl, bl, tr, br = (150, 350), (10, 460), (420, 350), (560, 460)
    pts1 = np.float32([tl, bl, tr, br])
    pts2 = np.float32([[0, 0], [0, 480], [640, 0], [480, 640]])
    matrix = cv2.getPerspectiveTransform(pts1, pts2)
    inv_matrix = cv2.getPerspectiveTransform(pts2, pts1)
    warped = cv2.warpPerspective(img, matrix, (640, 480))
    return warped, inv_matrix


def color_mask(img):
    """Apply HSV masking to isolate lane lines."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    white_mask = cv2.inRange(hsv, (0, 10, 200), (255, 20, 255))
    yellow_mask = cv2.inRange(hsv, (10, 70, 80), (50, 255, 255))
    green_mask = cv2.inRange(hsv, (25, 40, 40), (90, 255, 255))
    non_grass_mask = cv2.bitwise_not(green_mask)
    lane_mask = cv2.bitwise_or(white_mask, yellow_mask)
    final_mask = cv2.bitwise_and(lane_mask, non_grass_mask)
    masked = cv2.bitwise_and(img, img, mask=final_mask)
    return masked


def process_image(img):
    """Convert image to edges for lane detection."""
    masked = color_mask(img)
    gray = cv2.cvtColor(masked, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 1)
    edges = cv2.Canny(blur, 50, 150)
    return edges


def sliding_window_search(binary_warped, original_img, inv_matrix):
    """Sliding window method for lane detection."""
    histogram = get_histogram(binary_warped)
    midpoint = np.int32(histogram.shape[0] / 2)
    leftx_base = np.argmax(histogram[:midpoint])
    rightx_base = np.argmax(histogram[midpoint:]) + midpoint

    nwindows = 6
    window_height = np.int32(binary_warped.shape[0] / nwindows)
    nonzero = binary_warped.nonzero()
    nonzeroy, nonzerox = np.array(nonzero[0]), np.array(nonzero[1])
    leftx_current, rightx_current = leftx_base, rightx_base
    margin, minpix = 100, 50
    left_lane_inds, right_lane_inds = [], []

    for window in range(nwindows):
        win_y_low = binary_warped.shape[0] - (window + 1) * window_height
        win_y_high = binary_warped.shape[0] - window * window_height
        win_xleft_low, win_xleft_high = leftx_current - margin, leftx_current + margin
        win_xright_low, win_xright_high = rightx_current - margin, rightx_current + margin

        left_inds = (
            (nonzeroy >= win_y_low)
            & (nonzeroy < win_y_high)
            & (nonzerox >= win_xleft_low)
            & (nonzerox < win_xleft_high)
        ).nonzero()[0]
        right_inds = (
            (nonzeroy >= win_y_low)
            & (nonzeroy < win_y_high)
            & (nonzerox >= win_xright_low)
            & (nonzerox < win_xright_high)
        ).nonzero()[0]

        left_lane_inds.append(left_inds)
        right_lane_inds.append(right_inds)

        if len(left_inds) > minpix:
            leftx_current = np.int32(np.mean(nonzerox[left_inds]))
        if len(right_inds) > minpix:
            rightx_current = np.int32(np.mean(nonzerox[right_inds]))

    left_lane_inds = np.concatenate(left_lane_inds)
    right_lane_inds = np.concatenate(right_lane_inds)

    leftx, lefty = nonzerox[left_lane_inds], nonzeroy[left_lane_inds]
    rightx, righty = nonzerox[right_lane_inds], nonzeroy[right_lane_inds]
    lane_image = np.zeros_like(original_img)
    plot_y = np.linspace(0, original_img.shape[0] - 1, original_img.shape[0])

    if len(leftx) and len(lefty):
        left_fit = np.polyfit(lefty, leftx, 2)
        left_curve = np.polyval(left_fit, plot_y)
        left_points = np.array([np.transpose(np.vstack([left_curve, plot_y]))])
        cv2.polylines(
            lane_image, np.int32([left_points]), isClosed=False, color=(0, 255, 0), thickness=10
        )

    if len(rightx) and len(righty):
        right_fit = np.polyfit(righty, rightx, 2)
        right_curve = np.polyval(right_fit, plot_y)
        right_points = np.array([np.transpose(np.vstack([right_curve, plot_y]))])
        cv2.polylines(
            lane_image, np.int32([right_points]), isClosed=False, color=(0, 0, 255), thickness=10
        )

    if len(leftx) and len(rightx):
        center_points = calculate_centerline(left_curve, right_curve, plot_y)
        cv2.polylines(
            lane_image, np.int32([center_points]), isClosed=False, color=(255, 255, 0), thickness=5
        )

    unwarped_lane = cv2.warpPerspective(
        lane_image, inv_matrix, (original_img.shape[1], original_img.shape[0])
    )
    result = cv2.addWeighted(original_img, 1, unwarped_lane, 10, 0)
    return result
