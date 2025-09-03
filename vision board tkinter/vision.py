import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from PIL import Image, ImageTk, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
import json
import base64
import io
from datetime import datetime

class VisionBoardApp:

    #################################################### Initialization and UI Setup ####################################################
    def __init__(self, root):
        self.root = root
        self.root.title("Vision Board Creator")
        self.root.geometry("1400x800")
        
        # Canvas settings
        self.canvas_width = 1000
        self.canvas_height = 600
        self.board_bg_color = "white"
        
        # Image tracking
        self.images = []  # List of image objects with their properties
        self.selected_image = None
        self.drag_data = {"x": 0, "y": 0}
        self.selection_outline = None  # For showing selection
        
        # Text tracking
        self.texts = []  # List of text objects
        self.selected_text = None
        self.text_editing_mode = False
        
        self.setup_ui()
        self.create_canvas()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left panel for controls
        self.control_panel = ttk.Frame(main_frame, width=300)
        self.control_panel.pack(side="left", fill="y", padx=(0, 10))
        self.control_panel.pack_propagate(False)
        
        # Right panel for canvas
        self.canvas_frame = ttk.Frame(main_frame)
        self.canvas_frame.pack(side="right", fill="both", expand=True)
        
        self.create_controls()
        
##################################################### Control Panel Creation ####################################################

    def create_controls(self):
        # Title
        title_label = ttk.Label(self.control_panel, text="Vision Board Creator", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Image Controls
        img_frame = ttk.LabelFrame(self.control_panel, text="Image Tools", padding=10)
        img_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(img_frame, text="Add Image", command=self.add_image).pack(fill="x", pady=2)
        ttk.Button(img_frame, text="Crop Selected Image", command=self.crop_image).pack(fill="x", pady=2)
        ttk.Button(img_frame, text="Delete Selected Image", command=self.delete_selected_image).pack(fill="x", pady=2)
        
        # Size controls
        size_frame = ttk.Frame(img_frame)
        size_frame.pack(fill="x", pady=5)
        
        ttk.Label(size_frame, text="Size:").pack(side="left")
        self.size_scale = ttk.Scale(size_frame, from_=0.1, to=2.0, orient="horizontal",
                                   command=self.resize_selected)
        self.size_scale.set(1.0)
        self.size_scale.pack(side="right", fill="x", expand=True)
        
        # Rotation controls
        rotation_frame = ttk.Frame(img_frame)
        rotation_frame.pack(fill="x", pady=5)
        
        ttk.Label(rotation_frame, text="Rotate:").pack(side="left")
        self.rotation_scale = ttk.Scale(rotation_frame, from_=0, to=360, orient="horizontal",
                                       command=self.rotate_selected)
        self.rotation_scale.pack(side="right", fill="x", expand=True)
        
        # Opacity controls
        opacity_frame = ttk.Frame(img_frame)
        opacity_frame.pack(fill="x", pady=5)
        
        ttk.Label(opacity_frame, text="Opacity:").pack(side="left")
        self.opacity_scale = ttk.Scale(opacity_frame, from_=0.1, to=1.0, orient="horizontal",
                                      command=self.change_opacity)
        self.opacity_scale.set(1.0)
        self.opacity_scale.pack(side="right", fill="x", expand=True)
        
        # Text Controls
        text_frame = ttk.LabelFrame(self.control_panel, text="Text Tools", padding=10)
        text_frame.pack(fill="x", pady=(0, 10))
        
        self.text_entry = ttk.Entry(text_frame)
        self.text_entry.pack(fill="x", pady=2)
        self.text_entry.insert(0, "Enter text...")
        self.text_entry.bind("<FocusIn>", self.clear_placeholder)
        self.text_entry.bind("<FocusOut>", self.restore_placeholder)
        self.text_entry.bind("<Return>", self.add_or_update_text)
        self.placeholder_active = True
        
        button_frame = ttk.Frame(text_frame)
        button_frame.pack(fill="x", pady=2)
        
        ttk.Button(button_frame, text="Add Text", command=self.add_text).pack(side="left", padx=(0, 5))
        ttk.Button(button_frame, text="Update Selected", command=self.update_selected_text).pack(side="left")
        
        ttk.Button(text_frame, text="Delete Selected Text", command=self.delete_selected_text).pack(fill="x", pady=2)
        
        # Font size
        font_frame = ttk.Frame(text_frame)
        font_frame.pack(fill="x", pady=5)
        
        ttk.Label(font_frame, text="Font Size:").pack(side="left")
        self.font_size_var = tk.StringVar(value="24")
        font_spin = ttk.Spinbox(font_frame, from_=12, to=72, textvariable=self.font_size_var, width=10)
        font_spin.pack(side="right")
        
        # Text color
        ttk.Button(text_frame, text="Text Color", command=self.choose_text_color).pack(fill="x", pady=2)
        self.text_color = "#000000"
        
        # Board Controls
        board_frame = ttk.LabelFrame(self.control_panel, text="Board Settings", padding=10)
        board_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(board_frame, text="Background Color", command=self.change_bg_color).pack(fill="x", pady=2)
        ttk.Button(board_frame, text="Clear All", command=self.clear_board).pack(fill="x", pady=2)
        
        # File Operations
        file_frame = ttk.LabelFrame(self.control_panel, text="Export & Save", padding=10)
        file_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(file_frame, text="Export as Image", command=self.export_png).pack(fill="x", pady=2)
        ttk.Button(file_frame, text="Save Project", command=self.save_board).pack(fill="x", pady=2)
        ttk.Button(file_frame, text="Load Project", command=self.load_board).pack(fill="x", pady=2)
        
        # Layer Controls
        layer_frame = ttk.LabelFrame(self.control_panel, text="Layers", padding=10)
        layer_frame.pack(fill="x", expand=True)
        
        ttk.Button(layer_frame, text="Bring Forward", command=self.bring_forward).pack(fill="x", pady=2)
        ttk.Button(layer_frame, text="Send Backward", command=self.send_backward).pack(fill="x", pady=2)
        
    def create_canvas(self):
        # Canvas with scrollbars
        canvas_container = ttk.Frame(self.canvas_frame)
        canvas_container.pack(fill="both", expand=True)
        
        self.canvas = tk.Canvas(canvas_container, width=self.canvas_width, height=self.canvas_height,
                               bg=self.board_bg_color, scrollregion=(0, 0, 1200, 800))
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_container, orient="horizontal", command=self.canvas.xview)
        
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars and canvas
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        # Bind events
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_drag_release)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Leave>", self.on_mouse_leave)
        
######################################################### Image and Text Management ####################################################

    def clear_placeholder(self, event):
        if self.placeholder_active:
            self.text_entry.delete(0, tk.END)
            self.placeholder_active = False
    
    def restore_placeholder(self, event):
        if not self.text_entry.get().strip():
            self.text_entry.insert(0, "Enter text...")
            self.placeholder_active = True
    
    def on_mouse_move(self, event):
        # Change cursor when hovering over images
        item = self.canvas.find_closest(event.x, event.y)[0]
        
        # Check if hovering over an image
        for img_data in self.images:
            if img_data['canvas_id'] == item:
                self.canvas.configure(cursor="hand2")
                return
        
        # Check if hovering over text
        for text_data in self.texts:
            if text_data['canvas_id'] == item:
                self.canvas.configure(cursor="hand2")
                return
        
        # Default cursor
        self.canvas.configure(cursor="")
    
    def on_mouse_leave(self, event):
        self.canvas.configure(cursor="")
    
    def show_selection_outline(self, item_data, item_type):
        # Remove existing outline
        if self.selection_outline:
            self.canvas.delete(self.selection_outline)
        
        if item_type == "image":
            # Get image bounds
            bbox = self.canvas.bbox(item_data['canvas_id'])
            if bbox:
                self.selection_outline = self.canvas.create_rectangle(
                    bbox[0]-2, bbox[1]-2, bbox[2]+2, bbox[3]+2,
                    outline="blue", width=2, tags="selection"
                )
        elif item_type == "text":
            # Get text bounds
            bbox = self.canvas.bbox(item_data['canvas_id'])
            if bbox:
                self.selection_outline = self.canvas.create_rectangle(
                    bbox[0]-2, bbox[1]-2, bbox[2]+2, bbox[3]+2,
                    outline="green", width=2, tags="selection"
                )
    
    def clear_selection(self):
        if self.selection_outline:
            self.canvas.delete(self.selection_outline)
            self.selection_outline = None
        self.selected_image = None
        self.selected_text = None
    
    ########################################################### Image and Text Addition ####################################################
    def add_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff")]
        )
        
        if file_path:
            try:
                # Load and resize image if too large
                pil_image = Image.open(file_path)
                
                # Resize if image is too large
                max_size = 300
                if pil_image.width > max_size or pil_image.height > max_size:
                    pil_image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(pil_image)
                
                # Place image on canvas
                x, y = 100 + len(self.images) * 20, 100 + len(self.images) * 20
                canvas_id = self.canvas.create_image(x, y, anchor="nw", image=photo)
                
                # Store image data
                image_data = {
                    'canvas_id': canvas_id,
                    'photo': photo,
                    'pil_image': pil_image.copy(),
                    'original_image': pil_image.copy(),
                    'x': x,
                    'y': y,
                    'scale': 1.0,
                    'rotation': 0,
                    'opacity': 1.0
                }
                
                self.images.append(image_data)
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not load image: {str(e)}")

#################################################### Text Management ####################################################
    
    def add_text(self):
        text = self.text_entry.get().strip()
        if not text or text == "Enter text..." or self.placeholder_active:
            messagebox.showwarning("Warning", "Please enter some text")
            return
        
        try:
            # Create text on canvas
            x, y = 150 + len(self.texts) * 20, 150 + len(self.texts) * 20
            font_size = int(self.font_size_var.get())
            
            canvas_id = self.canvas.create_text(x, y, anchor="nw", text=text,
                                              fill=self.text_color, font=("Arial", font_size))
            
            # Store text data
            text_data = {
                'canvas_id': canvas_id,
                'text': text,
                'x': x,
                'y': y,
                'color': self.text_color,
                'font_size': font_size
            }
            
            self.texts.append(text_data)
            self.text_entry.delete(0, tk.END)
            self.text_entry.insert(0, "Enter text...")
            self.placeholder_active = True
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not add text: {str(e)}")
    
    def add_or_update_text(self, event):
        """Called when Enter is pressed in text entry"""
        if self.selected_text:
            self.update_selected_text()
        else:
            self.add_text()
    
    def populate_text_for_editing(self):
        """Fill the text entry with selected text for editing"""
        if self.selected_text:
            self.text_entry.delete(0, tk.END)
            self.text_entry.insert(0, self.selected_text['text'])
            self.placeholder_active = False
            self.text_editing_mode = True
    
    def update_selected_text(self):
        """Update the selected text with new content"""
        if not self.selected_text:
            messagebox.showinfo("Info", "Please select a text element first")
            return
        
        new_text = self.text_entry.get().strip()
        if not new_text or new_text == "Enter text...":
            messagebox.showwarning("Warning", "Please enter some text")
            return
        
        try:
            # Update the text
            self.canvas.itemconfig(self.selected_text['canvas_id'], text=new_text)
            self.selected_text['text'] = new_text
            
            # Update selection outline
            self.show_selection_outline(self.selected_text, "text")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not update text: {str(e)}")

######################################################### Image Cropping Tool ########################################################
    
    def crop_image(self):
        """Interactive crop tool for selected image"""
        if not self.selected_image:
            messagebox.showinfo("Info", "Please select an image first")
            return
        
        # Create crop window
        crop_window = tk.Toplevel(self.root)
        crop_window.title("Crop Image")
        crop_window.geometry("800x600")
        
        # Get the original image
        original_img = self.selected_image['original_image']
        
        # Scale image to fit preview (maintain aspect ratio)
        display_width = 600
        display_height = 400
        img_ratio = original_img.width / original_img.height
        
        if img_ratio > display_width / display_height:
            preview_width = display_width
            preview_height = int(display_width / img_ratio)
        else:
            preview_height = display_height
            preview_width = int(display_height * img_ratio)
        
        # Create preview image
        preview_img = original_img.resize((preview_width, preview_height), Image.Resampling.LANCZOS)
        preview_photo = ImageTk.PhotoImage(preview_img)
        
        # Instructions
        ttk.Label(crop_window, text="Click and drag to select crop area", font=("Arial", 12)).pack(pady=5)
        
        # Create canvas for crop selection
        crop_canvas = tk.Canvas(crop_window, width=preview_width, height=preview_height, bg='white')
        crop_canvas.pack(pady=10)
        
        # Display image on canvas
        crop_canvas.create_image(0, 0, anchor='nw', image=preview_photo)
        
        # Crop selection variables
        crop_start_x = crop_start_y = 0
        crop_rect = None
        
        def start_crop(event):
            nonlocal crop_start_x, crop_start_y, crop_rect
            crop_start_x, crop_start_y = event.x, event.y
            if crop_rect:
                crop_canvas.delete(crop_rect)
        
        def update_crop(event):
            nonlocal crop_rect
            if crop_rect:
                crop_canvas.delete(crop_rect)
            crop_rect = crop_canvas.create_rectangle(
                crop_start_x, crop_start_y, event.x, event.y,
                outline='red', width=2, dash=(5, 5)
            )
        
        def apply_crop():
            nonlocal crop_rect
            if not crop_rect:
                messagebox.showwarning("Warning", "Please select an area to crop")
                return
            
            # Get crop coordinates
            coords = crop_canvas.coords(crop_rect)
            x1, y1, x2, y2 = coords
            
            # Ensure proper ordering
            x1, x2 = min(x1, x2), max(x1, x2)
            y1, y2 = min(y1, y2), max(y1, y2)
            
            # Convert preview coordinates to original image coordinates
            scale_x = original_img.width / preview_width
            scale_y = original_img.height / preview_height
            
            orig_x1 = int(x1 * scale_x)
            orig_y1 = int(y1 * scale_y)
            orig_x2 = int(x2 * scale_x)
            orig_y2 = int(y2 * scale_y)
            
            # Ensure coordinates are within bounds
            orig_x1 = max(0, min(orig_x1, original_img.width))
            orig_y1 = max(0, min(orig_y1, original_img.height))
            orig_x2 = max(0, min(orig_x2, original_img.width))
            orig_y2 = max(0, min(orig_y2, original_img.height))
            
            # Check if crop area is valid
            if orig_x2 - orig_x1 < 10 or orig_y2 - orig_y1 < 10:
                messagebox.showwarning("Warning", "Crop area is too small")
                return
            
            # Crop the image
            try:
                cropped = original_img.crop((orig_x1, orig_y1, orig_x2, orig_y2))
                self.selected_image['original_image'] = cropped
                
                # Reset scale and reapply transformations
                self.selected_image['scale'] = 1.0
                self.size_scale.set(1.0)
                self.resize_selected(1.0)
                
                crop_window.destroy()
                messagebox.showinfo("Success", "Image cropped successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not crop image: {str(e)}")
        
        # Bind mouse events
        crop_canvas.bind("<Button-1>", start_crop)
        crop_canvas.bind("<B1-Motion>", update_crop)
        
        # Buttons
        button_frame = ttk.Frame(crop_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Apply Crop", command=apply_crop).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=crop_window.destroy).pack(side='left', padx=5)
        
        # Keep reference to prevent garbage collection
        crop_window.preview_photo = preview_photo
    
###################################################### Image and Text Interaction ########################################################

    def on_canvas_click(self, event):
        # Find clicked item
        clicked_item = self.canvas.find_closest(event.x, event.y)[0]
        
        # Clear previous selection
        self.clear_selection()
        
        # Check if it's an image (only for image selection)
        for img_data in self.images:
            if img_data['canvas_id'] == clicked_item:
                self.selected_image = img_data
                self.show_selection_outline(img_data, "image")
                self.update_controls_for_selection()
                break
        
        # Check if it's text (separate from images)
        if not self.selected_image:  # Only select text if no image was selected
            for text_data in self.texts:
                if text_data['canvas_id'] == clicked_item:
                    self.selected_text = text_data
                    self.show_selection_outline(text_data, "text")
                    self.populate_text_for_editing()
                    break
        
        # Store drag start position
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
    
    def on_drag(self, event):
        if self.selected_image:
            # Calculate movement
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            
            # Move the image
            self.canvas.move(self.selected_image['canvas_id'], dx, dy)
            
            # Update stored position
            self.selected_image['x'] += dx
            self.selected_image['y'] += dy
            
            # Update drag position
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y
            
            # Update selection outline
            self.show_selection_outline(self.selected_image, "image")
        
        elif self.selected_text:
            # Calculate movement
            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]
            
            # Move the text
            self.canvas.move(self.selected_text['canvas_id'], dx, dy)
            
            # Update stored position
            self.selected_text['x'] += dx
            self.selected_text['y'] += dy
            
            # Update drag position
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y
            
            # Update selection outline
            self.show_selection_outline(self.selected_text, "text")
    
    def on_drag_release(self, event):
        pass

    #################################################### Image Transformation Controls ########################################################
    
    def update_controls_for_selection(self):
        if self.selected_image:
            # Update sliders to match selected image
            self.size_scale.set(self.selected_image['scale'])
            self.rotation_scale.set(self.selected_image['rotation'])
            self.opacity_scale.set(self.selected_image['opacity'])
    
    def resize_selected(self, value):
        if not self.selected_image:
            return
        
        try:
            scale = float(value)
            self.selected_image['scale'] = scale
            
            # Resize the PIL image
            original = self.selected_image['original_image']
            new_size = (int(original.width * scale), int(original.height * scale))
            resized = original.resize(new_size, Image.Resampling.LANCZOS)
            
            # Apply current rotation and opacity
            if self.selected_image['rotation'] != 0:
                resized = resized.rotate(self.selected_image['rotation'], expand=True)
            
            if self.selected_image['opacity'] != 1.0:
                resized = self.apply_opacity_to_image(resized, self.selected_image['opacity'])
            
            # Update canvas
            self.selected_image['pil_image'] = resized
            self.selected_image['photo'] = ImageTk.PhotoImage(resized)
            self.canvas.itemconfig(self.selected_image['canvas_id'], 
                                 image=self.selected_image['photo'])
        
        except Exception as e:
            print(f"Resize error: {e}")
    
    def rotate_selected(self, value):
        if not self.selected_image:
            return
        
        try:
            rotation = float(value)
            self.selected_image['rotation'] = rotation
            
            # Start with scaled image
            original = self.selected_image['original_image']
            scale = self.selected_image['scale']
            new_size = (int(original.width * scale), int(original.height * scale))
            processed = original.resize(new_size, Image.Resampling.LANCZOS)
            
            # Apply rotation
            if rotation != 0:
                processed = processed.rotate(rotation, expand=True)
            
            # Apply opacity
            if self.selected_image['opacity'] != 1.0:
                processed = self.apply_opacity_to_image(processed, self.selected_image['opacity'])
            
            # Update canvas
            self.selected_image['pil_image'] = processed
            self.selected_image['photo'] = ImageTk.PhotoImage(processed)
            self.canvas.itemconfig(self.selected_image['canvas_id'], 
                                 image=self.selected_image['photo'])
        
        except Exception as e:
            print(f"Rotation error: {e}")
    
    def change_opacity(self, value):
        if not self.selected_image:
            return
        
        try:
            opacity = float(value)
            self.selected_image['opacity'] = opacity
            
            # Start with scaled and rotated image
            original = self.selected_image['original_image']
            scale = self.selected_image['scale']
            rotation = self.selected_image['rotation']
            
            new_size = (int(original.width * scale), int(original.height * scale))
            processed = original.resize(new_size, Image.Resampling.LANCZOS)
            
            if rotation != 0:
                processed = processed.rotate(rotation, expand=True)
            
            # Apply opacity
            processed = self.apply_opacity_to_image(processed, opacity)
            
            # Update canvas
            self.selected_image['pil_image'] = processed
            self.selected_image['photo'] = ImageTk.PhotoImage(processed)
            self.canvas.itemconfig(self.selected_image['canvas_id'], 
                                 image=self.selected_image['photo'])
        
        except Exception as e:
            print(f"Opacity error: {e}")
    
    def apply_opacity_to_image(self, image, opacity):
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        # Create a copy and modify alpha channel
        img_with_alpha = image.copy()
        alpha = img_with_alpha.split()[3]  # Get alpha channel
        alpha = alpha.point(lambda p: int(p * opacity))  # Apply opacity
        img_with_alpha.putalpha(alpha)
        
        return img_with_alpha
    
    def delete_selected_image(self):
        if self.selected_image:
            self.canvas.delete(self.selected_image['canvas_id'])
            self.images.remove(self.selected_image)
            self.clear_selection()
        else:
            messagebox.showinfo("Info", "Please select an image first")
    
    def delete_selected_text(self):
        if self.selected_text:
            self.canvas.delete(self.selected_text['canvas_id'])
            self.texts.remove(self.selected_text)
            self.clear_selection()
        else:
            messagebox.showinfo("Info", "Please select a text element first")
    
    def choose_text_color(self):
        color = colorchooser.askcolor(color=self.text_color)
        if color[1]:  # If user didn't cancel
            self.text_color = color[1]
    
    def change_bg_color(self):
        color = colorchooser.askcolor(color=self.board_bg_color)
        if color[1]:  # If user didn't cancel
            self.board_bg_color = color[1]
            self.canvas.configure(bg=self.board_bg_color)
    

    
    def bring_forward(self):
        if self.selected_image:
            self.canvas.tag_raise(self.selected_image['canvas_id'])
        elif self.selected_text:
            self.canvas.tag_raise(self.selected_text['canvas_id'])
    
    def send_backward(self):
        if self.selected_image:
            self.canvas.tag_lower(self.selected_image['canvas_id'])
        elif self.selected_text:
            self.canvas.tag_lower(self.selected_text['canvas_id'])
    
################################################ Exporting and Saving/Loading ########################################################

    def clear_board(self):
        result = messagebox.askyesno("Confirm", "Clear entire board? This cannot be undone.")
        if result:
            self.canvas.delete("all")
            self.images.clear()
            self.texts.clear()
            self.clear_selection()
    
    def save_board(self):
        """Save the vision board project as JSON with embedded images"""
        file_path = filedialog.asksavename(
            defaultextension=".vbp",
            filetypes=[("Vision Board Project", "*.vbp"), ("JSON files", "*.json")],
            title="Save Vision Board Project"
        )
        
        if not file_path:
            return
        
        try:
            # Prepare save data
            save_data = {
                'version': '1.0',
                'created': datetime.now().isoformat(),
                'canvas_size': (self.canvas_width, self.canvas_height),
                'bg_color': self.board_bg_color,
                'images': [],
                'texts': []
            }
            
            # Save image data
            for img_data in self.images:
                # Convert PIL image to base64
                buffer = io.BytesIO()
                img_data['original_image'].save(buffer, format='PNG')
                img_base64 = base64.b64encode(buffer.getvalue()).decode()
                
                image_save_data = {
                    'x': img_data['x'],
                    'y': img_data['y'],
                    'scale': img_data['scale'],
                    'rotation': img_data['rotation'],
                    'opacity': img_data['opacity'],
                    'image_data': img_base64
                }
                save_data['images'].append(image_save_data)
            
            # Save text data
            for text_data in self.texts:
                text_save_data = {
                    'x': text_data['x'],
                    'y': text_data['y'],
                    'text': text_data['text'],
                    'color': text_data['color'],
                    'font_size': text_data['font_size']
                }
                save_data['texts'].append(text_save_data)
            
            # Write to file
            with open(file_path, 'w') as f:
                json.dump(save_data, f, indent=2)
            
            messagebox.showinfo("Save Successful", f"Vision board saved to:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save vision board:\n{str(e)}")
    
    def load_board(self):
        """Load a vision board project from JSON"""
        file_path = filedialog.askopenfilename(
            filetypes=[("Vision Board Project", "*.vbp"), ("JSON files", "*.json")],
            title="Load Vision Board Project"
        )
        
        if not file_path:
            return
        
        try:
            # Ask if user wants to clear current board
            if self.images or self.texts:
                result = messagebox.askyesno(
                    "Load Project", 
                    "Loading will replace the current vision board. Continue?"
                )
                if not result:
                    return
            
            # Read file
            with open(file_path, 'r') as f:
                save_data = json.load(f)
            
            # Clear current board
            self.clear_board()
            
            # Load canvas settings
            if 'canvas_size' in save_data:
                self.canvas_width, self.canvas_height = save_data['canvas_size']
            
            if 'bg_color' in save_data:
                self.board_bg_color = save_data['bg_color']
                self.canvas.configure(bg=self.board_bg_color)
            
            # Load images
            for img_save_data in save_data.get('images', []):
                try:
                    # Decode base64 image
                    img_bytes = base64.b64decode(img_save_data['image_data'])
                    pil_image = Image.open(io.BytesIO(img_bytes))
                    
                    # Create PhotoImage
                    photo = ImageTk.PhotoImage(pil_image)
                    
                    # Place on canvas
                    x, y = img_save_data['x'], img_save_data['y']
                    canvas_id = self.canvas.create_image(x, y, anchor="nw", image=photo)
                    
                    # Store image data
                    image_data = {
                        'canvas_id': canvas_id,
                        'photo': photo,
                        'pil_image': pil_image.copy(),
                        'original_image': pil_image.copy(),
                        'x': x,
                        'y': y,
                        'scale': img_save_data.get('scale', 1.0),
                        'rotation': img_save_data.get('rotation', 0),
                        'opacity': img_save_data.get('opacity', 1.0)
                    }
                    
                    self.images.append(image_data)
                    
                    # Apply transformations
                    if image_data['scale'] != 1.0 or image_data['rotation'] != 0 or image_data['opacity'] != 1.0:
                        self.selected_image = image_data
                        self.resize_selected(image_data['scale'])
                    
                except Exception as e:
                    print(f"Error loading image: {e}")
            
            # Load texts
            for text_save_data in save_data.get('texts', []):
                try:
                    x, y = text_save_data['x'], text_save_data['y']
                    text = text_save_data['text']
                    color = text_save_data['color']
                    font_size = text_save_data['font_size']
                    
                    canvas_id = self.canvas.create_text(x, y, anchor="nw", text=text,
                                                      fill=color, font=("Arial", font_size))
                    
                    text_data = {
                        'canvas_id': canvas_id,
                        'text': text,
                        'x': x,
                        'y': y,
                        'color': color,
                        'font_size': font_size
                    }
                    
                    self.texts.append(text_data)
                    
                except Exception as e:
                    print(f"Error loading text: {e}")
            
            # Clear selection
            self.clear_selection()
            
            messagebox.showinfo("Load Successful", f"Vision board loaded from:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load vision board:\n{str(e)}")
    
    def export_png(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")],
            title="Export Vision Board"
    )
        if not file_path:
            return

        try:
            # Create base export image with background
            export_image = Image.new("RGB", (self.canvas_width, self.canvas_height), self.board_bg_color)

            # --- Render images in order ---
            for img_data in self.images:
                pil_img = img_data['pil_image']  # already has scale/rotation/opacity applied
                if pil_img.mode != "RGBA":
                    pil_img = pil_img.convert("RGBA")
                export_image.paste(pil_img, (int(img_data['x']), int(img_data['y'])), pil_img)

            # --- Render texts ---
            draw = ImageDraw.Draw(export_image)
            for text_data in self.texts:
                font = ImageFont.truetype("arial.ttf", text_data['font_size'])
                draw.text((text_data['x'], text_data['y']),
                        text_data['text'],
                        fill=text_data['color'],
                        font=font)

            # Save final image
            export_image.save(file_path)
            messagebox.showinfo("Export Successful", f"Vision board exported to:\n{file_path}")

        except Exception as e:
            messagebox.showerror("Export Error", f"Could not export vision board:\n{str(e)}")
  

def main():
    root = tk.Tk()
    app = VisionBoardApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()