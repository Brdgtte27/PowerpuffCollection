import os
import customtkinter as ctk
from tkinter import messagebox, Canvas
from PIL import Image, ImageTk, ImageDraw
from dashboard import dashboard_page
from admin_dashboard import admin_dashboard_page
from database import add_user, find_user_by_email, init_db

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_PATH = os.path.join(BASE_DIR, "pics", "front_pic2.png")

init_db()

# ------------------------------- Helper Functions -------------------------------
def rounded_image(image_path, size=(700, 700), radius=60):
    img = Image.open(image_path).resize(size, Image.Resampling.LANCZOS)
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0) + img.size, radius=radius, fill=255)
    img.putalpha(mask)
    return ImageTk.PhotoImage(img)

def pink_entry(parent, placeholder, show_char=""):
    entry = ctk.CTkEntry(
        parent,
        placeholder_text=placeholder,
        width=420,
        height=55,
        corner_radius=15,
        fg_color="#ffe6f2",
        text_color="black",
        border_width=0,
        border_color="#ffe6f2",
        show=show_char,
        font=("Arial", 18)
    )
    entry.configure(placeholder_text_color="gray")
    entry.pack(pady=(0, 0), anchor="center")
    return entry

def password_with_icon(parent, placeholder):
    frame = ctk.CTkFrame(parent, fg_color="#ffe6f2", corner_radius=15, width=420, height=55)
    frame.pack(pady=0, anchor="center")
    frame.pack_propagate(False)

    entry = ctk.CTkEntry(
        frame,
        placeholder_text=placeholder,
        width=370,
        height=55,
        corner_radius=15,
        fg_color="#ffe6f2",
        text_color="black",
        border_width=0,
        show="•",
        font=("Arial", 18)
    )
    entry.pack(side="left", padx=(10, 0))
    entry.configure(placeholder_text_color="gray")

    show_state = {"visible": False}

    def toggle(event=None):
        if show_state["visible"]:
            entry.configure(show="•")
            eye_label.configure(text="\uE708")
        else:
            entry.configure(show="")
            eye_label.configure(text="\uE70A")
        show_state["visible"] = not show_state["visible"]

    eye_label = ctk.CTkLabel(
        frame, text="\uE708", text_color="#ff66aa",
        fg_color="#ffe6f2", font=("Segoe MDL2 Assets", 20)
    )
    eye_label.pack(side="right", padx=10)
    eye_label.bind("<Button-1>", toggle)
    eye_label.bind("<Enter>", lambda e: eye_label.configure(text_color="#ff3399"))
    eye_label.bind("<Leave>", lambda e: eye_label.configure(text_color="#ff66aa"))

    return entry

# ------------------------------- Registration Page -------------------------------
def register_page(app):
    for widget in app.winfo_children():
        widget.destroy()
    app.configure(fg_color="white")

    main_frame = ctk.CTkFrame(app, fg_color="white")
    main_frame.pack(expand=True, fill="both")

    # LEFT IMAGE SECTION
    left_section = ctk.CTkFrame(main_frame, fg_color="#F4D9E2", width=int(app.winfo_screenwidth() * 0.55))
    left_section.pack(side="left", fill="both", expand=True)
    try:
        rounded_img = rounded_image(IMG_PATH, size=(900, 900), radius=100)
        canvas = Canvas(left_section, width=900, height=900, bg="#F4D9E2", highlightthickness=0)
        canvas.place(relx=0.5, rely=0.5, anchor="center")
        canvas.create_image(0, 0, image=rounded_img, anchor="nw")
        canvas.image = rounded_img
    except Exception as e:
        print("Image load failed:", e)

    # RIGHT FORM SECTION
    right_section = ctk.CTkFrame(main_frame, fg_color="white", width=int(app.winfo_screenwidth() * 0.45))
    right_section.pack(side="right", fill="both")
    form_frame = ctk.CTkFrame(right_section, fg_color="white")
    form_frame.place(relx=0.5, rely=0.5, anchor="center")

    # TITLE
    ctk.CTkLabel(form_frame, text="Registration", font=("Arial", 42, "bold"), text_color="black").pack(pady=(0, 12), anchor="center")
    ctk.CTkLabel(form_frame, text="Hi there! Please register your account.", font=("Arial", 18), text_color="gray").pack(pady=(0, 45), anchor="center")

    # ENTRIES
    name_entry = pink_entry(form_frame, "Enter your full name")
    name_entry.pack(pady=(0, 28), anchor="center")
    email_entry = pink_entry(form_frame, "Enter your email")
    email_label = ctk.CTkLabel(form_frame, text="", text_color="red", font=("Arial", 12))
    email_label.pack(pady=0, anchor="center")
    password_entry = password_with_icon(form_frame, "Enter your password")
    validation_label = ctk.CTkLabel(form_frame, text="", text_color="red", font=("Arial", 12))
    validation_label.pack(pady=(0, 0), anchor="center")

    # VALIDATION FUNCTIONS
    def validate_email(e):
        if "@" not in e or "." not in e:
            return "❌ Please enter a valid email address."
        return ""

    def validate_password(p):
        if len(p) < 8:
            return "❌ Password must be at least 8 characters long."
        elif not any(c.isupper() for c in p):
            return "❌ Must contain an uppercase letter."
        elif not any(c.isdigit() for c in p):
            return "❌ Must contain a number."
        return ""

    # SUBMIT
    def submit():
        full_name = name_entry.get().strip()
        email_val = email_entry.get().strip()
        password_val = password_entry.get().strip()

        email_label.configure(text="")
        validation_label.configure(text="", text_color="red")

        if not full_name or not email_val or not password_val:
            messagebox.showerror("Error", "All fields are required!")
            return

        # Split name
        if " " in full_name:
            first_name, last_name = full_name.split(" ", 1)
        else:
            first_name, last_name = full_name, ""

        # Email validation
        emsg = validate_email(email_val)
        if emsg:
            email_label.configure(text=emsg)
            return

        # Password validation
        pmsg = validate_password(password_val)
        if pmsg:
            validation_label.configure(text=pmsg)
            return

        # Check if user exists
        if find_user_by_email(email_val):
            messagebox.showerror("Error", "User already exists!")
            return

        # Add user
        ok = add_user(first_name, last_name, email_val, password_val)
        if not ok:
            messagebox.showerror("Error", "Could not register user (email may already exist).")
            return

        validation_label.configure(text="✅ Password is valid!", text_color="green")
        messagebox.showinfo("Success", "Registration successful!")
        login_page(app)

    # REGISTER BUTTON
    ctk.CTkButton(form_frame, text="Register", command=submit,
                  fg_color="#ff66aa", hover_color="#ff99cc", text_color="white",
                  width=420, height=55, corner_radius=15, font=("Arial", 20, "bold")).pack(pady=(12, 10), anchor="center")

    # LOGIN LINK
    frame2 = ctk.CTkFrame(form_frame, fg_color="white")
    frame2.pack(pady=(0, 0), anchor="center")
    ctk.CTkLabel(frame2, text="Already have an account?", text_color="gray", font=("Arial", 15)).pack(side="left")
    link = ctk.CTkLabel(frame2, text=" Login", text_color="#ff3385", font=("Arial", 15, "bold"), cursor="hand2")
    link.pack(side="left")
    link.bind("<Button-1>", lambda e: login_page(app))

    def on_enter(e):
        link.configure(font=("Arial", 15, "bold", "underline"), text_color="#ff0055")
    def on_leave(e):
        link.configure(font=("Arial", 15, "bold"), text_color="#ff3385")
    link.bind("<Enter>", on_enter)
    link.bind("<Leave>", on_leave)

# ------------------------------- Login Page -------------------------------
def login_page(app):
    for widget in app.winfo_children():
        widget.destroy()
    app.configure(fg_color="white")

    main_frame = ctk.CTkFrame(app, fg_color="white")
    main_frame.pack(expand=True, fill="both")

    # LEFT IMAGE SECTION
    left_section = ctk.CTkFrame(main_frame, fg_color="#F4D9E2", width=int(app.winfo_screenwidth() * 0.55))
    left_section.pack(side="left", fill="both", expand=True)
    try:
        login_img = rounded_image(IMG_PATH, size=(900, 900), radius=100)
        canvas = Canvas(left_section, width=900, height=900, bg="#F4D9E2", highlightthickness=0)
        canvas.place(relx=0.5, rely=0.5, anchor="center")
        canvas.create_image(0, 0, image=login_img, anchor="nw")
        canvas.image = login_img
    except Exception as e:
        print("Image load failed on login:", e)

    # RIGHT FORM SECTION
    right_section = ctk.CTkFrame(main_frame, fg_color="white", width=int(app.winfo_screenwidth() * 0.45))
    right_section.pack(side="right", fill="both")
    frame = ctk.CTkFrame(right_section, fg_color="white")
    frame.place(relx=0.5, rely=0.5, anchor="center")

    # TITLE
    ctk.CTkLabel(frame, text="Login", font=("Arial", 42, "bold"), text_color="black").pack(pady=(0, 12), anchor="center")
    ctk.CTkLabel(frame, text="Hi there! Please login your account.", font=("Arial", 18), text_color="gray").pack(pady=(0, 45), anchor="center")

    email_entry = pink_entry(frame, "Enter email")
    email_entry.pack(pady=(0, 28), anchor="center")
    password_entry = password_with_icon(frame, "Enter password")
    validation_label = ctk.CTkLabel(frame, text="", text_color="red", font=("Arial", 12))
    validation_label.pack(pady=(0, 10), anchor="center")

    # LOGIN BUTTON
    def login():
        email_val = email_entry.get().strip()
        password_val = password_entry.get().strip()

        if not email_val or not password_val:
            messagebox.showerror("Error", "Please enter all fields!")
            return

        # ADMIN LOGIN (fixed)
        if email_val == "admin" and password_val == "Admin123":
            admin_dashboard_page(app, "admin", lambda: login_page(app))
            return

        # USER LOGIN
        user = find_user_by_email(email_val)
        if not user:
            messagebox.showerror("Error", "User not found!")
            return

        if user['password'] != password_val:
            messagebox.showerror("Error", "Incorrect password!")
            return

        # SUCCESS
        messagebox.showinfo("Success", f"Welcome, {user['first_name']}!")
        dashboard_page(app, email_val, lambda: login_page(app))

    ctk.CTkButton(frame, text="Login", command=login,
                  fg_color="#ff66aa", hover_color="#ff3385", text_color="white",
                  width=420, height=55, corner_radius=15, font=("Arial", 20, "bold")).pack(pady=(0, 0), anchor="center")

    # REGISTER LINK
    frame2 = ctk.CTkFrame(frame, fg_color="white")
    frame2.pack(pady=(10, 0))
    ctk.CTkLabel(frame2, text="Don't have an account?", text_color="gray", font=("Arial", 15)).pack(side="left")
    link = ctk.CTkLabel(frame2, text=" Register", text_color="#ff3385", font=("Arial", 15, "bold"), cursor="hand2")
    link.pack(side="left")
    link.bind("<Button-1>", lambda e: register_page(app))

    def on_enter(e):
        link.configure(font=("Arial", 15, "bold", "underline"), text_color="#ff0055")
    def on_leave(e):
        link.configure(font=("Arial", 15, "bold"), text_color="#ff3385")
    link.bind("<Enter>", on_enter)
    link.bind("<Leave>", on_leave)