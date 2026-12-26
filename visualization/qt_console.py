visualization/qt_console.py
Qt-based visualization console for NLSE‑Lindblad unified pipeline.

Features:
- Real-time 2D slice viewer
- Spectrum viewer
- Telemetry panel
- Start/stop/step controls
- Integration with UnifiedPipeline
import sys
import numpy as np
import cupy as cp
from PyQt5 import QtCore, QtGui, QtWidgets

from orchestration.pipeline import UnifiedPipeline


# ============================================================
# Utility functions
# ============================================================

def gpu_to_numpy(arr: cp.ndarray) -> np.ndarray:
    """Convert GPU array to CPU numpy array."""
    return cp.asnumpy(arr)


def normalize_image(img: np.ndarray) -> np.ndarray:
    """Normalize image to 0–255."""
    img = np.abs(img)
    img = img / img.max() if img.max() > 0 else img
    return (255 * img).astype(np.uint8)


# ============================================================
# Qt Image Widget
# ============================================================

class ImageWidget(QtWidgets.QLabel):
    """
    QLabel that displays numpy arrays as grayscale images.
    """

    def update_image(self, img: np.ndarray):
        h, w = img.shape
        qimg = QtGui.QImage(img.data, w, h, w, QtGui.QImage.Format_Grayscale8)
        pix = QtGui.QPixmap.fromImage(qimg)
        self.setPixmap(pix)


# ============================================================
# Main Visualization Window
# ============================================================

class NLSEConsole(QtWidgets.QWidget):
    """
    Qt console for real-time visualization of NLSE‑Lindblad simulation.
    """

    def __init__(self, pipeline: UnifiedPipeline):
        super().__init__()

        self.pipeline = pipeline
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_frame)

        self.running = False
        self.slice_z = pipeline.gpu.nz // 2

        self.init_ui()

    # --------------------------------------------------------
    # UI Setup
    # --------------------------------------------------------

    def init_ui(self):
        self.setWindowTitle("NLSE‑Lindblad Qt Console")
        self.setGeometry(100, 100, 1200, 700)

        # Layouts
        main_layout = QtWidgets.QHBoxLayout(self)
        left_layout = QtWidgets.QVBoxLayout()
        right_layout = QtWidgets.QVBoxLayout()

        # Image widgets
        self.wave_img = ImageWidget()
        self.spec_img = ImageWidget()

        left_layout.addWidget(QtWidgets.QLabel("Wavefunction Slice"))
        left_layout.addWidget(self.wave_img)

        left_layout.addWidget(QtWidgets.QLabel("Spectrum"))
        left_layout.addWidget(self.spec_img)

        # Controls
        self.start_btn = QtWidgets.QPushButton("Start")
        self.stop_btn = QtWidgets.QPushButton("Stop")
        self.step_btn = QtWidgets.QPushButton("Step")
        self.speed_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.speed_slider.setRange(10, 200)
        self.speed_slider.setValue(100)

        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.step_btn.clicked.connect(self.single_step)

        right_layout.addWidget(QtWidgets.QLabel("Controls"))
        right_layout.addWidget(self.start_btn)
        right_layout.addWidget(self.stop_btn)
        right_layout.addWidget(self.step_btn)
        right_layout.addWidget(QtWidgets.QLabel("Speed"))
        right_layout.addWidget(self.speed_slider)

        # Telemetry
        self.telemetry_box = QtWidgets.QTextEdit()
        self.telemetry_box.setReadOnly(True)

        right_layout.addWidget(QtWidgets.QLabel("Telemetry"))
        right_layout.addWidget(self.telemetry_box)

        main_layout.addLayout(left_layout)
        main_layout.addLayout(right_layout)

    # --------------------------------------------------------
    # Simulation Control
    # --------------------------------------------------------

    def start(self):
        self.running = True
        interval = self.speed_slider.value()
        self.timer.start(interval)

    def stop(self):
        self.running = False
        self.timer.stop()

    def single_step(self):
        self.pipeline.step()
        self.update_frame()

    # --------------------------------------------------------
    # Frame Update
    # --------------------------------------------------------

    def update_frame(self):
        # Run step if running
        if self.running:
            self.pipeline.step()

        psi = self.pipeline.gpu.psi
        psi_np = gpu_to_numpy(psi[:, :, self.slice_z])
        psi_img = normalize_image(psi_np)
        self.wave_img.update_image(psi_img)

        # Spectrum
        spec = cp.abs(cp.fft.fftn(self.pipeline.gpu.psi))**2
        spec_np = gpu_to_numpy(spec[:, :, self.slice_z])
        spec_img = normalize_image(spec_np)
        self.spec_img.update_image(spec_img)

        # Telemetry
        state = self.pipeline.bonsai.get_state()
        self.update_telemetry(state)

    # --------------------------------------------------------
    # Telemetry Display
    # --------------------------------------------------------

    def update_telemetry(self, state: dict):
        text = (
            f"Step: {state['step']}\n"
            f"Norm: {state['norm']:.4f}\n"
            f"Energy: {state['energy']:.4f}\n"
            f"Spectral Peak: {state['spectral_peak']:.4f}\n"
        )
        self.telemetry_box.setText(text)


# ============================================================
# Standalone Launcher
# ============================================================

def main():
    pipeline = UnifiedPipeline()

    app = QtWidgets.QApplication(sys.argv)
    console = NLSEConsole(pipeline)
    console.show()
    sys.exit(app.exec_())


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    main()
