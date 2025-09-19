import cv2
import numpy as np


def arrow_overlay(img, arrow, location):
    """Overlay arrow image with transparency."""
    h, w, _ = arrow.shape
    x, y = location
    alpha = arrow[:, :, 3] / 255
    blended = (1 - alpha[:, :, None]) * img[y:y+h, x:x+w, :3] + alpha[:, :, None] * arrow[:, :, :3]
    img[y:y+h, x:x+w, :3] = blended.astype(np.uint8)
    return img


def arrow_motion(frame, sl, arrow, count, angle):
    """Rotate arrow left/right/forward depending on frame match."""
    left = cv2.imread("assets/left.jpg")
    right = cv2.imread("assets/right.jpg")

    if count >= 200:
        angle = 0

    if frame.shape == right.shape and np.allclose(frame, right, atol=40):
        angle = -90
        count = 0
    elif frame.shape == left.shape and np.allclose(frame, left, atol=100):
        angle = 90
        count = 0

    if angle != 0:
        (h, w) = arrow.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated_arrow = cv2.warpAffine(arrow, M, (w, h))
    else:
        rotated_arrow = arrow

    count += 1
    result = arrow_overlay(sl, rotated_arrow, (20, 20))
    return result, count, angle
