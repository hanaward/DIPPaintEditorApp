import sys
import time
import cv2
import numpy as np
import math as math
from PyQt5.QtWidgets import (QApplication, QMainWindow, QAction, QFileDialog, QGraphicsView,
                            QTabWidget, QGraphicsScene, QGraphicsPixmapItem, QGraphicsRectItem,
                            QInputDialog, QVBoxLayout, QScrollArea,QWidget, QPushButton,
                            QHBoxLayout, QSplitter, QToolButton, QGridLayout, QColorDialog, QLabel)

from PyQt5.QtGui import QImage, QPixmap, QBrush, QPainter, QIcon, QTransform
from PyQt5.QtCore import Qt, QRectF, QSize, QTimer
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from ResizeSelectImage import ResizablePixmapItem
from DrawGraphics import CustomGraphicsScene
from A1UIPanel import (ScalingPanel, CropPanel, UndoPanel, RotatePanel, StitchPanel, 
                       ColorPalette,  BackgroundPanel, ShapeStylePanel, ColorConversionPanel,
                       PixelTool)
from SplashScreenA1 import SplashScreen


class PaintEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Paint Editor")
        self.setGeometry(100, 100, 1600, 800)
    
        panel_width = 300  # Width for the side panel

        self.images = []
        self.selected_image_item = None
        self.cropping_mode = False
        self.deleted_images = []  # List to store file paths of deleted images
        self.deleted_thumbnail = set()
        self.thumbnail_buttons = {}  # Maps file_path to thumbnail button
        self.new_canvas_created = False  # Track if a new canvas has been created
        
        # Main widget layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.splitter = QSplitter(Qt.Horizontal, self.central_widget)
        
        self.main_layout = QHBoxLayout(self.central_widget)  # Horizontal layout for side-by-side view
        self.main_layout.addWidget(self.splitter)
        
        # Side panel layout for buttons and tools with a scroll area
        self.side_panel = QWidget()
        self.side_layout = QVBoxLayout(self.side_panel)
        
        # Add a horizontal layout at the top for the buttons
        button_layout = QHBoxLayout()
        
        # Create tool buttons for "Open Image," "Save Image," and "New Canvas"
        self.open_button = QToolButton()
        self.open_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\photos-icon.png"))
        self.open_button.setIconSize(QSize(24, 24))
        self.open_button.setToolTip("Open an image")
        self.open_button.clicked.connect(self.load_images)
        
        self.save_button = QToolButton()
        self.save_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\saveIcon.png"))
        self.save_button.setIconSize(QSize(24, 24))
        self.save_button.setToolTip("Save the current image")
        self.save_button.clicked.connect(self.save_image)
        
        self.new_canvas_button = QToolButton()
        self.new_canvas_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\openfileIcon.png"))
        self.new_canvas_button.setIconSize(QSize(24, 24))
        self.new_canvas_button.setToolTip("Create a new canvas")
        self.new_canvas_button.clicked.connect(self.new_canvas)
        
        # Add buttons to the horizontal layout
        
        button_layout.addWidget(self.open_button)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.new_canvas_button)
        
        # Insert the button layout at the top of the side panel layout
        self.side_layout.addLayout(button_layout)

        
        self.thumbnail_layout = QVBoxLayout()  # Layout for thumbnails
        self.side_layout.addLayout(self.thumbnail_layout)
        
        # Main view for editing
        self.editor_tab_widget = QTabWidget()
        self.scene = CustomGraphicsScene(self, self.side_layout)
        self.scene.setBackgroundBrush(QBrush(Qt.black))
        self.view = QGraphicsView(self.scene)
        self.editor_tab_widget.addTab(self.view, "Editor")  # Editor tab
        self.update_freehand_button_state()



        # Create comparison tab widget (for comparison images)
        self.comparison_tab_widget = QTabWidget()
        self.comparison_tab_widget.setTabsClosable(True)
        self.comparison_tab_widget.tabCloseRequested.connect(self.close_tab)

        # Add editor and comparison widgets to splitter
        self.splitter.addWidget(self.editor_tab_widget)
        self.splitter.addWidget(self.comparison_tab_widget)

        # Set stretch factors after adding widgets to splitter
        self.splitter.setStretchFactor(0, 1)  # Stretch the editor proportionally
        self.splitter.setStretchFactor(1, 1) 
        # Set initial sizes
        self.splitter.setSizes([600, 800])
        
        
        # Initialize color palette and drawing canvas
        self.color_palette = ColorPalette(self.set_drawing_color)
        self.side_layout.addWidget(self.color_palette) 
        
        # Add each tool panel to the side layout
        self.shape_style_panel = ShapeStylePanel(self)
        self.side_layout.addWidget(self.shape_style_panel)
        
        
                # Add tools
        self.pixel_tool = PixelTool(scene=self.scene)  # Replace 'None' with your scene
        self.side_layout.addWidget(self.pixel_tool)




        
        grid_layout = QGridLayout()
   
        
        # Initialize each tool panel
        self.stitch_panel = StitchPanel(self)
        self.color_conversion_panel = ColorConversionPanel(self)
        self.scaling_panel = ScalingPanel(self)
        self.crop_panel = CropPanel(self)
        self.undo_panel = UndoPanel(self)
        self.rotate_panel = RotatePanel(self)


        grid_layout.addWidget(self.color_conversion_panel, 0, 0) 
        grid_layout.addWidget(self.stitch_panel, 1, 0)        
        grid_layout.addWidget(self.scaling_panel, 2, 0)   
        grid_layout.addWidget(self.rotate_panel, 3, 0)   
        grid_layout.addWidget(self.crop_panel, 4, 0)        
        grid_layout.addWidget(self.undo_panel, 4, 1)  


        # Add the grid layout to the side layout
        self.side_layout.addLayout(grid_layout)
        
# Adding background removal and replacement panel
        self.background_panel = BackgroundPanel(self)
        self.side_layout.addWidget(self.background_panel)
        
        



        # Wrap side panel in a QScrollArea for scrolling if needed
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.side_panel)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFixedWidth(panel_width)
        self.main_layout.addWidget(scroll_area)
        
        


        self.scaling_panel.scale_up_signal.connect(lambda factor: self.scale_image(factor))
        self.scaling_panel.scale_down_signal.connect(lambda factor: self.scale_image(factor))
        self.crop_panel.crop_mode_signal.connect(self.toggle_crop_mode)
        self.undo_panel.reset_button.clicked.connect(self.reset)
        self.rotate_panel.rotate_signal.connect(self.rotate_image)
        self.stitch_panel.stitch_signal.connect(self.stitch_images)
        self.background_panel.remove_background_signal.connect(self.remove_background)
        self.background_panel.replace_background_signal.connect(self.replace_background)
        


        
    def update_current_color(self, color):
        self.current_color = color
        print("Selected color:", color.name())

    def set_selected_image(self, item):
        self.selected_image_item = item

    def toggle_crop_mode(self, enabled):
        self.cropping_mode = enabled
        self.view.setCursor(Qt.CrossCursor if self.cropping_mode else Qt.ArrowCursor)
        
    def reset(self):
        """Reset the selected image to its original state."""
        if self.selected_image_item:
            self.selected_image_item.reset_to_original()

    def scale_image(self, scale_factor):
        if self.selected_image_item is not None:
            self.selected_image_item.scale_pixmap(scale_factor)

    def rotate_image(self, angle):
        if self.selected_image_item:
            pixmap = self.selected_image_item.pixmap()
            transform = QTransform()
            transform.rotate(angle)
            rotated_pixmap = pixmap.transformed(transform, Qt.SmoothTransformation)
            self.selected_image_item.setPixmap(rotated_pixmap)
        else:
            print("No image selected for rotation.")

            
    def stitch_images(self, direction):
        """Stitch all loaded images horizontally or vertically without any color transformations."""
        if len(self.images) < 2:
            print("Select at least two images to stitch.")
            return

        transformed_imgs = []
        original_file_paths = [file_path for _, file_path in self.images]  # Store paths of original images

        for img, file_path in self.images:
            target_height, target_width = 200, 200#resize
            resized_img = cv2.resize(img, (target_width, target_height))
            cropped_img = resized_img[:target_height, :target_width]
            transformed_imgs.append(cropped_img)

        # Ensure consistent dimensions for stitching
        if direction == "horizontal":
            min_height = min(img.shape[0] for img in transformed_imgs)
            transformed_imgs = [cv2.resize(img, (img.shape[1], min_height)) for img in transformed_imgs]
            stitched_image = cv2.hconcat(transformed_imgs)
        elif direction == "vertical":
            min_width = min(img.shape[1] for img in transformed_imgs)
            transformed_imgs = [cv2.resize(img, (min_width, img.shape[0])) for img in transformed_imgs]
            stitched_image = cv2.vconcat(transformed_imgs)
        else:
            print("Invalid direction. Use 'horizontal' or 'vertical'.")
            return

        # Remove thumbnails for the original images
        for file_path in original_file_paths:
            self.delete_thumbnail(file_path)

        # Update images list to only include the stitched image
        self.images = [(stitched_image, "stitched_image")]

        # Create a new thumbnail for the stitched image
        self.create_thumbnail(stitched_image, "stitched_image")

        # Display the stitched image in the editor
        self.display_images()

        # Ensure consistent dimensions for stitching
        if direction == "horizontal":
            min_height = min(img.shape[0] for img in transformed_imgs)
            transformed_imgs = [cv2.resize(img, (img.shape[1], min_height)) for img in transformed_imgs]
            stitched_image = cv2.hconcat(transformed_imgs)
        elif direction == "vertical":
            min_width = min(img.shape[1] for img in transformed_imgs)
            transformed_imgs = [cv2.resize(img, (min_width, img.shape[0])) for img in transformed_imgs]
            stitched_image = cv2.vconcat(transformed_imgs)
        else:
            print("Invalid direction. Use 'horizontal' or 'vertical'.")
            return
        
        for item in self.scene.items():
            if isinstance(item, ResizablePixmapItem):
                self.scene.removeItem(item)

        # Display the stitched image
        self.images = [(stitched_image, "stitched_image")]
        self.display_images()

    def set_drawing_color(self, color):
        # This sets the brush color in the drawing widget based on the selected color from the palette
        self.scene.set_brush_color(color)
        
    
    
    def update_freehand_button_state(self):
        """Enable or disable the freehand button based on the new canvas state."""
        if hasattr(self.scene, 'freehand_button'):
            self.scene.freehand_button.setEnabled(self.new_canvas_created)



    def convert_color(self, color_model):
        if self.selected_image_item is not None:
            self.selected_image_item.apply_color_transform(color_model)

    def reset_color(self):
        if self.selected_image_item is not None:
            self.selected_image_item.apply_color_transform("RGB")

            
    def load_images(self):
        # Clear deleted_images list to allow reopening deleted images
        self.deleted_images.clear()

        # Load new images
        file_paths, _ = QFileDialog.getOpenFileNames(self, "Open Images", "", "Images (*.png *.xpm *.jpg *.bmp)")
        for file_path in file_paths:
            # Check if the image is not already loaded before adding it
            if file_path not in [path for _, path in self.images]:
                image = cv2.imread(file_path)
                if image is not None:
                    image = self.normalize_image(image)
                    self.images.append((image, file_path))
                    self.create_thumbnail(image, file_path)  # Generate thumbnail for the image


        if self.images:
            self.display_images()

    def delete_thumbnail(self, file_path):
        # Remove the thumbnail button if it exists
        if file_path in self.thumbnail_buttons:
            thumbnail_button = self.thumbnail_buttons.pop(file_path)
            self.thumbnail_layout.removeWidget(thumbnail_button)
            thumbnail_button.deleteLater()  # Remove the widget and free memory
        self.deleted_thumbnail.add(file_path)  # Mark as deleted to prevent reappearance


    def delete_image(self, image_item):
        """Remove an image item from the scene and mark it as deleted."""
        if image_item in self.scene.items():
            self.scene.removeItem(image_item)
        
                # # Remove the image from the list
            file_path = image_item.file_path
            self.images = [(img, path) for img, path in self.images if path != file_path]
            
            self.deleted_thumbnail.add(file_path)

            
            # Remove the thumbnail button from the layout and dictionary
        if file_path in self.thumbnail_buttons:
            thumbnail_button = self.thumbnail_buttons.pop(file_path)  # Remove button from dictionary
            self.thumbnail_layout.removeWidget(thumbnail_button)  # Remove button from layout
            thumbnail_button.deleteLater()  # Delete the button widget to free memory
            
    def normalize_image(self, image):
    # Use the dimensions of the QGraphicsView as the canvas size
        canvas_width = self.view.viewport().width()
        canvas_height = self.view.viewport().height()
        image_height, image_width = image.shape[:2]
        
        # Calculate the scale factor to fit the image within the view dimensions
        scale_factor = min(canvas_width / image_width, canvas_height / image_height)
        new_width = int(image_width * scale_factor)
        new_height = int(image_height * scale_factor)
        
        # Resize the image to fit within the view
        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)


    def remove_background(self):
        if not self.selected_image_item:
            print("No image selected for background removal.")
            return
        
        # Get a copy of the original image data in BGR format for OpenCV compatibility
        img = self.selected_image_item.original_image_data.copy()
        
        # Define a mask for background removal
        mask = np.zeros(img.shape[:2], np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        rect = (10, 10, img.shape[1] - 10, img.shape[0] - 10)
        
        # Use GrabCut to remove the background
        cv2.grabCut(img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
        img_foreground = img * mask2[:, :, np.newaxis]
        
        # Convert the result to RGB format for display in Qt
        img_foreground_rgb = cv2.cvtColor(img_foreground, cv2.COLOR_BGR2RGB)
        h, w = img_foreground.shape[:2]
        q_image = QImage(img_foreground_rgb.data, w, h, img_foreground_rgb.strides[0], QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)
        
        # Save mask and foreground for use in replacement
        self.foreground_mask = mask2
        self.foreground_image = img_foreground

        # Apply any cropping or resizing as necessary
        if hasattr(self.selected_image_item, 'crop_rect') and self.selected_image_item.crop_rect.isValid():
            crop_rect = self.selected_image_item.crop_rect
            pixmap = pixmap.copy(crop_rect)
        
        if self.selected_image_item.current_pixmap.size() != self.selected_image_item.original_pixmap.size():
            pixmap = pixmap.scaled(self.selected_image_item.current_pixmap.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Update the displayed pixmap with the background-removed image
        self.selected_image_item.current_pixmap = pixmap
        self.selected_image_item.setPixmap(pixmap)


    def replace_background(self, new_background_path=None):
        if not self.selected_image_item or not hasattr(self, 'foreground_mask') or not hasattr(self, 'foreground_image'):
            print("No image selected for background replacement or background not removed yet.")
            return
        
        # If a path is not provided, open a file dialog to select the new background
        if not new_background_path:
            new_background_path, _ = QFileDialog.getOpenFileName(self, "Select Background Image", "", "Images (*.png *.jpg *.jpeg)")
            if not new_background_path:
                return  # Exit if no file selected

        # Load the background image
        background = cv2.imread(new_background_path)
        if background is None:
            print("Failed to load background image.")
            return
        
        # Resize the background to match the foreground dimensions
        h, w = self.foreground_image.shape[:2]
        background = cv2.resize(background, (w, h))

        # Convert the foreground mask to binary format (0 and 255)
        mask_fg = (self.foreground_mask * 255).astype(np.uint8)
        mask_bg = cv2.bitwise_not(mask_fg)

        # Debug: Check mask values
        print("Foreground mask unique values:", np.unique(mask_fg))
        print("Background mask unique values:", np.unique(mask_bg))
        
        # Extract only the background part of the new background image
        background_with_hole = cv2.bitwise_and(background, background, mask=mask_bg)
        
        # Extract only the foreground part of the original image
        foreground_only = cv2.bitwise_and(self.foreground_image, self.foreground_image, mask=mask_fg)
        
        # Combine the foreground and the new background
        combined_img = cv2.add(background_with_hole, foreground_only)
        
        # Convert to RGB for display in Qt
        combined_img_rgb = cv2.cvtColor(combined_img, cv2.COLOR_BGR2RGB)
        result_qimage = QImage(combined_img_rgb.data, w, h, combined_img_rgb.strides[0], QImage.Format_RGB888)
        result_pixmap = QPixmap.fromImage(result_qimage)
        
        # Apply any previous transformations (resize, crop)
        if hasattr(self.selected_image_item, 'crop_rect') and self.selected_image_item.crop_rect.isValid():
            crop_rect = self.selected_image_item.crop_rect
            result_pixmap = result_pixmap.copy(crop_rect)

        if self.selected_image_item.current_pixmap.size() != self.selected_image_item.original_pixmap.size():
            result_pixmap = result_pixmap.scaled(self.selected_image_item.current_pixmap.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Update the displayed pixmap with the new background
        self.selected_image_item.current_pixmap = result_pixmap
        self.selected_image_item.setPixmap(result_pixmap)
        
        # Save the replacement background for future operations
        self.replacement_background = background
        self.background_replaced = True





    def load_image_compare(self, pixmap):
        """Load an image and set it as the original and initial edited image for comparison."""
        self.original_pixmap = pixmap
        self.current_pixmap = pixmap.copy()

    def open_comparison_tab(self, pixmap, label="Original"):
        """Open a new tab with the original image for comparison."""
        # Create a new scene and view for the original image
        scene = QGraphicsScene()
        scene.addPixmap(pixmap)
        view = QGraphicsView(scene)


        # Add a new tab to the comparison tab widget on the right
        self.comparison_tab_widget.addTab(view, label)
        self.comparison_tab_widget.setCurrentWidget(view) # Switch to the new tab
        

    def close_tab(self, index):
        """Close a tab in comparison_tab_widget at the given index."""
        if self.comparison_tab_widget == self.sender():  # Ensure it's from the comparison tab
            self.comparison_tab_widget.removeTab(index)


    def save_image(self):
        # Ask the user for a file path to save the canvas
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Canvas", "", "PNG(*.png);;JPEG(*.jpg *.jpeg);;All Files(*.*)")
        if not file_path:
            return  # Exit if the user cancels

        # Define the dimensions based on the scene's bounding rectangle
        rect = self.scene.itemsBoundingRect()
        image = QImage(int(rect.width()), int(rect.height()), QImage.Format_ARGB32)
        image.fill(Qt.white)  # Fill with white background to simulate the canvas color

        # Create a painter to render the scene onto the QImage
        painter = QPainter(image)
        self.scene.render(painter, QRectF(image.rect()), rect)  # Render the scene
        painter.end()  # End the painter

        # Save the QImage to the specified file
        image.save(file_path)

    def new_canvas(self):
        width, ok1 = QInputDialog.getInt(self, "Canvas Width", "Enter width:")
        height, ok2 = QInputDialog.getInt(self, "Canvas Height:", "Enter height:")
        if ok1 and ok2:
            # Clear the scene and remove all image items
            for item in self.scene.items():
                if isinstance(item, ResizablePixmapItem) or isinstance(item, QGraphicsPixmapItem):
                    self.scene.removeItem(item)  # Remove image items from the scene

            # Clear the images list
            self.images.clear()

            # Clear and delete all thumbnails from the layout and dictionary
            for file_path, thumbnail_button in self.thumbnail_buttons.items():
                self.thumbnail_layout.removeWidget(thumbnail_button)  # Remove button from layout
                thumbnail_button.deleteLater()  # Delete the button to free memory
            self.thumbnail_buttons.clear()  # Clear the dictionary of thumbnail buttons

            # Clear deleted images record if needed
            self.deleted_thumbnail.clear()

            # Create new canvas background in the scene
            self.scene.clear()  # Clear any remaining items
            self.scene.create_new_canvas(width, height)
            self.new_canvas_created = True
            self.update_freehand_button_state()  # Enable freehand button

            # Create a white rectangle as the new canvas
            canvas_rect = QGraphicsRectItem(0, 0, width, height)
            canvas_rect.setBrush(QBrush(Qt.white))  # Set canvas color to white

            # Set Z value so it stays behind other items
            canvas_rect.setZValue(-1000)  # Negative Z value keeps it behind other items
            self.scene.addItem(canvas_rect)

            # Center the canvas in the view
            self.view.setSceneRect(canvas_rect.boundingRect())
            self.view.centerOn(canvas_rect)
            
    


    def create_thumbnail(self, image, file_path):
        # Resize the image for thumbnail display (100x100 pixels)
        thumbnail = cv2.resize(image, (100, 100))
        height, width, channel = thumbnail.shape
        bytes_per_line = 3 * width
        thumbnail_qimage = QImage(thumbnail.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        thumbnail_pixmap = QPixmap.fromImage(thumbnail_qimage)
        
        # Create a button with the thumbnail
        thumbnail_button = QPushButton()
        thumbnail_button.setIcon(QIcon(thumbnail_pixmap))
        thumbnail_button.setIconSize(QSize(100, 100))
        
        thumbnail_button.clicked.connect(lambda: self.bring_image_to_front(file_path))


        # Add thumbnail button to the layout
        self.thumbnail_layout.addWidget(thumbnail_button)
        self.thumbnail_buttons[file_path] = thumbnail_button  # Track the button by file path

        
    def bring_image_to_front(self, file_path):
        # Find the image item associated with the file path and bring it to the front
        for item in self.scene.items():
            if isinstance(item, ResizablePixmapItem) and item.file_path == file_path:
                item.setZValue(1)  # Bring the selected item to the front
                item.setSelected(True)  # Optionally select the item for visual feedback

                # Lower the Z-value of all other items
                for other_item in self.scene.items():
                    if isinstance(other_item, ResizablePixmapItem) and other_item != item:
                        other_item.setZValue(0)
                break




    def display_images(self, file_path=None):
        x_offset = 0

        for img, file_path in self.images:
            if img is None:
                print(f"Warning: Could not load image from {file_path}")
                continue
            
            img = self.normalize_image(img)  # Use normalize_image to ensure it fits within canvas


            try:
                if len(img.shape) == 2:
                    height, width = img.shape
                    q_img = QImage(img.data, width, height, width, QImage.Format_Grayscale8)
                else:
                    height, width, channel = img.shape
                    bytes_per_line = 3 * width
                    q_img = QImage(img.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
            except Exception as e:
                print(f"Error converting image from {file_path}: {e}")
                continue

            pixmap = QPixmap.fromImage(q_img)
            pixmap_item = ResizablePixmapItem(pixmap, file_path, parent_editor=self)
            
            # Ensure images are draggable and at a higher Z value than canvas
            pixmap_item.setFlags(QGraphicsPixmapItem.ItemIsMovable | QGraphicsPixmapItem.ItemIsSelectable)
            pixmap_item.setZValue(0)  # Set image items at a higher Z value than canvas
            pixmap_item.setPos(x_offset, 0)
            self.scene.addItem(pixmap_item)
            x_offset += width + 10

# Assuming PaintEditor is defined in this same file
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Path to the splash screen icon (adjust the path as needed)
    icon_path = r"D:\fdip2024\projectfdip\projectvenv12\SplashScreenIcon.png"

    # Initialize and show the splash screen
    splash = SplashScreen(icon_path, "Loading, please wait...", duration=3000)
    splash.show()

    # Create the main PaintEditor window
    main_window = PaintEditor()

   # Set a timer to close the splash screen and show the main window
    QTimer.singleShot(3000, lambda: (splash.close(), main_window.show()))
    
    # Run the application event loop
    sys.exit(app.exec_())
