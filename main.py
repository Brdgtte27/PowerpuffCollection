import customtkinter as ctk
from register_login import register_page
from database import init_db

init_db()
import os
print("Database path:", os.path.abspath("ecommerce.db"))
app = ctk.CTk()
app.title("E-Commerce System")
screen_width = app.winfo_screenwidth()
screen_height = app.winfo_screenheight()
app.geometry(f"{screen_width}x{screen_height}+0+0")
app.after(10, lambda: app.state("zoomed"))
app.configure(fg_color="white")
register_page(app)
app.mainloop()

from database import get_orders_by_user_full

