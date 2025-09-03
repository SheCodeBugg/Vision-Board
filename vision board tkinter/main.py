import tkinter as tk
from tkinter import ttk

class VisionBoardApp:
    # An app for creating a vision board

    def __init__(self, root: tk.Tk, width: int = 750, height: int = 750, bg_color: str = "white") -> None:
        self.root = root
        self.root.title("Vision Board Maker")
        self.root.geometry("850x800")

        # Canvas Settings
        self.canvas_width = width
        self.canvas_height = height
        self.bg_color = bg_color 

        self._setup_ui()
        self._create_canvas()

    def _setup_ui(self) -> None:
        # The Main UI Layout
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill="both", expand=True)

        # Right Frame Containing Canvas
        self.canvas_frame = ttk.Frame(main_frame)
        self.canvas_frame.pack(side="right", fill="both", expand=True)

    def _create_canvas(self) -> None:
        self.canvas = tk.Canvas(
            self.canvas_frame, 
            width=self.canvas_width,
            height=self.canvas_height,
            bg=self.bg_color,
            scrollregion=(0, 0, 1000, 1000)
        )
        self.canvas.pack(fill="both", expand=True)

def main() -> None:
    root = tk.Tk()
    VisionBoardApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()