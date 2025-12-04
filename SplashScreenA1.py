import sys
import time
from PyQt5.QtWidgets import QMainWindow, QApplication, QSplashScreen, QProgressBar, QLabel
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QFont, QColor

class SplashScreen(QSplashScreen):
    def __init__(self, icon_path, loading_text="Loading...", duration=3000):
        # Set up a blue background
        pixmap = QPixmap(250, 200)
        pixmap.fill(QColor("#1E90FF"))  # Dodger blue color

        super().__init__(pixmap)
        
        

        # Center loading text in the splash screen
        self.loading_label = QLabel(loading_text, self)
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setFont(QFont("Arial", 14))
        self.loading_label.setStyleSheet("color: white;")
        self.loading_label.setGeometry(0, pixmap.height() // 2 - 20, pixmap.width(), 30)

        # Load and display the additional icon below the loading text
        icon_pixmap = QPixmap(icon_path)
        if icon_pixmap.isNull():
            print("Error: Icon image not found or path is incorrect.")
        else:
            # Position the icon below the loading text, centered
            self.icon_label = QLabel(self)
            self.icon_label.setPixmap(icon_pixmap.scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.icon_label.setGeometry((pixmap.width() - 50) // 2, pixmap.height() // 2 + 20, 50, 50)

        # Set up progress bar
        self.progress = QProgressBar(self)
        self.progress.setGeometry(50, self.height() - 30, self.width() - 100, 15)
        self.progress.setStyleSheet("""
            QProgressBar { border: 1px solid grey; border-radius: 5px; }
            QProgressBar::chunk { background-color: #00BFFF; }
        """)
        
        # Timer for updating progress
        self.progress_value = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(30)  # Update every 30ms
        
        # Auto-close after specified duration
        QTimer.singleShot(duration, self.close_splash)

    def update_progress(self):
        if self.progress_value >= 100:
            self.timer.stop()
        else:
            self.progress_value += 1  # Increment progress
            self.progress.setValue(self.progress_value)
            
    def close_splash(self):
        self.timer.stop()
        self.close()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Main Application")
        self.setGeometry(100, 100, 800, 600)
        
        # Add a simple label to indicate that the main app has loaded
        label = QLabel("Main Application Loaded", self)
        label.setAlignment(Qt.AlignCenter)
        label.setGeometry(100, 100, 600, 400)



