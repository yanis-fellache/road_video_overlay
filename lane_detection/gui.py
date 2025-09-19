import cv2
from PySide6 import QtCore, QtGui, QtWidgets
from lane_detection.processing import perspective, process_image, sliding_window_search
from lane_detection.overlay import arrow_motion


class Application(QtWidgets.QMainWindow):
    def __init__(self, filename):
        super().__init__()

        self.setWindowTitle("Lane Detection")
        self.resize(800, 600)

        self.avg_distance = 250
        self.prev_leftx, self.prev_lefty, self.prev_rightx, self.prev_righty = None, None, None, None
        self.count = 200
        self.angle = 0

        self.__paused = True

        self.__central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.__central_widget)

        self.__layout = QtWidgets.QGridLayout()
        self.__layout.setColumnStretch(0, 1)
        self.__layout.setColumnStretch(1, 1)
        self.__layout.setRowStretch(0, 1)
        self.__layout.setRowStretch(1, 1)

        self.__central_widget.setLayout(self.__layout)

        self.__raw_label = QtWidgets.QLabel(self.__central_widget)
        self.__raw_label.setScaledContents(False)
        self.__raw_label.setAlignment(QtCore.Qt.AlignCenter)
        self.__layout.addWidget(self.__raw_label, 0, 0)

        self.__result_label = QtWidgets.QLabel(self.__central_widget)
        self.__result_label.setScaledContents(False)
        self.__result_label.setAlignment(QtCore.Qt.AlignCenter)
        self.__layout.addWidget(self.__result_label, 1, 0)

        self.__controls_layout = QtWidgets.QGridLayout()
        self.__controls = QtWidgets.QWidget(self.__central_widget)
        self.__controls.setLayout(self.__controls_layout)
        self.__layout.addWidget(self.__controls, 0, 1)

        self.__play_button = QtWidgets.QPushButton(self.__controls)
        self.__play_button.setIcon(
            self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MediaPause)
        )
        self.__controls_layout.addWidget(self.__play_button, 1, 1)

        def toggle_playback():
            self.__paused = not self.__paused
            self.__play_button.setIcon(
                self.style().standardIcon(
                    QtWidgets.QStyle.StandardPixmap.SP_MediaPlay if self.__paused else QtWidgets.QStyle.StandardPixmap.SP_MediaPause
                )
            )

        self.__play_button.clicked.connect(toggle_playback)

        self.__log = QtWidgets.QTextEdit(self.__central_widget)
        self.__log.setReadOnly(True)
        self.__log.setFont(QtGui.QFont("monospace"))
        self.__log.setStyleSheet("QTextEdit { padding: 10px; }")
        self.__layout.addWidget(self.__log, 1, 1)

        self.__video_stream = cv2.VideoCapture(filename)
        self.__original_frame = None
        self.__current_frame = None

        self.__arrow_image = cv2.imread("assets/arrow.png", cv2.IMREAD_UNCHANGED)
        self.__arrow_image = cv2.resize(self.__arrow_image, (108, 80))
        self.__frame_count = 0

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.__main_loop)
        self.timer.start()
    def __main_loop(self):
        if self.__paused:
            return

        if not self.begin_frame():
            self.close()
            return

        self.process_frame()
        self.display_frame()
        self.update_log(f"Processed Frame {self.__frame_count}")
        self.__frame_count += 1

    def begin_frame(self) -> bool:
        """Read next video frame."""
        ret, frame = self.__video_stream.read()
        if not ret or frame is None:
            return False
        self.__original_frame = cv2.resize(frame, (640, 480))
        self.__current_frame = self.__original_frame.copy()
        return True

    def process_frame(self):
        """Apply lane detection and arrow overlay."""
        warped, inv_matrix = perspective(self.__original_frame)
        processed = process_image(warped)
        sl = sliding_window_search(processed, self.__original_frame, inv_matrix)
        self.__current_frame, self.count, self.angle = arrow_motion(
            self.__original_frame, sl, self.__arrow_image, self.count, self.angle
        )

    def display_frame(self):
        """Display raw and processed frames."""
        raw_frame = cv2.cvtColor(self.__original_frame, cv2.COLOR_BGR2RGB)
        result_frame = cv2.cvtColor(self.__current_frame, cv2.COLOR_BGR2RGB)

        raw_qimg = QtGui.QImage(
            raw_frame,
            raw_frame.shape[1],
            raw_frame.shape[0],
            raw_frame.strides[0],
            QtGui.QImage.Format_RGB888,
        )
        result_qimg = QtGui.QImage(
            result_frame,
            result_frame.shape[1],
            result_frame.shape[0],
            result_frame.strides[0],
            QtGui.QImage.Format_RGB888,
        )

        self.__raw_label.setPixmap(
            QtGui.QPixmap.fromImage(raw_qimg).scaled(
                self.__raw_label.width(),
                self.__raw_label.height(),
                QtCore.Qt.KeepAspectRatio,
            )
        )
        self.__result_label.setPixmap(
            QtGui.QPixmap.fromImage(result_qimg).scaled(
                self.__result_label.width(),
                self.__result_label.height(),
                QtCore.Qt.KeepAspectRatio,
            )
        )

    def update_log(self, message: str):
        """Log messages in the GUI."""
        self.__log.append(message)
