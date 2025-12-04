from PyQt5.QtWidgets import (QGraphicsScene, QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem,
                             QGraphicsLineItem, QMenu, QWidget, QGridLayout, QPushButton, QButtonGroup,
                             QGraphicsTextItem, QGraphicsItem , QToolButton, QGraphicsPathItem, QGraphicsPixmapItem)
from PyQt5.QtGui import QPen, QColor, QBrush, QPixmap, QIcon, QPolygonF, QPainter, QPainterPath, QCursor, QImage
from PyQt5.QtCore import Qt, QPointF, QLineF, QSize, QRectF
from ResizeSelectImage import ResizablePixmapItem

class CustomGraphicsScene(QGraphicsScene):
    def __init__(self, main_window, side_layout):
        super().__init__()
        self.main_window = main_window  # Store the main window reference
        self.side_layout = side_layout  # Use directly passed side_layout
        self.drawing_shape = None
        self.start_pos = None
        self.shape_mode = None  # Tracks selected shape mode
        self.init_shape_buttons()
        self.drawing = False
        self.brush_color = QColor("#000000")  # Default color for freehand
        self.last_point = QPointF()
        self.canvas = None  # Initialize canvas as None
        self.canvas_rect = None  # Track the new canvas rectangle
        
    def get_pixel_color(self, x, y):
        """Retrieve the color of the pixel at (x, y) in the scene."""
        for item in self.items():
            if isinstance(item, QGraphicsPixmapItem):
                item_pos = item.mapFromScene(x, y)
                if item.boundingRect().contains(item_pos):
                    pixmap = item.pixmap()
                    img = pixmap.toImage()
                    return img.pixelColor(int(item_pos.x()), int(item_pos.y()))
        return QColor(Qt.white)  # Default to white if no pixel found

    def flood_fill(self, x, y, target_color, fill_color):
        """Flood-fill starting from (x, y) in the scene."""
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            current_color = self.get_pixel_color(cx, cy)
            if current_color == target_color:
                self.set_pixel_color(cx, cy, fill_color)
                stack.extend([(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)])

    def set_pixel_color(self, x, y, color):
        """Set the color of a pixel at (x, y) in the scene."""
        for item in self.items():
            if isinstance(item, QGraphicsPixmapItem):
                item_pos = item.mapFromScene(x, y)
                if item.boundingRect().contains(item_pos):
                    pixmap = item.pixmap()
                    img = pixmap.toImage()
                    painter = QPainter(img)
                    painter.setPen(color)
                    painter.drawPoint(int(item_pos.x()), int(item_pos.y()))
                    painter.end()
                    item.setPixmap(QPixmap.fromImage(img))
                    break


    def create_new_canvas(self, width, height):
        """Initialize a new canvas as a QPixmap and display it in the scene."""
        self.clear()  # Clear the scene to avoid old references
        self.canvas = QPixmap(width, height)
        self.canvas.fill(Qt.white)
        self.canvas_item = self.addPixmap(self.canvas)  # Display canvas in the scene

        
        


    def set_shape_mode(self, shape):
        """Set the shape mode to specify which shape to draw."""
        self.shape_mode = shape
        print(f"Shape mode set to: {shape}")
        
    def init_shape_buttons(self):
        self.shape_panel = QWidget()
        self.shape_layout = QGridLayout(self.shape_panel)
        self.button_group = QButtonGroup(self.shape_panel)
        self.button_group.setExclusive(True)  # Only one button can be checked at a time

  # Create tool buttons with icons, tooltips, and checkable functionality
        self.rectangle_button = QToolButton()
        self.rectangle_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\squareIcon.png"))
        self.rectangle_button.setIconSize(QSize(24, 24))
        self.rectangle_button.setToolTip("Draw Rectangle")
        self.rectangle_button.setCheckable(True)
        self.rectangle_button.clicked.connect(self.toggle_rectangle_mode)
        self.shape_layout.addWidget(self.rectangle_button, 0, 0)

        self.circle_button = QToolButton()
        self.circle_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\circleIcon.png"))
        self.circle_button.setIconSize(QSize(24, 24))
        self.circle_button.setToolTip("Draw Circle")
        self.circle_button.setCheckable(True)
        self.circle_button.clicked.connect(self.toggle_circle_mode)
        self.shape_layout.addWidget(self.circle_button, 0, 1)

        self.triangle_button = QToolButton()
        self.triangle_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\triangleIcon.png"))
        self.triangle_button.setIconSize(QSize(24, 24))
        self.triangle_button.setToolTip("Draw Triangle")
        self.triangle_button.setCheckable(True)
        self.triangle_button.clicked.connect(self.toggle_triangle_mode)
        self.shape_layout.addWidget(self.triangle_button, 0, 2)

        self.line_button = QToolButton()
        self.line_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\lineIcon.png"))
        self.line_button.setIconSize(QSize(24, 24))
        self.line_button.setToolTip("Draw Line")
        self.line_button.setCheckable(True)
        self.line_button.clicked.connect(self.toggle_line_mode)
        self.shape_layout.addWidget(self.line_button, 1, 0)

        self.arrow_button = QToolButton()
        self.arrow_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\arrowIcon.png"))
        self.arrow_button.setIconSize(QSize(24, 24))
        self.arrow_button.setToolTip("Draw Arrow")
        self.arrow_button.setCheckable(True)
        self.arrow_button.clicked.connect(self.toggle_arrow_mode)
        self.shape_layout.addWidget(self.arrow_button, 1, 1)

        self.text_button = QToolButton()
        self.text_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\textIcon.png"))
        self.text_button.setIconSize(QSize(24, 24))
        self.text_button.setToolTip("Add Text")
        self.text_button.setCheckable(True)
        self.text_button.clicked.connect(self.toggle_text_mode)
        self.shape_layout.addWidget(self.text_button, 1, 2)

        # Freehand button
        self.freehand_button = QToolButton()
        self.freehand_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\drawIcon.png"))
        self.freehand_button.setIconSize(QSize(24, 24))
        self.freehand_button.setToolTip("Freehand Drawing")
        self.freehand_button.setCheckable(True)
        self.freehand_button.setEnabled(False)
        self.freehand_button.clicked.connect(self.toggle_freehand_mode)
        self.shape_layout.addWidget(self.freehand_button, 2, 0)


        self.side_layout.addWidget(self.shape_panel)
        
         # Freehand button
        self.freehand_button = QPushButton()
        self.freehand_button.setIcon(QIcon(r"D:\fdip2024\projectfdip\projectvenv12\drawIcon.png"))
        #reference for icon as taken from third party individual<a href="https://www.freepik.com/search">Icon by Hasymi</a>
        self.freehand_button.setIconSize(QSize(24, 24))
        self.freehand_button.setCheckable(True)
        self.freehand_button.setEnabled(False)  # Initially disabled until new canvas is created
        self.freehand_button.clicked.connect(self.toggle_freehand_mode)
        self.shape_layout.addWidget(self.freehand_button, 2, 0)

        self.side_layout.addWidget(self.shape_panel)

    def toggle_freehand_mode(self):
        """Toggle Freehand mode on or off."""
        if self.freehand_button.isChecked():
            self.set_shape_mode("Freehand")
            # Uncheck other shape buttons
            for button in [self.rectangle_button, self.circle_button, self.triangle_button,
                           self.line_button, self.arrow_button, self.text_button]:
                button.setChecked(False)
        else:
            self.set_shape_mode(None)
        
        
    def toggle_rectangle_mode(self):
        """Toggle Rectangle mode on or off."""
        if self.rectangle_button.isChecked():
            self.set_shape_mode("Rectangle")
            # Uncheck other shape buttons to enforce single selection
            self.circle_button.setChecked(False)
            self.triangle_button.setChecked(False)
            self.line_button.setChecked(False)
            self.arrow_button.setChecked(False)
            self.text_button.setChecked(False)

        else:
            self.set_shape_mode(None)

    def toggle_circle_mode(self):
        """Toggle Circle mode on or off."""
        if self.circle_button.isChecked():
            self.set_shape_mode("Circle")
            self.rectangle_button.setChecked(False)
            self.triangle_button.setChecked(False)
            self.line_button.setChecked(False)
            self.arrow_button.setChecked(False)
            self.text_button.setChecked(False)

        else:
            self.set_shape_mode(None)

    def toggle_triangle_mode(self):
        """Toggle Triangle mode on or off."""
        if self.triangle_button.isChecked():
            self.set_shape_mode("Triangle")
            self.rectangle_button.setChecked(False)
            self.circle_button.setChecked(False)
            self.line_button.setChecked(False)
            self.arrow_button.setChecked(False)
            self.text_button.setChecked(False)
        else:
            self.set_shape_mode(None)

    def toggle_line_mode(self):
        """Toggle Line mode on or off."""
        if self.line_button.isChecked():
            self.set_shape_mode("Line")
            self.rectangle_button.setChecked(False)
            self.circle_button.setChecked(False)
            self.triangle_button.setChecked(False)
            self.arrow_button.setChecked(False)
            self.text_button.setChecked(False)

        else:
            self.set_shape_mode(None)

    def toggle_arrow_mode(self):
        """Toggle Arrow mode on or off."""
        if self.arrow_button.isChecked():
            self.set_shape_mode("Arrow")
            self.rectangle_button.setChecked(False)
            self.circle_button.setChecked(False)
            self.triangle_button.setChecked(False)
            self.line_button.setChecked(False)
            self.text_button.setChecked(False)

        else:
            self.set_shape_mode(None)
            
    def toggle_text_mode(self):
        """Toggle Text Box mode on or off."""
        if self.text_button.isChecked():
            self.set_shape_mode("TextBox")
            self.rectangle_button.setChecked(False)
            self.circle_button.setChecked(False)
            self.triangle_button.setChecked(False)
            self.line_button.setChecked(False)
            self.arrow_button.setChecked(False)

        else:
            self.set_shape_mode(None)
            
    def set_brush_color(self, color):
        """Set the color for freehand drawing."""
        self.brush_color = QColor(color)
        

    def contextMenuEvent(self, event):
        """Handle right-click events to show context menus conditionally."""
        item = self.itemAt(event.scenePos(), self.views()[0].transform())
        
        # Show specific context menus based on item type
        if isinstance(item, ResizablePixmapItem):
            return  # Let ResizablePixmapItem handle its own context menu
        elif isinstance(item, (QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem, QGraphicsLineItem)):
            menu = QMenu()
            delete_action = menu.addAction("Delete Shape")
            bring_front_action = menu.addAction("Bring to Front")
            send_back_action = menu.addAction("Send to Back")
            action = menu.exec_(event.screenPos())
            if action == delete_action:
                print("Deleting shape")  # Debug statement
                self.removeItem(item)
            elif action == bring_front_action:
                self.bring_to_front(item)
            elif action == send_back_action:
                self.send_to_back(item)
        
    def bring_to_front(self, item):
        """Set the Z-value of the item to the highest value in the scene."""
        max_z = max(i.zValue() for i in self.items())
        item.setZValue(max_z + 1)  # Increase Z-value to bring to front

    def send_to_back(self, item):
        """Set the Z-value of the item to the lowest value in the scene."""
        min_z = min(i.zValue() for i in self.items())
        item.setZValue(min_z - 1)  # Decrease Z-value to send to back
        
    def handle_image_fill(self, event, item):
        """Handle flood-fill for QGraphicsPixmapItem (image)."""
        item_pos = item.mapFromScene(event.scenePos())
        if not item.boundingRect().contains(item_pos):
            print("Click outside image bounds.")
            return

        pixmap = item.pixmap()
        img = pixmap.toImage().convertToFormat(QImage.Format_ARGB32)  # Ensure writable format
        color = self.main_window.pixel_tool.fill_color

        # Perform flood-fill starting at the clicked pixel
        target_color = img.pixelColor(int(item_pos.x()), int(item_pos.y()))
        if target_color != color:  # Avoid unnecessary fill
            self.flood_fill_image(img, int(item_pos.x()), int(item_pos.y()), target_color, color)

        # Update the pixmap with the modified image
        item.setPixmap(QPixmap.fromImage(img))
        print(f"Image region filled with color: {color.name()}")

    def change_single_pixel(self, event, item):
        """Change a single pixel at the clicked position."""
        item_pos = item.mapFromScene(event.scenePos())
        if not item.boundingRect().contains(item_pos):
            print("Click outside image bounds.")
            return

        pixmap = item.pixmap()
        img = pixmap.toImage().convertToFormat(QImage.Format_ARGB32)  # Ensure writable format
        color = self.main_window.pixel_tool.fill_color

        # Modify the clicked pixel
        img.setPixelColor(int(item_pos.x()), int(item_pos.y()), color)

        # Update the pixmap with the modified image
        item.setPixmap(QPixmap.fromImage(img))
        print(f"Single pixel at ({int(item_pos.x())}, {int(item_pos.y())}) updated with color: {color.name()}")

    def flood_fill_image(self, img, x, y, target_color, fill_color):
        """Perform flood-fill on the QImage starting at (x, y)."""
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if not (0 <= cx < img.width() and 0 <= cy < img.height()):
                continue  # Skip out-of-bounds pixels
            current_color = img.pixelColor(cx, cy)
            if current_color == target_color:
                img.setPixelColor(cx, cy, fill_color)
                stack.extend([(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)])


    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            super().mousePressEvent(event)
            return

        if self.main_window.pixel_tool and not self.shape_mode == "Freehand":
            print("Pixel tool active, shape drawing paused.")
            item = self.itemAt(event.scenePos(), self.views()[0].transform())
            if isinstance(item, QGraphicsPixmapItem):
                if self.main_window.pixel_tool.single_pixel_mode:
                    self.change_single_pixel(event, item)
                else:
                    self.handle_image_fill(event, item)
                return
            
            
                
        """Start drawing for freehand mode if enabled and canvas is set."""
        if self.main_window.new_canvas_created and self.shape_mode == "Freehand" and event.button() == Qt.LeftButton:
            self.drawing = True
            self.last_point = event.scenePos()
            
            # Initialize the path and graphics path item for freehand drawing
            self.path = QPainterPath(self.last_point)  # Start the path at the initial point
            self.current_path_item = QGraphicsPathItem()  # Create a QGraphicsPathItem
            self.current_path_item.setPath(self.path)
            
            # Set pen for freehand drawing to match brush color and style
            pen = QPen(self.brush_color, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            self.current_path_item.setPen(pen)
            
            # Make the path item selectable, movable, and resizable
            self.current_path_item.setFlags(
                QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemSendsGeometryChanges
            )

            # Add the path item to the scene
            self.addItem(self.current_path_item)
            
            return
        
        """Start drawing a shape or adding a text box based on the current shape mode."""
        item_clicked = self.itemAt(event.scenePos(), self.views()[0].transform())
        
        # Debug statement to confirm the shape mode
        print(f"Current shape mode: {self.shape_mode}")

        # Handle TextBox creation exclusively
        if self.shape_mode == "TextBox" and not item_clicked:
            print("TextBox mode activated. Creating text box...")  # Debug statement

            # Create and configure QGraphicsTextItem
            text_item = QGraphicsTextItem("Enter text here")
            text_item.setPos(event.scenePos())
            text_item.setTextInteractionFlags(Qt.TextEditorInteraction)  # Enable in-place editing
            text_item.setFlag(QGraphicsItem.ItemIsMovable)
            text_item.setFlag(QGraphicsItem.ItemIsSelectable)

            # Set initial styling for text
            font = text_item.font()
            font.setPointSize(12)  # Set default font size
            text_item.setFont(font)
            
            self.addItem(text_item)  # Add text item to the scene
            text_item.setFocus()  # Set focus to enable immediate editing

            print("Text box created and added to the scene.")  # Debug statement
            return  # Exit immediately after adding the text box to avoid creating any shape

        # Shape drawing logic (only runs if not in TextBox mode)
        if self.shape_mode and not item_clicked:
            print("Entering shape creation mode.")  # Debug statement
            self.start_pos = event.scenePos()
            
            # Determine which shape to draw based on the current mode
            if self.shape_mode == "Rectangle":
                self.drawing_shape = QGraphicsRectItem(QRectF(self.start_pos, self.start_pos))
            elif self.shape_mode == "Circle":
                self.drawing_shape = QGraphicsEllipseItem(QRectF(self.start_pos, self.start_pos))
            elif self.shape_mode == "Triangle":
                self.drawing_shape = QGraphicsPolygonItem()
                triangle = QPolygonF([
                    self.start_pos,
                    self.start_pos + QPointF(50, 0),  # Base of the triangle
                    self.start_pos + QPointF(25, 50)  # Tip of the triangle
                ])
                self.drawing_shape.setPolygon(triangle)
            elif self.shape_mode == "Line":
                self.drawing_shape = QGraphicsLineItem(QLineF(self.start_pos, self.start_pos))
            elif self.shape_mode == "Arrow":
                self.drawing_shape = QGraphicsPolygonItem()
                arrow = QPolygonF([
                    self.start_pos,
                    self.start_pos + QPointF(30, -10),  # Arrowhead left
                    self.start_pos + QPointF(30, -5),   # Narrow part of the shaft
                    self.start_pos + QPointF(60, 0),    # Tip of the arrowhead
                    self.start_pos + QPointF(30, 5),    # Narrow part of the shaft
                    self.start_pos + QPointF(30, 10),   # Arrowhead right
                    self.start_pos
                ])
                self.drawing_shape.setPolygon(arrow)
            
            # Set style (pen and brush) for the shapes, if a shape is created
            if self.drawing_shape:
                print("Applying style to the shape.")  # Debug statement
                shape_style_panel = self.main_window.shape_style_panel
                border_color = shape_style_panel.border_color or QColor("black")
                fill_color = shape_style_panel.fill_color or QColor("transparent")
                line_thickness = shape_style_panel.line_thickness_spinbox.value()
                fill_enabled = shape_style_panel.fill_checkbox.isChecked()

                pen = QPen(border_color, max(1, line_thickness))
                self.drawing_shape.setPen(pen)
                
                # Only apply brush for shapes that support it
                if isinstance(self.drawing_shape, (QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem)):
                    if fill_enabled:
                        self.drawing_shape.setBrush(QBrush(fill_color))
                    else:
                        self.drawing_shape.setBrush(Qt.NoBrush)
                
                # Add the shape to the scene
                self.addItem(self.drawing_shape)
                print("Shape created and added to the scene.")  # Debug statement
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Draw on the canvas while the mouse is moving in freehand mode."""
        if self.drawing and self.shape_mode == "Freehand" and (event.buttons() & Qt.LeftButton):
            if self.path:  # Only proceed if canvas is properly initialized
              
                self.last_point = event.scenePos()
                self.path.lineTo(event.scenePos())
                self.current_path_item.setPath(self.path)

                # Update view periodically or at the end for better performance
    
                self.last_point = event.scenePos()
            return

        """Resize the shape as the mouse moves if a shape is being drawn."""
        if self.drawing_shape and self.start_pos:
            current_pos = event.scenePos()
            if self.shape_mode == "Rectangle":
                rect = QRectF(self.start_pos, current_pos).normalized()
                self.drawing_shape.setRect(rect)
            elif self.shape_mode == "Circle":
                rect = QRectF(self.start_pos, current_pos).normalized()
                diameter = min(rect.width(), rect.height())
                rect.setWidth(diameter)
                rect.setHeight(diameter)
                self.drawing_shape.setRect(rect)
            elif self.shape_mode == "Triangle":
                triangle = QPolygonF([
                    self.start_pos,
                    current_pos,
                    QPointF((self.start_pos.x() + current_pos.x()) / 2, self.start_pos.y() - abs(current_pos.y() - self.start_pos.y()))
                ])
                self.drawing_shape.setPolygon(triangle)
            elif self.shape_mode == "Line":
                line = QLineF(self.start_pos, current_pos)
                self.drawing_shape.setLine(line)
            elif self.shape_mode == "Arrow":
                arrow_length = (current_pos - self.start_pos).manhattanLength() / 60
                arrow = QPolygonF([
                    self.start_pos,
                    self.start_pos + QPointF(30 * arrow_length, -10 * arrow_length),
                    self.start_pos + QPointF(30 * arrow_length, -5 * arrow_length),
                    self.start_pos + QPointF(60 * arrow_length, 0),
                    self.start_pos + QPointF(30 * arrow_length, 5 * arrow_length),
                    self.start_pos + QPointF(30 * arrow_length, 10 * arrow_length),
                    self.start_pos
                ])
                self.drawing_shape.setPolygon(arrow)
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Finish the drawing when the mouse is released."""
        if event.button() == Qt.LeftButton and self.shape_mode == "Freehand":
            self.drawing = False
            self.current_path_item = None 
            self.path = None  # Reset self.path to None to avoid reuse

            # Safely update the scene to show the final stroke
            if self.canvas and self.canvas_item:
                self.canvas_item.setPixmap(self.canvas)  # Update the pixmap in the scene
            self.update()
            return
        """Finalize the shape when the mouse is released."""
        if self.drawing_shape:
            self.drawing_shape.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemSendsGeometryChanges)
            print("Shape drawing finalized.")
            self.drawing_shape = None
            self.start_pos = None
        else:
            super().mouseReleaseEvent(event)