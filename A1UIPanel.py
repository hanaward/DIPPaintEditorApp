
import numpy as np
import math as math
from PyQt5.QtWidgets import (QToolButton, QRadioButton, QButtonGroup, QVBoxLayout, QWidget, QGraphicsPixmapItem,
                             QHBoxLayout, QSpinBox, QColorDialog, QCheckBox, QLabel, QGridLayout, QGraphicsPathItem, 
                             QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem, QMenu, QAction)
from PyQt5.QtGui import QColor, QIcon, QCursor, QPixmap, QPainter, QBrush
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


class ScalingPanel(QWidget):
    scale_up_signal = pyqtSignal(float)
    scale_down_signal = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout()
        self.scale_up_button = QToolButton()
        self.scale_down_button = QToolButton()

        # Set icons, tooltips, and size for the scaling buttons
        self.scale_up_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\scaleUpIcon.png"))
        self.scale_up_button.setToolTip("Scale Up")
        self.scale_up_button.setIconSize(QSize(24, 24))

        self.scale_down_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\scaleDownIcon.png"))
        self.scale_down_button.setToolTip("Scale Down")
        self.scale_down_button.setIconSize(QSize(24, 24))

        layout.addWidget(self.scale_up_button)
        layout.addWidget(self.scale_down_button)
        self.setLayout(layout)

        self.scale_up_button.clicked.connect(lambda: self.scale_up_signal.emit(1.2))
        self.scale_down_button.clicked.connect(lambda: self.scale_down_signal.emit(0.8))


class CropPanel(QWidget):
    crop_mode_signal = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        self.setFixedWidth(200)

        self.crop_button = QToolButton()
        self.crop_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\conf\cropIcon.png"))
        self.crop_button.setToolTip("Toggle Crop Mode")
        self.crop_button.setCheckable(True)
        self.crop_button.setIconSize(QSize(24, 24))
        self.crop_button.clicked.connect(self.toggle_crop_mode)

        self.layout.addWidget(self.crop_button)

    def toggle_crop_mode(self):
        self.crop_mode_signal.emit(self.crop_button.isChecked())


class UndoPanel(QWidget):
    def __init__(self, parent_editor=None):
        super().__init__(parent_editor)
        self.parent_editor = parent_editor
        layout = QVBoxLayout()
        self.setLayout(layout)
        self.setFixedWidth(200)

        self.reset_button = QToolButton()
        self.reset_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\undoIcon.png"))
        self.reset_button.setToolTip("Undo Changes")
        self.reset_button.setIconSize(QSize(24, 24))
        layout.addWidget(self.reset_button)

        # Connect the button to the main window's undo method
        self.reset_button.clicked.connect(self.on_reset_button_clicked)

    def on_reset_button_clicked(self):
        if self.parent_editor and self.parent_editor.selected_image_item:
            self.parent_editor.selected_image_item.reset_to_original()


class RotatePanel(QWidget):
    rotate_signal = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout()
        self.setLayout(layout)
        self.setFixedWidth(200)

        self.rotate_clockwise_button = QToolButton()
        self.rotate_counterclockwise_button = QToolButton()

        # Set icons, tooltips, and sizes for the rotate buttons
        self.rotate_clockwise_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\rotateClockwiseIcon.png"))
        self.rotate_clockwise_button.setToolTip("Rotate Clockwise")
        self.rotate_clockwise_button.setIconSize(QSize(24, 24))

        self.rotate_counterclockwise_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\rotateAnticlockIcon.png"))
        self.rotate_counterclockwise_button.setToolTip("Rotate Counterclockwise")
        self.rotate_counterclockwise_button.setIconSize(QSize(24, 24))

        layout.addWidget(self.rotate_clockwise_button)
        layout.addWidget(self.rotate_counterclockwise_button)

        self.rotate_clockwise_button.clicked.connect(lambda: self.rotate_signal.emit(90))
        self.rotate_counterclockwise_button.clicked.connect(lambda: self.rotate_signal.emit(-90))


class StitchPanel(QWidget):
    stitch_signal = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout()
        self.setLayout(layout)
        self.setFixedWidth(200)

        self.stitch_horizontal_button = QToolButton()
        self.stitch_vertical_button = QToolButton()

        # Set icons, tooltips, and sizes for the stitching buttons
        self.stitch_horizontal_button.setText("Stitch Horizontal")
        self.stitch_horizontal_button.setToolTip("Stitch Images Horizontally")
        self.stitch_horizontal_button.setIconSize(QSize(24, 24))

        self.stitch_vertical_button.setText("Stitch Vertical")
        self.stitch_vertical_button.setToolTip("Stitch Images Vertically")
        self.stitch_vertical_button.setIconSize(QSize(24, 24))

        layout.addWidget(self.stitch_horizontal_button)
        layout.addWidget(self.stitch_vertical_button)

        self.stitch_horizontal_button.clicked.connect(lambda: self.stitch_signal.emit("horizontal"))
        self.stitch_vertical_button.clicked.connect(lambda: self.stitch_signal.emit("vertical"))


class ColorPalette(QWidget):
    def __init__(self, on_color_selected):
        super().__init__()
        self.on_color_selected = on_color_selected
        self.setWindowTitle("Color Palette")
        self.initUI()

    def initUI(self):
        grid_layout = QGridLayout()
        grid_layout.setHorizontalSpacing(1)  # Minimal horizontal spacing between columns
        grid_layout.setVerticalSpacing(2)    # Minimal vertical spacing between rows
        grid_layout.setContentsMargins(0, 0, 0, 0)  

        colors = [
            '#000000', '#FFFFFF', '#FF0000', '#00FF00', '#0000FF',
            '#FFFF00', '#00FFFF', '#FF00FF', '#808080', '#C0C0C0',
            '#800000', '#808000', '#008000', '#800080', '#008080', '#000080'
        ]

        button_size = QSize(30, 30)  # Smaller button size for compact layout
        for i, color in enumerate(colors):
            color_button = QToolButton()
            color_button.setStyleSheet(f"background-color: {color}; border: 1px solid #000;")
            color_button.setFixedSize(button_size)
            color_button.clicked.connect(lambda _, col=color: self.on_color_selected(col))
            
            # Place buttons in a grid layout with 4 columns
            row, col = divmod(i, 8)
            grid_layout.addWidget(color_button, row, col)

        self.setLayout(grid_layout)

class BackgroundPanel(QWidget):
    remove_background_signal = pyqtSignal()
    replace_background_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout()
        self.setLayout(layout)
        self.setFixedWidth(200)

        self.remove_button = QToolButton()
        self.remove_button.setText("Remove Background")
        self.remove_button.setToolTip("Remove Background")
        self.remove_button.setIconSize(QSize(24, 24))
        self.remove_button.clicked.connect(self.remove_background_signal.emit)
        layout.addWidget(self.remove_button)

        self.replace_button = QToolButton()
        self.replace_button.setText("Replace Background")
        self.replace_button.setToolTip("Replace Background")
        self.replace_button.setIconSize(QSize(24, 24))
        self.replace_button.clicked.connect(self.replace_background_signal.emit)
        layout.addWidget(self.replace_button)


class ShapeStylePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        self.setFixedWidth(200)

        button_grid_layout = QGridLayout()

        self.border_color_button = QToolButton()
        self.border_color_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\penIcon.png"))
        self.border_color_button.setToolTip("Choose Border Color")
        self.border_color_button.setIconSize(QSize(24, 24))
        self.border_color_button.clicked.connect(self.choose_border_color)
        button_grid_layout.addWidget(self.border_color_button, 0, 0)

        self.fill_color_button = QToolButton()
        self.fill_color_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\fillIcon.png"))
        self.fill_color_button.setToolTip("Choose Fill Color")
        self.fill_color_button.setIconSize(QSize(24, 24))
        self.fill_color_button.clicked.connect(self.choose_fill_color)
        button_grid_layout.addWidget(self.fill_color_button, 0, 1)

        self.line_thickness_label = QLabel("Line Thickness")
        self.line_thickness_spinbox = QSpinBox()
        self.line_thickness_spinbox.setRange(1, 10)
        self.line_thickness_spinbox.setValue(2)
        button_grid_layout.addWidget(self.line_thickness_label, 1, 0)
        button_grid_layout.addWidget(self.line_thickness_spinbox, 1, 1)

        self.fill_checkbox = QCheckBox("Fill Shape")
        self.fill_checkbox.setChecked(True)

        self.layout.addLayout(button_grid_layout)
        self.layout.addWidget(self.fill_checkbox)

        self.border_color = QColor("black")
        self.fill_color = QColor("red")

    def choose_border_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.border_color = color
            print("Border color selected:", color.name())

    def choose_fill_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.fill_color = color
            print("Fill color selected:", color.name())


class ColorConversionPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)
        self.setFixedWidth(200)

        self.rgb_radio = QRadioButton("RGB")
        self.hsv_radio = QRadioButton("HSV")
        self.gray_radio = QRadioButton("GRAY")
        self.ycrcb_radio = QRadioButton("YCrCb")
        self.hls_radio = QRadioButton("HLS")
        self.cie_radio = QRadioButton("CIE")

        self.layout.addWidget(self.rgb_radio)
        self.layout.addWidget(self.hsv_radio)
        self.layout.addWidget(self.gray_radio)
        self.layout.addWidget(self.ycrcb_radio)
        self.layout.addWidget(self.hls_radio)
        self.layout.addWidget(self.cie_radio)

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.rgb_radio)
        self.button_group.addButton(self.hsv_radio)
        self.button_group.addButton(self.gray_radio)
        self.button_group.addButton(self.ycrcb_radio)
        self.button_group.addButton(self.hls_radio)
        self.button_group.addButton(self.cie_radio)

        self.button_group.buttonToggled.connect(self.on_color_conversion_selected)
        self.main_window = parent

    def on_color_conversion_selected(self, button, checked):
        if checked:
            color_model = button.text()
            self.main_window.convert_color(color_model)


class PixelTool(QWidget):
    def __init__(self, scene, parent=None):
        super().__init__(parent)
        self.scene = scene
        self.fill_color = QColor("red")  # Default fill color
        self.single_pixel_mode = False  # Default to flood-fill mode

        # Create the Pixel Tool menu button
        self.pixel_tool_button = QToolButton()
        self.pixel_tool_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\eyedropper.png"))
        self.pixel_tool_button.setToolTip("Open Pixel Tool Menu")

        # Create a dropdown menu
        self.pixel_tool_menu = QMenu(self)

        # Add the Single Pixel Mode toggle
        self.single_pixel_action = self.pixel_tool_menu.addAction("Single Pixel Mode")
        self.single_pixel_action.setCheckable(True)
        self.single_pixel_action.toggled.connect(self.toggle_single_pixel_mode)

        # Add the Fill Mode toggle
        self.fill_mode_action = self.pixel_tool_menu.addAction("Fill Mode")
        self.fill_mode_action.setCheckable(True)
        self.fill_mode_action.setChecked(True)  # Default to Fill Mode
        self.fill_mode_action.toggled.connect(self.toggle_fill_mode)


        self.pixel_tool_button.setMenu(self.pixel_tool_menu)
        self.pixel_tool_button.setPopupMode(QToolButton.InstantPopup)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.pixel_tool_button)
        self.setLayout(layout)
        
    def restore_original_event(self):
        """Restore the original mousePressEvent."""
        self.scene.mousePressEvent = self.original_mouse_press_event
        
    def open_color_picker(self):
        """Open QColorDialog and set the fill color."""
        color = QColorDialog.getColor(initial=self.fill_color, parent=self)
        if color.isValid():
            self.fill_color = color
            print(f"Selected color: {self.fill_color.name()}")

    def toggle_single_pixel_mode(self, checked):
        """Enable or disable single pixel mode."""
        self.single_pixel_mode = checked
        if checked:
            self.fill_mode_action.setChecked(False)  # Disable Fill Mode
            print("Single Pixel Mode enabled.")
            self.open_color_picker()  # Open color picker when Single Pixel Mode is enabled
        else:
            print("Single Pixel Mode disabled.")

    def toggle_fill_mode(self, checked):
        """Enable or disable fill mode."""
        if checked:
            self.single_pixel_mode = False  # Disable Single Pixel Mode
            self.single_pixel_action.setChecked(False)  # Uncheck Single Pixel Mode
            print("Fill Mode enabled.")
            self.open_color_picker()  # Open color picker when Fill Mode is enabled
        else:
            print("Fill Mode disabled.")


    def change_color(self):
        """Open QColorDialog and apply the selected color to a shape or image."""
        color = QColorDialog.getColor(initial=self.fill_color, parent=self)
        if color.isValid():
            self.fill_color = color
            print(f"Selected color: {self.fill_color.name()}")
            self.scene.mousePressEvent = self.apply_fill_to_shape_or_image

    def change_single_pixel(self):
        """Open QColorDialog and change only one pixel."""
        color = QColorDialog.getColor(initial=self.fill_color, parent=self)
        if color.isValid():
            self.fill_color = color
            print(f"Selected color for single pixel: {self.fill_color.name()}")
            self.scene.mousePressEvent = self.change_pixel_at_click
            
    
    def apply_fill_to_shape_or_image(self, event):
        """Apply the selected color to the clicked shape or image."""
        if event.button() == Qt.LeftButton:
            x, y = event.scenePos().x(), event.scenePos().y()

            # Check if the click intersects with any item in the scene
            for item in self.scene.items():
                if isinstance(item, (QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem)):
                    # Apply fill color to a shape
                    item.setBrush(QBrush(self.fill_color))
                    print(f"Filled shape with color: {self.fill_color.name()}")
                    return

            # Fallback to image flood-fill
            try:
                target_color = self.scene.get_pixel_color(x, y)
                self.scene.flood_fill(x, y, target_color, self.fill_color)
                print(f"Image filled with color: {self.fill_color.name()}")
            except Exception as e:
                print(f"Error in fill operation: {e}")

    def change_pixel_at_click(self, event):
        """Change a single pixel at the clicked position to the selected color."""
        if event.button() == Qt.LeftButton:
            x, y = event.scenePos().x(), event.scenePos().y()
            for item in self.scene.items():
                if isinstance(item, QGraphicsPixmapItem):
                    # Map scene position to pixmap coordinates
                    item_pos = item.mapFromScene(x, y)
                    if item.boundingRect().contains(item_pos):
                        pixmap = item.pixmap()
                        img = pixmap.toImage()
                        painter = QPainter(img)
                        painter.setPen(self.fill_color)
                        painter.drawPoint(int(item_pos.x()), int(item_pos.y()))
                        painter.end()
                        item.setPixmap(QPixmap.fromImage(img))
                        print(f"Pixel changed to color: {self.fill_color.name()}")
                        return
            print("No valid item found for pixel change.")



