import cv2
import numpy as np
import math
from PyQt5.QtWidgets import QGraphicsPixmapItem, QMenu, QInputDialog, QGraphicsRectItem, QGraphicsPathItem, QColorDialog
from PyQt5.QtGui import QPixmap, QImage, QColor, QPen, QPainter, QPainterPath, QBrush, QTransform
from PyQt5.QtCore import Qt, QPointF, QRectF, QRect

class ResizablePixmapItem(QGraphicsPixmapItem):
    def __init__(self, pixmap, file_path, parent_editor):
        super().__init__(pixmap)
        self.parent_editor = parent_editor
        self.original_pixmap = pixmap
        self.current_pixmap = pixmap
        self.file_path = file_path
        self.rotation_angle = 0
        self.brush_mode = False  # Track if brush mode is active
        self.brush_radius = 10  # Default brush radius
        self.brush_color = QColor(255, 0, 0)  # Default brush color (red)


        # Convert the original pixmap to a numpy array for color transformations
        self.original_image_data = self.pixmap_to_numpy(self.original_pixmap)

        # Enable selection, movement, and hover events
        self.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
        self.setFlag(QGraphicsPixmapItem.ItemIsMovable, True)
        self.setAcceptHoverEvents(True)

        # Initialize resizing handles
        self.handles = []
        self.handle_size = 8
        self.handle_positions = [QPointF(0, 0), QPointF(1, 0), QPointF(0, 1), QPointF(1, 1)]
        self.resizing = False
        self.resize_handle = None
        
        # Rotation attributes
        self.rotating = False
        self.rotation_handle = None
        self.init_rotation_handle()
        
        self.init_handles()

        # Cropping attributes
        self.cropping = False
        self.crop_rect_item = None
        self.crop_start_pos = None

    def show_context_menu(self, event):
        """Display context menu for the image item."""
        menu = QMenu()
        details_action = menu.addAction("Image Details")
        delete_action = menu.addAction("Delete Image")
        bring_front_action = menu.addAction("Bring to Front")
        send_back_action = menu.addAction("Send to Back")
        compare_action = menu.addAction("Compare Original")

        action = menu.exec_(event.screenPos())
        if action == details_action:
            self.show_image_details()
        elif action == delete_action:
            self.parent_editor.delete_image(self)
        elif action == bring_front_action:
            self.bring_to_front()
        elif action == send_back_action:
            self.send_to_back()
        elif action == compare_action:
            self.parent_editor.open_comparison_tab(self.original_pixmap, "Original Image")


    def show_image_details(self):
        """Display image details in a QInputDialog box."""
        width = self.current_pixmap.width()
        height = self.current_pixmap.height()
        image_type = self.file_path.split('.')[-1].upper() if '.' in self.file_path else "Unknown"
        
        details_text = (f"File Name: {self.file_path.split('/')[-1]}\n"
                        f"Image Size: {width} x {height}\n"
                        "Resolution: 72 DPI\n"
                        f"Image Type: {image_type}")
        
        # Display the details in an input dialog
        QInputDialog().getMultiLineText(None, "Image Details", "Details:", details_text)
        
    def bring_to_front(self):
        # Set Z-value to the highest Z-value in the scene
        max_z = max(item.zValue() for item in self.scene().items())
        self.setZValue(max_z + 1)  # Increase Z-value to bring to front
        
    def send_to_back(self):
        """Send this image item to the lowest Z-value among images, keeping it above the canvas."""
        
        # Step 1: Define a fixed ZValue for the canvas and ensure it's set only once
        CANVAS_Z_VALUE = -1000   # Canvas is always at -1000
        IMAGE_BASE_Z_VALUE = 0   # Minimum Z-value for images, ensuring they stay above the canvas

        # Identify and set the canvas ZValue (assuming it's a QGraphicsRectItem)
        for item in self.scene().items():
            if isinstance(item, QGraphicsRectItem):  # Check for canvas item
                item.setZValue(CANVAS_Z_VALUE)       # Set canvas to the back

        # Step 2: Set this item's ZValue just above the canvas but at the lowest image ZValue
        self.setZValue(IMAGE_BASE_Z_VALUE)

        # Step 3: Ensure all other images are above this item by assigning increasing ZValues
        z_value_counter = IMAGE_BASE_Z_VALUE + 1  # Start from one above the base
        for item in sorted(self.scene().items(), key=lambda x: x.zValue()):
            if isinstance(item, ResizablePixmapItem) and item != self:
                item.setZValue(z_value_counter)    # Increment ZValue for each item to layer them
                z_value_counter += 1               # Increment counter for the next image


    def pixmap_to_numpy(self, pixmap):
        """Convert QPixmap to a numpy array in BGR format for OpenCV."""
        q_img = pixmap.toImage().convertToFormat(QImage.Format_RGB888)
        width, height = q_img.width(), q_img.height()
        ptr = q_img.bits()
        ptr.setsize(height * width * 3)
        arr = np.array(ptr).reshape((height, width, 3))
        return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

    def init_handles(self):
        """Initialize corner handles for resizing."""
        for position in self.handle_positions:
            handle = QGraphicsRectItem(-self.handle_size / 2, -self.handle_size / 2, self.handle_size, self.handle_size, self)
            handle.setPen(QPen(Qt.black))
            handle.setBrush(QColor("red"))
            self.handles.append(handle)
        self.update_handles_position()

    def init_rotation_handle(self):
        """Initialize the rotation handle as an arrow shape above the top-center."""
        arrow_path = QPainterPath()
        arrow_path.moveTo(0, -self.handle_size * 2)
        arrow_path.lineTo(-self.handle_size, -self.handle_size * 3)
        arrow_path.lineTo(self.handle_size, -self.handle_size * 3)
        arrow_path.closeSubpath()

        self.rotation_handle = QGraphicsPathItem(arrow_path, self)
        self.rotation_handle.setBrush(QBrush(QColor("blue")))
        self.rotation_handle.setPen(QPen(Qt.black))
        self.update_rotation_handle_position()

    def update_handles_position(self):
        rect = self.boundingRect()
        for i, handle in enumerate(self.handles):
            handle.setPos(QPointF(rect.width() * self.handle_positions[i].x(),
                                  rect.height() * self.handle_positions[i].y()))
        self.update_rotation_handle_position()

    def update_rotation_handle_position(self):
        rect = self.boundingRect()
        self.rotation_handle.setPos(rect.width() / 2, -self.handle_size * 2)

    def hoverMoveEvent(self, event):
        cursor_changed = False
        for handle in self.handles:
            if handle.contains(event.pos() - handle.pos()):
                self.setCursor(Qt.SizeFDiagCursor)
                cursor_changed = True
                break
        if self.rotation_handle.contains(event.pos() - self.rotation_handle.pos()):
            self.setCursor(Qt.OpenHandCursor)
            cursor_changed = True
        if not cursor_changed:
            self.setCursor(Qt.ArrowCursor)
        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):

        
        if self.parent_editor.cropping_mode:
            self.cropping = True
            self.crop_start_pos = event.pos()
            if self.crop_rect_item:
                self.scene().removeItem(self.crop_rect_item)
            self.crop_rect_item = QGraphicsRectItem(QRectF(self.mapToScene(self.crop_start_pos), 
                                                        self.mapToScene(self.crop_start_pos)))
            self.crop_rect_item.setPen(QPen(Qt.green, 2, Qt.DashLine))
            self.scene().addItem(self.crop_rect_item)
        else:
            self.parent_editor.set_selected_image(self)

            # Check for right-click to open context menu
            if event.button() == Qt.RightButton:
                print("Right-click detected on image item - showing context menu")  # Debug statement
                self.show_context_menu(event)
                return  # Exit to prevent further processing of the event

            # Handle rotation
            if self.rotation_handle and self.rotation_handle.contains(event.pos() - self.rotation_handle.pos()):
                self.rotating = True
                self.rotation_start_pos = event.scenePos()

            # Handle resizing
            else:
                for handle in self.handles:
                    if handle.contains(event.pos() - handle.pos()):
                        self.resizing = True
                        self.resize_handle = handle
                        break

        # Call the base class method at the end to ensure event propagation
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):

        if self.cropping and self.crop_rect_item:
            self.crop_rect_item.setRect(QRectF(self.mapToScene(self.crop_start_pos), 
                                               self.mapToScene(event.pos())).normalized())
        elif self.rotating:
            center = self.mapToScene(self.boundingRect().center())
            angle = math.degrees(math.atan2(event.scenePos().y() - center.y(),
                                            event.scenePos().x() - center.x()))
            start_angle = math.degrees(math.atan2(self.rotation_start_pos.y() - center.y(),
                                                  self.rotation_start_pos.x() - center.x()))
            delta_angle = angle - start_angle
            self.rotate_pixmap(delta_angle)
            self.rotation_start_pos = event.scenePos()
        elif self.resizing and self.resize_handle:
            delta = event.pos() - self.resize_handle.pos()
            new_width = int(max(1, self.current_pixmap.width() + delta.x()))
            new_height = int(max(1, self.current_pixmap.height() + delta.y()))

            scaled_pixmap = self.original_pixmap.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.current_pixmap = scaled_pixmap
            self.setPixmap(scaled_pixmap)
            self.update_handles_position()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.cropping and self.crop_rect_item:
            self.cropping = False
            crop_rect = self.crop_rect_item.rect().toRect()
            self.apply_crop(crop_rect)
            self.scene().removeItem(self.crop_rect_item)
            self.crop_rect_item = None
        elif self.rotating:
            self.rotating = False
        else:
            self.resizing = False
            self.resize_handle = None
        super().mouseReleaseEvent(event)
        




    def apply_crop(self, crop_rect):
        """Crop self.current_pixmap (foreground with or without replacement background) using the given crop_rect in scene coordinates."""
        
        if crop_rect.width() > 0 and crop_rect.height() > 0:
            # Map each corner of the crop_rect from scene to item coordinates
            top_left = self.mapFromScene(crop_rect.topLeft())
            bottom_right = self.mapFromScene(crop_rect.bottomRight())

            # Create a QRect using the mapped coordinates
            crop_rect_item_coords = QRectF(top_left, bottom_right).toRect()

            # Intersect the crop rectangle with the pixmap bounds to ensure valid cropping
            crop_rect_item_coords = crop_rect_item_coords.intersected(QRect(0, 0, self.current_pixmap.width(), self.current_pixmap.height()))

            # Apply the crop if the rectangle is valid and within the pixmap bounds
            if crop_rect_item_coords.isValid() and not crop_rect_item_coords.isEmpty():
                # Check if the background was replaced; if so, crop the entire combined image
                if hasattr(self, 'background_replaced') and self.background_replaced:
                    # Crop the combined foreground and replacement background
                    cropped_pixmap = self.current_pixmap.copy(crop_rect_item_coords)
                else:
                    # Otherwise, crop only the foreground
                    cropped_pixmap = self.current_pixmap.copy(crop_rect_item_coords)

                # Update current_pixmap and display the cropped version
                self.current_pixmap = cropped_pixmap
                self.setPixmap(cropped_pixmap)
                self.update_handles_position()

                # Store the cropping rectangle relative to the original image for later transformations
                self.crop_rect = crop_rect_item_coords
            else:
                print("Invalid or empty crop rectangle after intersection.")


                
    def reset_to_original(self):
        """Resets the current image to the original, unmodified image."""
        self.current_pixmap = self.original_pixmap
        self.setPixmap(self.original_pixmap)
        self.update_handles_position()

    def scale_pixmap(self, scale_factor):
        if not self.current_pixmap.isNull():
            new_width = int(self.current_pixmap.width() * scale_factor)
            new_height = int(self.current_pixmap.height() * scale_factor)
            scaled_pixmap = self.current_pixmap.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.current_pixmap = scaled_pixmap
            self.setPixmap(scaled_pixmap)
            self.update_handles_position()

    def apply_color_transform(self, color_model):
      
        # Use cropped region of the original image data if a crop rectangle is set, otherwise use full image
        if hasattr(self, 'crop_rect') and self.crop_rect.isValid() and not self.crop_rect.isEmpty():
            x, y, w, h = self.crop_rect.x(), self.crop_rect.y(), self.crop_rect.width(), self.crop_rect.height()
            image_data = self.original_image_data[y:y+h, x:x+w]  # Crop to the defined rectangle
        else:
            image_data = self.original_image_data.copy()  # Use full original image if no crop is set
        
        # Apply color model transformations on the selected image data
        if color_model == "RGB":
            transformed_image = image_data
        elif color_model == "HSV":
            transformed_image = cv2.cvtColor(image_data, cv2.COLOR_BGR2HSV)
        elif color_model == "GRAY":
            transformed_image = cv2.cvtColor(image_data, cv2.COLOR_BGR2GRAY)
            transformed_image = cv2.cvtColor(transformed_image, cv2.COLOR_GRAY2BGR)
        elif color_model == "YCrCb":
            transformed_image = cv2.cvtColor(image_data, cv2.COLOR_BGR2YCrCb)
        elif color_model == "HLS":
            transformed_image = cv2.cvtColor(image_data, cv2.COLOR_BGR2HLS)
        elif color_model == "CIE":
            transformed_image = cv2.cvtColor(image_data, cv2.COLOR_BGR2Lab)
        else:
            transformed_image = image_data

    # Check if there's a replacement background
        if getattr(self.parent_editor, 'background_replaced', False) and self.parent_editor.background_replaced:
            # Convert transformed foreground to a mask
            gray_fg = cv2.cvtColor(transformed_image, cv2.COLOR_BGR2GRAY)
            _, mask_fg = cv2.threshold(gray_fg, 1, 255, cv2.THRESH_BINARY)
            mask_bg = cv2.bitwise_not(mask_fg)

            # Load and resize the replacement background to match transformed foreground dimensions
            h, w = transformed_image.shape[:2]
            background = cv2.resize(self.parent_editor.replacement_background, (w, h))

            # Combine transformed foreground with the replacement background
            transformed_fg = cv2.bitwise_and(transformed_image, transformed_image, mask=mask_fg)
            background_with_hole = cv2.bitwise_and(background, background, mask=mask_bg)
            transformed_image = cv2.add(background_with_hole, transformed_fg)


        # Convert the transformed image back to QImage format
        transformed_image = cv2.cvtColor(transformed_image, cv2.COLOR_BGR2RGB)
        h, w = transformed_image.shape[:2]
        q_img = QImage(transformed_image.data, w, h, w * 3, QImage.Format_RGB888)
        transformed_pixmap = QPixmap.fromImage(q_img)
        
        # Resizing
        if self.current_pixmap.size() != self.original_pixmap.size():
            transformed_pixmap = transformed_pixmap.scaled(self.current_pixmap.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Update the current pixmap with the transformed image and apply rotation
        self.current_pixmap = transformed_pixmap
        self.setPixmap(transformed_pixmap)
        self.setRotation(self.rotation_angle)
        self.update_handles_position()




        