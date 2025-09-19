import numpy as np
import matplotlib.pyplot as plt


def compute_avg_distance(left_line, right_line):
    total_distance = 0
    num = min(len(left_line), len(right_line))
    for i in range(num):
        total_distance += (right_line[i] - left_line[i])
    return total_distance / num if num > 0 else 250


def create_points(line, avgd):
    return np.array([point + avgd for point in line])


def compute_average_slope(linex, liney):
    total = 0
    for i in range(1, len(linex)):
        total += (liney[i] - liney[i - 1]) / (linex[i] - linex[i - 1])
    return total / len(linex)


def get_histogram(img):
    return np.sum(img[img.shape[0] // 2 :, :], axis=0)


def plot_histogram(histogram):
    plt.clf()
    plt.plot(histogram)
    plt.title("Lane Line Histogram")
    plt.xlabel("Pixel Position")
    plt.ylabel("Sum of Pixel Intensities")
    plt.pause(0.1)


def calculate_centerline(left_curve, right_curve, plot_y):
    center_curve = (left_curve + right_curve) / 2
    return np.array([np.transpose(np.vstack([center_curve, plot_y]))])
