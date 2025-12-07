#!/usr/bin/env python3
"""
SmartCollab Python Client
Main entry point for the Python GUI client
"""

import tkinter as tk
from canvas_view import CanvasView


def main():
    root = tk.Tk()
    root.title("SmartCollab - Collaborative Drawing Client")
    root.geometry("1400x900")
    root.minsize(1000, 700)
    
    # Modern window styling
    try:
        # Try to set window icon and modern look (Windows)
        root.state('zoomed')  # Maximize on Windows
    except:
        pass
    
    # Configure root background
    root.config(bg="#2b2b2b")
    
    view = CanvasView(root)
    view.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
    
    # Show auth dialog first, networking will start after authentication
    root.after(100, view.show_auth_dialog)
    
    root.mainloop()


if __name__ == "__main__":
    main()

