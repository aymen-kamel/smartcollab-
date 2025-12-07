#!/usr/bin/env python3
"""
Canvas View with drawing capabilities and network communication
"""

import json
import random
import socket
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from udp_cursor_sender import UDPCursorSender
from auth_helper import AuthHelper


class CanvasView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        
        # Network components
        self.tcp_socket = None
        self.tcp_writer = None
        self.tcp_reader = None
        self.cursor_sender = None
        self.auth_helper = AuthHelper()
        self.user = f"user{random.randint(1, 1000)}"
        self.authenticated = False
        
        # Drawing state
        self.last_x = None
        self.last_y = None
        self.is_drawing = False
        self.current_stroke = []  # Collect points for current stroke
        self.current_color = "black"  # Default color
        self.current_thickness = 2  # Default thickness
        self.draw_mode = "draw"  # "draw" or "erase"
        
        self.setup_ui()
    
    def setup_ui(self):
        # Modern color scheme
        self.bg_color = "#2b2b2b"  # Dark background
        self.toolbar_bg = "#3c3c3c"  # Toolbar background
        self.button_bg = "#4a4a4a"  # Button background
        self.button_hover = "#5a5a5a"  # Button hover
        self.text_color = "#ffffff"  # White text
        self.accent_color = "#2196F3"  # Blue accent
        self.success_color = "#4CAF50"  # Green
        self.error_color = "#f44336"  # Red
        
        # Configure main frame
        self.config(bg=self.bg_color)
        
        # Modern toolbar with gradient effect
        toolbar = tk.Frame(self, bg=self.toolbar_bg, relief=tk.FLAT, height=80)
        toolbar.pack(fill=tk.X, padx=0, pady=0)
        toolbar.pack_propagate(False)
        
        # Main container for toolbar content
        toolbar_content = tk.Frame(toolbar, bg=self.toolbar_bg)
        toolbar_content.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        
        # Left section - Tools
        left_section = tk.Frame(toolbar_content, bg=self.toolbar_bg)
        left_section.pack(side=tk.LEFT, fill=tk.Y)
        
        # Tools group with label
        tools_group = tk.LabelFrame(left_section, text=" Tools ", bg=self.toolbar_bg, 
                                   fg=self.text_color, font=("Segoe UI", 9, "bold"),
                                   relief=tk.FLAT, bd=1)
        tools_group.pack(side=tk.LEFT, padx=5, pady=2)
        
        tools_frame = tk.Frame(tools_group, bg=self.toolbar_bg)
        tools_frame.pack(padx=5, pady=5)
        
        # Modern styled buttons
        button_style = {
            "font": ("Segoe UI", 9),
            "relief": tk.FLAT,
            "bd": 0,
            "cursor": "hand2",
            "padx": 12,
            "pady": 6
        }
        
        clear_btn = tk.Button(tools_frame, text="🗑️ Clear", command=self.clear_canvas,
                             bg=self.button_bg, fg=self.text_color, activebackground=self.button_hover,
                             activeforeground=self.text_color, **button_style)
        clear_btn.pack(side=tk.LEFT, padx=3)
        
        self.draw_btn = tk.Button(tools_frame, text="✏️ Draw", command=self.set_draw_mode,
                                  bg=self.success_color, fg="white", activebackground="#45a049",
                                  activeforeground="white", **button_style)
        self.draw_btn.pack(side=tk.LEFT, padx=3)
        
        self.erase_btn = tk.Button(tools_frame, text="🧹 Eraser", command=self.set_erase_mode,
                                   bg=self.error_color, fg="white", activebackground="#d32f2f",
                                   activeforeground="white", **button_style)
        self.erase_btn.pack(side=tk.LEFT, padx=3)
        
        # Color selection group
        color_group = tk.LabelFrame(left_section, text=" Colors ", bg=self.toolbar_bg,
                                   fg=self.text_color, font=("Segoe UI", 9, "bold"),
                                   relief=tk.FLAT, bd=1)
        color_group.pack(side=tk.LEFT, padx=10, pady=2)
        
        color_frame = tk.Frame(color_group, bg=self.toolbar_bg)
        color_frame.pack(padx=5, pady=5)
        
        # Modern color palette with better spacing
        colors = [
            ("⚫", "#000000"), ("🔴", "#e53935"), ("🔵", "#1976d2"), 
            ("🟢", "#43a047"), ("🟡", "#fdd835"), ("🟣", "#8e24aa"),
            ("🟠", "#fb8c00"), ("🌸", "#e91e63")
        ]
        
        self.color_buttons = []
        self.selected_color_indicator = None
        for i, (emoji, color) in enumerate(colors):
            btn_frame = tk.Frame(color_frame, bg=self.toolbar_bg)
            btn_frame.pack(side=tk.LEFT, padx=2)
            
            btn = tk.Button(btn_frame, text=emoji, command=lambda c=color, idx=i: self.set_color(c, idx),
                           bg=color, fg="white", width=3, height=1, relief=tk.RAISED, bd=2,
                           activebackground=color, cursor="hand2")
            btn.pack()
            
            # Selection indicator
            indicator = tk.Frame(btn_frame, bg="white", height=2)
            indicator.pack(fill=tk.X, pady=(2, 0))
            if i == 0:  # Black is default
                indicator.config(bg=self.accent_color)
                self.selected_color_indicator = indicator
            
            self.color_buttons.append((btn, indicator))
        
        # Custom color picker with modern style
        custom_frame = tk.Frame(color_frame, bg=self.toolbar_bg)
        custom_frame.pack(side=tk.LEFT, padx=5)
        custom_color_btn = tk.Button(custom_frame, text="🎨", command=self.pick_color,
                                     bg=self.button_bg, fg=self.text_color, width=3, height=1,
                                     relief=tk.RAISED, bd=2, activebackground=self.button_hover,
                                     cursor="hand2")
        custom_color_btn.pack()
        
        # Thickness control group
        thickness_group = tk.LabelFrame(left_section, text=" Thickness ", bg=self.toolbar_bg,
                                       fg=self.text_color, font=("Segoe UI", 9, "bold"),
                                       relief=tk.FLAT, bd=1)
        thickness_group.pack(side=tk.LEFT, padx=10, pady=2)
        
        thickness_frame = tk.Frame(thickness_group, bg=self.toolbar_bg)
        thickness_frame.pack(padx=5, pady=5)
        
        self.thickness_var = tk.IntVar(value=2)
        self.thickness_slider = ttk.Scale(thickness_frame, from_=1, to=20, 
                                          orient=tk.HORIZONTAL, variable=self.thickness_var,
                                          length=120, command=self.on_thickness_change)
        self.thickness_slider.pack(side=tk.LEFT, padx=5)
        
        self.thickness_label = tk.Label(thickness_frame, text="2px", bg=self.toolbar_bg,
                                       fg=self.accent_color, font=("Segoe UI", 9, "bold"),
                                       width=4)
        self.thickness_label.pack(side=tk.LEFT, padx=2)
        
        # Right section - User info and status
        right_section = tk.Frame(toolbar_content, bg=self.toolbar_bg)
        right_section.pack(side=tk.RIGHT, fill=tk.Y)
        
        # User info panel
        user_panel = tk.Frame(right_section, bg=self.toolbar_bg)
        user_panel.pack(pady=2)
        
        # Auth button with modern style
        self.auth_btn = tk.Button(user_panel, text="🔐 Login", command=self.show_auth_dialog,
                                  bg=self.accent_color, fg="white", activebackground="#1976d2",
                                  activeforeground="white", font=("Segoe UI", 9, "bold"),
                                  relief=tk.FLAT, bd=0, padx=15, pady=6, cursor="hand2")
        self.auth_btn.pack(side=tk.LEFT, padx=5)
        
        # Status panel with modern indicators
        status_panel = tk.Frame(right_section, bg=self.toolbar_bg)
        status_panel.pack(pady=2)
        
        # Status indicators
        self.status_frame = tk.Frame(status_panel, bg=self.toolbar_bg)
        self.status_frame.pack()
        
        self.user_label = tk.Label(self.status_frame, text=f"👤 {self.user}", 
                                   bg=self.toolbar_bg, fg=self.text_color,
                                   font=("Segoe UI", 9))
        self.user_label.pack(side=tk.LEFT, padx=5)
        
        self.auth_status = tk.Label(self.status_frame, text="🔴 Not authenticated",
                                   bg=self.toolbar_bg, fg=self.error_color,
                                   font=("Segoe UI", 8))
        self.auth_status.pack(side=tk.LEFT, padx=5)
        
        self.conn_status = tk.Label(self.status_frame, text="🔴 Not connected",
                                   bg=self.toolbar_bg, fg=self.error_color,
                                   font=("Segoe UI", 8))
        self.conn_status.pack(side=tk.LEFT, padx=5)
        
        # Canvas area with modern styling
        canvas_container = tk.Frame(self, bg=self.bg_color)
        canvas_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Canvas frame with border
        canvas_frame = tk.Frame(canvas_container, bg="#1e1e1e", relief=tk.FLAT, bd=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Modern scrollbars with ttk style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Modern.Vertical.TScrollbar", background=self.button_bg, 
                        troughcolor=self.toolbar_bg, borderwidth=0, arrowcolor=self.text_color)
        style.configure("Modern.Horizontal.TScrollbar", background=self.button_bg,
                        troughcolor=self.toolbar_bg, borderwidth=0, arrowcolor=self.text_color)
        
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, 
                                    style="Modern.Vertical.TScrollbar")
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL,
                                    style="Modern.Horizontal.TScrollbar")
        
        # Canvas with modern background
        self.canvas = tk.Canvas(canvas_frame, bg="#ffffff", width=1200, height=800,
                               yscrollcommand=v_scrollbar.set,
                               xscrollcommand=h_scrollbar.set,
                               scrollregion=(0, 0, 2000, 2000),
                               highlightthickness=0, relief=tk.FLAT)
        
        v_scrollbar.config(command=self.canvas.yview)
        h_scrollbar.config(command=self.canvas.xview)
        
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_mouse_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)
        
        # Bind mouse wheel for scrolling
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<Button-4>", self.on_mouse_wheel)  # Linux
        self.canvas.bind("<Button-5>", self.on_mouse_wheel)  # Linux
        
        # Make canvas focusable for scrolling
        self.canvas.focus_set()
    
    def on_mouse_press(self, event):
        self.is_drawing = True
        self.last_x = event.x
        self.last_y = event.y
        # Start new stroke
        self.current_stroke = [{"x": event.x, "y": event.y}]
        
        if self.draw_mode == "erase":
            # Eraser mode - use white color
            self.canvas.create_oval(event.x - self.current_thickness, event.y - self.current_thickness, 
                                   event.x + self.current_thickness, event.y + self.current_thickness, 
                                   fill="white", outline="white")
        else:
            # Draw mode
            self.canvas.create_oval(event.x - self.current_thickness//2, event.y - self.current_thickness//2, 
                                   event.x + self.current_thickness//2, event.y + self.current_thickness//2, 
                                   fill=self.current_color, outline=self.current_color)
    
    def on_mouse_drag(self, event):
        if self.is_drawing and self.last_x is not None and self.last_y is not None:
            if self.draw_mode == "erase":
                # Eraser mode - draw white lines
                self.canvas.create_line(self.last_x, self.last_y, event.x, event.y,
                                       fill="white", width=self.current_thickness * 2, capstyle=tk.ROUND)
            else:
                # Draw mode - use selected color
                self.canvas.create_line(self.last_x, self.last_y, event.x, event.y,
                                       fill=self.current_color, width=self.current_thickness, capstyle=tk.ROUND)
            
            # Add point to current stroke
            self.current_stroke.append({"x": event.x, "y": event.y})
            self.last_x = event.x
            self.last_y = event.y
            
            # Send cursor position (normalized)
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            if canvas_width > 0 and canvas_height > 0:
                normalized_x = event.x / canvas_width
                normalized_y = event.y / canvas_height
                self.send_cursor(normalized_x, normalized_y)
    
    def on_mouse_release(self, event):
        if self.is_drawing and len(self.current_stroke) > 0:
            # Add final point if not already added
            if len(self.current_stroke) == 0 or self.current_stroke[-1]['x'] != event.x:
                self.current_stroke.append({"x": event.x, "y": event.y})
            # Send DRAW action with collected stroke points
            print(f"[MOUSE_RELEASE] Sending stroke with {len(self.current_stroke)} points")
            self.send_draw(self.current_stroke)
        self.is_drawing = False
        self.last_x = None
        self.last_y = None
        self.current_stroke = []
    
    def clear_canvas(self):
        self.canvas.delete("all")
        self.send_clear()
    
    def show_auth_dialog(self):
        """Affiche la boîte de dialogue d'authentification moderne"""
        if self.authenticated:
            # Déconnexion
            self.auth_helper.logout()
            self.authenticated = False
            self.auth_btn.config(text="🔐 Login")
            self.update_status(authenticated=False, connected=False)
            if self.tcp_socket:
                try:
                    self.tcp_socket.close()
                except:
                    pass
                self.tcp_socket = None
            messagebox.showinfo("Logout", "You have been logged out successfully.")
            return
        
        # Fenêtre de login moderne
        dialog = tk.Toplevel(self.parent)
        dialog.title("SmartCollab - Authentication")
        dialog.geometry("420x550")
        dialog.transient(self.parent)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Style moderne avec thème sombre
        dialog.config(bg=self.bg_color)
        
        # Container principal avec padding
        main_container = tk.Frame(dialog, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Header avec logo/titre
        header_frame = tk.Frame(main_container, bg=self.bg_color)
        header_frame.pack(fill=tk.X, pady=(0, 30))
        
        title_label = tk.Label(header_frame, text="🔐 SmartCollab", 
                               bg=self.bg_color, fg=self.text_color,
                               font=("Segoe UI", 24, "bold"))
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="Collaborative Drawing Platform",
                                 bg=self.bg_color, fg="#888888",
                                 font=("Segoe UI", 11))
        subtitle_label.pack(pady=(5, 0))
        
        # Formulaire
        form_frame = tk.Frame(main_container, bg=self.bg_color)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Username field
        username_frame = tk.Frame(form_frame, bg=self.bg_color)
        username_frame.pack(fill=tk.X, pady=(0, 20))
        
        username_label = tk.Label(username_frame, text="Username", 
                                 bg=self.bg_color, fg=self.text_color,
                                 font=("Segoe UI", 10, "bold"),
                                 anchor=tk.W)
        username_label.pack(fill=tk.X, pady=(0, 8))
        
        username_entry = tk.Entry(username_frame, width=30, font=("Segoe UI", 11),
                                  bg="#3c3c3c", fg=self.text_color,
                                  insertbackground=self.text_color,
                                  relief=tk.FLAT, bd=0)
        username_entry.pack(fill=tk.X, ipady=10, padx=2)
        username_entry.config(highlightthickness=1, highlightbackground="#4a4a4a",
                             highlightcolor=self.accent_color)
        username_entry.focus()
        
        # Password field
        password_frame = tk.Frame(form_frame, bg=self.bg_color)
        password_frame.pack(fill=tk.X, pady=(0, 10))
        
        password_label_frame = tk.Frame(password_frame, bg=self.bg_color)
        password_label_frame.pack(fill=tk.X, pady=(0, 8))
        
        password_label = tk.Label(password_label_frame, text="Password",
                                 bg=self.bg_color, fg=self.text_color,
                                 font=("Segoe UI", 10, "bold"),
                                 anchor=tk.W)
        password_label.pack(side=tk.LEFT)
        
        # Show/Hide password button
        self.show_password_var = tk.BooleanVar(value=False)
        show_password_btn = tk.Button(password_label_frame, text="👁️",
                                     bg=self.bg_color, fg="#888888",
                                     activebackground=self.bg_color,
                                     activeforeground=self.text_color,
                                     relief=tk.FLAT, bd=0, cursor="hand2",
                                     font=("Segoe UI", 10),
                                     command=lambda: self.toggle_password_visibility(password_entry, show_password_btn))
        show_password_btn.pack(side=tk.RIGHT)
        
        password_entry = tk.Entry(password_frame, width=30, font=("Segoe UI", 11),
                                 bg="#3c3c3c", fg=self.text_color,
                                 insertbackground=self.text_color,
                                 show="•", relief=tk.FLAT, bd=0)
        password_entry.pack(fill=tk.X, ipady=10, padx=2)
        password_entry.config(highlightthickness=1, highlightbackground="#4a4a4a",
                             highlightcolor=self.accent_color)
        
        # Error message label
        error_label = tk.Label(form_frame, text="",
                              bg=self.bg_color, fg=self.error_color,
                              font=("Segoe UI", 9),
                              wraplength=350, justify=tk.LEFT)
        error_label.pack(fill=tk.X, pady=(0, 15))
        
        # Buttons frame
        buttons_frame = tk.Frame(form_frame, bg=self.bg_color)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        def clear_error():
            error_label.config(text="")
        
        def try_login():
            clear_error()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            
            if not username:
                error_label.config(text="⚠️ Please enter your username")
                username_entry.focus()
                return
            
            if not password:
                error_label.config(text="⚠️ Please enter your password")
                password_entry.focus()
                return
            
            # Disable buttons during authentication
            login_btn.config(state=tk.DISABLED)
            register_btn.config(state=tk.DISABLED)
            error_label.config(text="🔄 Authenticating...", fg=self.accent_color)
            dialog.update()
            
            if self.auth_helper.authenticate(username, password):
                self.authenticated = True
                self.user = username
                self.auth_btn.config(text="🔐 Logout")
                self.update_status(authenticated=True, connected=False, connecting=True)
                dialog.destroy()
                # Démarrer la connexion réseau après authentification
                self.start_networking()
            else:
                error_label.config(text="❌ Invalid username or password", fg=self.error_color)
                login_btn.config(state=tk.NORMAL)
                register_btn.config(state=tk.NORMAL)
                password_entry.focus()
        
        def try_register():
            clear_error()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            
            if not username:
                error_label.config(text="⚠️ Please enter a username")
                username_entry.focus()
                return
            
            if len(username) < 3:
                error_label.config(text="⚠️ Username must be at least 3 characters")
                username_entry.focus()
                return
            
            if not password:
                error_label.config(text="⚠️ Please enter a password")
                password_entry.focus()
                return
            
            if len(password) < 3:
                error_label.config(text="⚠️ Password must be at least 3 characters")
                password_entry.focus()
                return
            
            # Disable buttons during registration
            login_btn.config(state=tk.DISABLED)
            register_btn.config(state=tk.DISABLED)
            error_label.config(text="🔄 Registering...", fg=self.accent_color)
            dialog.update()
            
            try:
                if self.auth_helper.register(username, password):
                    error_label.config(text="✅ Registration successful! Logging in...", fg=self.success_color)
                    dialog.update()
                    # Auto-login after registration
                    if self.auth_helper.authenticate(username, password):
                        self.authenticated = True
                        self.user = username
                        self.auth_btn.config(text="🔐 Logout")
                        self.update_status(authenticated=True, connected=False, connecting=True)
                        dialog.destroy()
                        self.start_networking()
                else:
                    error_label.config(text="❌ Registration failed. Username may already exist.", fg=self.error_color)
                    login_btn.config(state=tk.NORMAL)
                    register_btn.config(state=tk.NORMAL)
            except Exception as e:
                error_label.config(text=f"❌ Error: {str(e)}", fg=self.error_color)
                login_btn.config(state=tk.NORMAL)
                register_btn.config(state=tk.NORMAL)
        
        def on_enter(event):
            try_login()
        
        username_entry.bind("<Return>", lambda e: password_entry.focus())
        password_entry.bind("<Return>", on_enter)
        
        # Modern styled buttons
        login_btn = tk.Button(buttons_frame, text="Login", command=try_login,
                             bg=self.accent_color, fg="white",
                             activebackground="#1976d2", activeforeground="white",
                             font=("Segoe UI", 11, "bold"),
                             relief=tk.FLAT, bd=0, cursor="hand2",
                             padx=30, pady=12)
        login_btn.pack(fill=tk.X, pady=(0, 10))
        
        register_btn = tk.Button(buttons_frame, text="Register New Account", command=try_register,
                                  bg=self.button_bg, fg=self.text_color,
                                  activebackground=self.button_hover, activeforeground=self.text_color,
                                  font=("Segoe UI", 10),
                                  relief=tk.FLAT, bd=0, cursor="hand2",
                                  padx=30, pady=10)
        register_btn.pack(fill=tk.X, pady=(0, 10))
        
        cancel_btn = tk.Button(buttons_frame, text="Cancel", command=dialog.destroy,
                               bg=self.bg_color, fg="#888888",
                               activebackground=self.button_bg, activeforeground=self.text_color,
                               font=("Segoe UI", 10),
                               relief=tk.FLAT, bd=0, cursor="hand2",
                               padx=30, pady=8)
        cancel_btn.pack(fill=tk.X)
        
        # Info text
        info_label = tk.Label(form_frame, 
                              text="Demo users: admin/admin123, user1/password1",
                              bg=self.bg_color, fg="#666666",
                              font=("Segoe UI", 8),
                              pady=10)
        info_label.pack()
    
    def toggle_password_visibility(self, password_entry, button):
        """Toggle password visibility"""
        if self.show_password_var.get():
            password_entry.config(show="•")
            button.config(text="👁️")
            self.show_password_var.set(False)
        else:
            password_entry.config(show="")
            button.config(text="🙈")
            self.show_password_var.set(True)
    
    def start_networking(self):
        """Initialize TCP and UDP connections"""
        if not self.authenticated:
            messagebox.showwarning("Not Authenticated", "Please login first")
            return
        
        try:
            # TCP connection to server
            self.tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.tcp_socket.connect(("localhost", 5000))
            self.tcp_writer = self.tcp_socket.makefile('w', encoding='utf-8')
            self.tcp_reader = self.tcp_socket.makefile('r', encoding='utf-8')
            
            # Start listening thread
            listen_thread = threading.Thread(target=self.listen, daemon=True)
            listen_thread.start()
            
            # UDP cursor sender
            self.cursor_sender = UDPCursorSender(self.user)
            self.cursor_sender.start()
            
            self.update_status(authenticated=True, connected=True)
        except Exception as e:
            print(f"Connection error: {e}")
            self.update_status(authenticated=True, connected=False, error=str(e))
    
    def listen(self):
        """Listen for messages from TCP server"""
        try:
            while True:
                line = self.tcp_reader.readline()
                if not line:
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                try:
                    action = json.loads(line)
                    action_type = action.get('type')
                    action_user = action.get('user')
                    print(f"[RECEIVED] Action: {action_type} from user: {action_user} (me: {self.user})")
                    
                    # Don't draw our own actions (already drawn locally)
                    if action_user == self.user:
                        print(f"[SKIP] Ignoring own action from {self.user}")
                        continue
                    
                    if action_type == 'CLEAR':
                        print(f"[CLEAR] Clearing canvas from {action_user}")
                        self.canvas.after(0, self.canvas.delete, "all")
                    elif action_type == 'DRAW' or action_type == 'ERASE':
                        # Draw or erase the stroke from another user
                        stroke = action.get('stroke', [])
                        print(f"[{action_type}] Drawing stroke with {len(stroke)} points from {action_user}")
                        if stroke and len(stroke) > 0:
                            color = action.get('color', 'black')
                            thickness = action.get('thickness', 2)
                            self.canvas.after(0, self.draw_stroke, stroke, color, thickness)
                        else:
                            print(f"[WARNING] {action_type} action has no stroke points")
                    else:
                        print(f"[UNKNOWN] Unknown action type: {action_type}")
                except json.JSONDecodeError as e:
                    print(f"[ERROR] Failed to parse action: {e}")
                    print(f"[ERROR] Raw line: {line}")
        except Exception as e:
            print(f"Listen error: {e}")
        finally:
            if self.tcp_socket:
                try:
                    self.tcp_socket.close()
                except:
                    pass
    
    def send_clear(self):
        """Send CLEAR action to server"""
        action = {
            "type": "CLEAR",
            "user": self.user,
            "timestamp": int(round(time.time() * 1000))
        }
        self.send_action(action)
    
    def send_draw(self, stroke_points):
        """Send DRAW action with stroke points to server"""
        if not stroke_points or len(stroke_points) == 0:
            print("[WARNING] Trying to send empty stroke")
            return
        
        # For eraser, send as ERASE action, otherwise DRAW
        action_type = "ERASE" if self.draw_mode == "erase" else "DRAW"
        action_color = "white" if self.draw_mode == "erase" else self.current_color
        
        action = {
            "type": action_type,
            "user": self.user,
            "stroke": stroke_points,
            "color": action_color,
            "thickness": self.current_thickness * 2 if self.draw_mode == "erase" else self.current_thickness,
            "timestamp": int(round(time.time() * 1000))
        }
        print(f"[SEND] Sending {action_type} action with {len(stroke_points)} points")
        self.send_action(action)
    
    def draw_stroke(self, stroke_points, color="black", thickness=2):
        """Draw a stroke received from another client"""
        if not stroke_points or len(stroke_points) < 2:
            return
        
        # Draw first point
        first_point = stroke_points[0]
        self.canvas.create_oval(first_point['x'] - 2, first_point['y'] - 2,
                               first_point['x'] + 2, first_point['y'] + 2,
                               fill=color, outline=color)
        
        # Draw lines between points
        for i in range(1, len(stroke_points)):
            prev_point = stroke_points[i - 1]
            curr_point = stroke_points[i]
            self.canvas.create_line(prev_point['x'], prev_point['y'],
                                   curr_point['x'], curr_point['y'],
                                   fill=color, width=thickness, capstyle=tk.ROUND)
    
    def send_action(self, action):
        """Send action as JSON to TCP server"""
        try:
            if self.tcp_writer:
                json_str = json.dumps(action)
                self.tcp_writer.write(json_str + "\n")
                self.tcp_writer.flush()
        except Exception as e:
            print(f"Send error: {e}")
    
    def send_cursor(self, normalized_x, normalized_y):
        """Send cursor position via UDP"""
        if self.cursor_sender:
            self.cursor_sender.send(normalized_x, normalized_y)
    
    def set_color(self, color, index=None):
        """Set drawing color with visual feedback"""
        self.current_color = color
        
        # Update selection indicator
        if self.selected_color_indicator and index is not None:
            # Reset all indicators
            for btn, indicator in self.color_buttons:
                indicator.config(bg="white")
            # Highlight selected
            if index < len(self.color_buttons):
                self.color_buttons[index][1].config(bg=self.accent_color)
                self.selected_color_indicator = self.color_buttons[index][1]
        
        print(f"[COLOR] Changed to {color}")
    
    def pick_color(self):
        """Open color picker dialog"""
        try:
            from tkinter import colorchooser
            color = colorchooser.askcolor(title="Choose Color")
            if color[1]:  # color[1] is the hex color
                self.current_color = color[1]
                print(f"[COLOR] Changed to {color[1]}")
        except Exception as e:
            print(f"[ERROR] Color picker error: {e}")
    
    def set_draw_mode(self):
        """Set drawing mode to draw"""
        self.draw_mode = "draw"
        self.draw_btn.config(bg=self.success_color, relief=tk.SUNKEN, bd=3)
        self.erase_btn.config(bg=self.error_color, relief=tk.RAISED, bd=0)
        print("[MODE] Switched to Draw mode")
    
    def set_erase_mode(self):
        """Set drawing mode to erase"""
        self.draw_mode = "erase"
        self.draw_btn.config(bg=self.success_color, relief=tk.RAISED, bd=0)
        self.erase_btn.config(bg=self.error_color, relief=tk.SUNKEN, bd=3)
        print("[MODE] Switched to Eraser mode")
    
    def on_thickness_change(self, value):
        """Update thickness when slider changes"""
        self.current_thickness = int(float(value))
        self.thickness_label.config(text=f"{self.current_thickness}px")
    
    def on_mouse_wheel(self, event):
        """Handle mouse wheel scrolling"""
        if event.delta:
            # Windows and Mac
            delta = event.delta
        else:
            # Linux
            if event.num == 4:
                delta = 1
            elif event.num == 5:
                delta = -1
            else:
                return
        
        # Scroll vertically
        if delta > 0:
            self.canvas.yview_scroll(-1, "units")
        else:
            self.canvas.yview_scroll(1, "units")
        
        # Also scroll horizontally with Shift
        if event.state & 0x1:  # Shift key
            if delta > 0:
                self.canvas.xview_scroll(-1, "units")
            else:
                self.canvas.xview_scroll(1, "units")
    
    def update_status(self, authenticated=False, connected=False, connecting=False, error=None):
        """Update status indicators with modern visual feedback"""
        # Update user label
        self.user_label.config(text=f"👤 {self.user}")
        
        # Update auth status
        if authenticated:
            self.auth_status.config(text="🟢 Authenticated", fg=self.success_color)
        else:
            self.auth_status.config(text="🔴 Not authenticated", fg=self.error_color)
        
        # Update connection status
        if connecting:
            self.conn_status.config(text="🟡 Connecting...", fg="#ff9800")
        elif connected:
            self.conn_status.config(text="🟢 Connected", fg=self.success_color)
        elif error:
            self.conn_status.config(text=f"🔴 Error: {error[:20]}", fg=self.error_color)
        else:
            self.conn_status.config(text="🔴 Not connected", fg=self.error_color)

