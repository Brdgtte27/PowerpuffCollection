import os
from tkinter import messagebox, Toplevel, StringVar
import customtkinter as ctk
from database import get_all_users, get_all_products, add_product, update_product, delete_product_db
from PIL import Image, ImageTk, ImageDraw

def admin_dashboard_page(app, username, logout_callback):
    # Clear window
    for widget in app.winfo_children():
        widget.destroy()

    # ---------------- SIDEBAR ----------------
    sidebar = ctk.CTkFrame(app, fg_color="#ff99cc", width=300, corner_radius=0)
    sidebar.pack(side="left", fill="y")

    main = ctk.CTkFrame(app, fg_color="white")
    main.pack(side="right", expand=True, fill="both")

    ctk.CTkLabel(
        sidebar,
        text="POWERPUFF",
        text_color="white",
        font=("Arial", 26, "bold")
    ).pack(pady=(20, 200))

    # ---------------- MAIN AREA ----------------
    right = ctk.CTkFrame(main, fg_color="white")
    right.pack(expand=True, fill="both", padx=20, pady=20)

    content_frame = ctk.CTkFrame(right, fg_color="white")
    content_frame.pack(expand=True, fill="both")

    # ---------------- ADD/EDIT PRODUCT POPUP ----------------
    def add_edit_product(product=None):
        popup = Toplevel(app)
        popup.title("Add Product" if product is None else "Edit Product")
        popup.resizable(False, False)

        # ----------------- LEFT AND VERTICAL CENTER POPUP -----------------
        window_width = 420
        window_height = 820
        x = 800
        y = 130
        popup.geometry(f"{window_width}x{window_height}+{x}+{y}")
        popup.configure(bg="white")

        # Make popup disappear if clicking outside
        def close_if_click_outside(event):
            if not (popup.winfo_x() <= event.x_root <= popup.winfo_x() + popup.winfo_width() and
                    popup.winfo_y() <= event.y_root <= popup.winfo_y() + popup.winfo_height()):
                popup.destroy()

        # Bind to all clicks on root
        app.bind("<Button-1>", close_if_click_outside)

        # Ensure popup stays on top and modal-like
        popup.grab_set()
        popup.focus_force()

        # Unbind when popup closes
        def on_close():
            app.unbind("<Button-1>")
            popup.destroy()

        popup.protocol("WM_DELETE_WINDOW", on_close)

        fields = {}
        labels = ["Name", "Price", "Stock", "Image Filename"]
        defaults = [
            "" if product is None else product.get("name", ""),
            "" if product is None else str(product.get("price", "")),
            "" if product is None else str(product.get("stock", "")),  # stock blank for new
            "default.png" if product is None else product.get("img", "default.png")
        ]

        # ------ NORMAL FIELDS ------
        for label_text, default in zip(labels, defaults):
            ctk.CTkLabel(
                popup, text=label_text, font=("Arial", 14, "bold"), text_color="#ff3399"
            ).pack(anchor="w", padx=20, pady=(10, 0))

            entry = ctk.CTkEntry(
                popup,
                width=350,
                font=("Arial", 14),
                placeholder_text=f"Enter {label_text}",
                placeholder_text_color="#ff99c2",
                border_color="#ff66aa",
                fg_color="white"
            )
            entry.pack(padx=20, pady=5, fill="x")

            if default != "":
                entry.insert(0, default)

            # prevent conflict with "description"
            fields[label_text.lower().replace(" ", "_")] = entry

        # ------------ DESCRIPTION (BIGGER TEXT BOX) -------------
        ctk.CTkLabel(
            popup, text="Description", font=("Arial", 14, "bold"), text_color="#ff3399"
        ).pack(anchor="w", padx=20, pady=(10, 0))

        desc_box = ctk.CTkTextbox(
            popup,
            width=350,
            height=140,
            font=("Arial", 13),
            fg_color="white",
            border_color="#ff66aa",
            border_width=2
        )
        desc_box.pack(padx=20, pady=5)

        if product is not None:
            desc_box.insert("1.0", product.get("description", ""))

        fields["description"] = desc_box  # correct input assignment

        # ---------------- CATEGORY DROPDOWN ----------------
        ctk.CTkLabel(
            popup, text="Category", font=("Arial", 14, "bold"), text_color="#ff3399"
        ).pack(anchor="w", padx=20, pady=(15, 5))

        category_var = StringVar(value="Base" if product is None else product.get("category", "Base"))

        category_dropdown = ctk.CTkOptionMenu(
            popup, values=["Base", "Lip", "Eyes", "Others"], variable=category_var,
            width=350, height=35, fg_color="#ffccdd", button_color="#ff66aa", text_color="black",
            button_hover_color="#ff3385", dropdown_fg_color="white", dropdown_text_color="black"
        )
        category_dropdown.pack(padx=20, pady=(0, 20), fill="x")

        # ---------------- SAVE FUNCTION ----------------
        def save():
            name = fields["name"].get().strip()
            price = fields["price"].get().strip()
            stock = fields["stock"].get().strip()
            desc = fields["description"].get("1.0", "end").strip()
            img = fields["image_filename"].get().strip()
            category = category_var.get()

            if not name or not price or not stock:
                messagebox.showerror("Error", "Name, Price, and Stock are required!")
                return

            try:
                price = float(price)
            except ValueError:
                messagebox.showerror("Error", "Price must be a number!")
                return

            try:
                stock = int(stock)
            except ValueError:
                messagebox.showerror("Error", "Stock must be an integer!")
                return

            if product is None:
                add_product(name, category, price, img, stock, desc)
                messagebox.showinfo("Added", f"{name} added successfully!")
            else:
                update_product(product["name"], name, category, price, img, stock, desc)
                messagebox.showinfo("Updated", f"{name} updated successfully!")

            popup.destroy()
            show_inventory()

        ctk.CTkButton(
            popup,
            text="💾 Save",
            font=("Arial", 14, "bold"),
            fg_color="#ff66aa",
            text_color="white",
            hover_color="#ff3385",
            width=190,
            height=30,
            command=save
        ).pack(pady=(10, 20))

    # ---------------- DELETE PRODUCT ----------------
    def delete_product_action(product):
        confirm = messagebox.askyesno("Confirm", f"Are you sure you want to delete {product['name']}?")
        if confirm:
            delete_product_db(product["id"])
            messagebox.showinfo("Deleted", f"{product['name']} removed successfully!")
            show_inventory()

    # ---------------- SHOW INVENTORY ----------------
    def show_inventory():
        for w in content_frame.winfo_children():
            w.destroy()

        # ---------------- HEADER ----------------
        ctk.CTkLabel(
            content_frame,
            text="Inventory",
            font=("Arial Black", 36, "bold"),
            text_color="#cc0066"
        ).pack(anchor="w", padx=20, pady=(0, 20))

        # ---------------- TOP FRAME: SEARCH + CATEGORY + ADD ----------------
        top_frame = ctk.CTkFrame(content_frame, fg_color="white")
        top_frame.pack(fill="x", padx=20, pady=(0, 20))

        search_var = StringVar()
        category_var = StringVar(value="All")

        # --- Search Entry with Clear Button ---
        search_frame = ctk.CTkFrame(top_frame, fg_color="#ffe6f0", corner_radius=20, height=40, border_color="#ff99cc",border_width=2)
        search_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)

        search_entry = ctk.CTkEntry(
            search_frame,
            width=1,
            height=30,
            corner_radius=20,
            font=("Arial", 14),
            fg_color="#ffe6f0",
            border_width=0,
            textvariable=search_var
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))

        # Clear (×) Button
        def clear_search():
            search_var.set("")
            remove_placeholder(None)

        clear_btn = ctk.CTkButton(
            search_frame,
            text="×",
            width=20,
            height=30,
            fg_color="#ffe6f0",  # same as entry
            hover_color="#ffe6f0",  # disable hover
            text_color="gray",  # same as placeholder
            font=("Arial", 16, "bold"),
            corner_radius=30,  # round like entry
            command=clear_search
        )
        clear_btn.pack(side="right", padx=10, pady=5)

        # --- Placeholder Handling ---
        placeholder_active = True

        def set_placeholder(event=None):
            nonlocal placeholder_active
            if search_entry.get().strip() == "":
                search_entry.delete(0, "end")
                search_entry.insert(0, "Search products...")
                search_entry.configure(text_color="gray")
                placeholder_active = True

        def remove_placeholder(event):
            nonlocal placeholder_active
            if placeholder_active:
                search_entry.delete(0, "end")
                search_entry.configure(text_color="black")
                placeholder_active = False

        search_entry.bind("<FocusIn>", remove_placeholder)
        search_entry.bind("<FocusOut>", set_placeholder)
        set_placeholder()

        # --- Category Dropdown with Border ---
        ctk.CTkLabel(top_frame, text="Categories: ", font=("Arial", 16, "bold"), text_color="black").pack(side="left",
                                                                                                          padx=(0, 5))

        category_var = ctk.StringVar(value="All")

        ctk.CTkComboBox(
            top_frame,
            values=["All", "Base", "Lip", "Eyes", "Others"],
            variable=category_var,
            width=220,
            height=40,
            fg_color="#ffe6f2",
            button_color="#ff66aa",
            border_color="#ff66aa",
            dropdown_fg_color="white",
            border_width=2,
            state="readonly"  # prevents typing
        ).pack(side="left", padx=(0, 10))

        # --- Add Product Button ---
        ctk.CTkButton(
            top_frame,
            text="+ Add Product",
            fg_color="#ff66aa",
            text_color="white",
            hover_color="#ff3385",
            width=200,
            height=40,
            command=lambda: add_edit_product()
        ).pack(side="left", padx=10)

        # ---------------- PRODUCT GRID ----------------
        grid_frame = ctk.CTkFrame(content_frame, fg_color="white")
        grid_frame.pack(fill="both", expand=True, padx=20, pady=10)

        current_page = 1
        items_per_page = 8

        def load_grid():
            nonlocal current_page
            for w in grid_frame.winfo_children():
                w.destroy()

            # ---- Filter Products ----
            s_text = search_var.get().lower().strip()
            if placeholder_active:
                s_text = ""
            cat = category_var.get()

            all_products = get_all_products()

            filtered = [
                p for p in all_products
                if (s_text in p["name"].lower()) and (cat == "All" or p["category"] == cat)
            ]

            total_items = len(filtered)
            total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)

            # Fix invalid pages
            if current_page > total_pages:
                current_page = total_pages
            if current_page < 1:
                current_page = 1

            start = (current_page - 1) * items_per_page
            end = start + items_per_page
            page_items = filtered[start:end]

            # ---- Fixed Grid Settings ----
            columns = 4
            rows = 2  # ALWAYS 2 rows → 8 items per page
            total_slots = rows * columns  # = 8

            box_width = 260
            box_height = 270

            image_refs = []

            # Equal column weights
            for c in range(columns):
                grid_frame.grid_columnconfigure(c, weight=1)

            # ---- ALWAYS create 8 boxes (same structure every page) ----
            for i in range(total_slots):
                row = i // columns
                col = i % columns

                product = page_items[i] if i < len(page_items) else None

                # Fixed Size Box
                box = ctk.CTkFrame(
                    grid_frame,
                    width=box_width,
                    height=box_height,
                    corner_radius=7,
                    border_width=1,
                    border_color="#ffb3d9" if product else "white",
                    fg_color="#ffe6f2" if product else "white"
                )
                box.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
                box.grid_propagate(False)
                box.pack_propagate(False)

                # Skip content if no product
                if not product:
                    continue

                # ---- Top Info ----
                top_info = ctk.CTkFrame(box, fg_color="#ffe6f2")
                top_info.pack(fill="x", pady=(5, 0), padx=10)

                ctk.CTkLabel(top_info, text=f"Stock: {product['stock']}",
                             font=("Arial", 12), text_color="gray").pack(side="left")

                ctk.CTkLabel(top_info, text=f"Category: {product['category']}",
                             font=("Arial", 12), text_color="gray").pack(side="right")

                # ---- Image ----
                img_path = os.path.join("pics", product.get("img", "default.png"))
                if not os.path.isfile(img_path):
                    img_path = os.path.join("pics", "default.png")
                try:
                    pil_img = Image.open(img_path).resize((160, 150))
                    img = ImageTk.PhotoImage(pil_img)
                    image_refs.append(img)
                except:
                    img = None

                if img:
                    img_label = ctk.CTkLabel(box, image=img, text="")
                    img_label.image = img
                    img_label.pack(pady=(5, 5))

                # ---- Name & Price ----
                ctk.CTkLabel(box, text=product["name"],
                             font=("Arial", 16), text_color="#cc0066").pack()
                ctk.CTkLabel(box, text=f"₱{product['price']}",
                             font=("Arial", 14, "bold"), text_color="black").pack()

                # ---- Buttons ----
                btns = ctk.CTkFrame(box, fg_color="#ffe6f2")
                btns.pack(pady=8)
                ctk.CTkButton(
                    btns, text="Edit", width=100, height=30,
                    fg_color="#ff66aa", text_color="white",
                    hover_color="#ff3385",
                    command=lambda p=product: add_edit_product(p)
                ).pack(side="left", padx=5)

                ctk.CTkButton(
                    btns, text="Delete", width=100, height=30,
                    fg_color="#cc0066", text_color="white",
                    hover_color="#ff007f",
                    command=lambda p=product: delete_product_action(p)
                ).pack(side="left", padx=5)

            # ---- Pagination Row ----
            pagination = ctk.CTkFrame(grid_frame, fg_color="white")
            pagination.grid(row=rows, column=0, columnspan=columns, pady=15)

            # Center the pagination frame
            pagination.grid_columnconfigure((0, 1, 2), weight=1)

            def prev():
                nonlocal current_page
                if current_page > 1:
                    current_page -= 1
                    load_grid()

            def next_page():
                nonlocal current_page
                if current_page < total_pages:
                    current_page += 1
                    load_grid()

            # Prev Button
            ctk.CTkButton(
                pagination,
                text="⟨  Prev",
                width=100,
                fg_color="#ff99cc" if current_page > 1 else "#ffd6e8",
                text_color="white" if current_page > 1 else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page > 1 else "disabled",
                command=prev
            ).grid(row=0, column=0, padx=10)

            # Page Indicator
            ctk.CTkLabel(
                pagination,
                text=f"Page {current_page} of {total_pages}",
                font=("Arial", 16, "bold"),
                text_color="#cc0066"
            ).grid(row=0, column=1, padx=10)

            # Next Button
            ctk.CTkButton(
                pagination,
                text="Next  ⟩",
                width=100,
                fg_color="#ff99cc" if current_page < total_pages else "#ffd6e8",
                text_color="white" if current_page < total_pages else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page < total_pages else "disabled",
                command=next_page
            ).grid(row=0, column=2, padx=10)

        # Trace search and category changes
        search_var.trace_add("write", lambda *_: load_grid())
        category_var.trace_add("write", lambda *_: load_grid())

        # Initial load
        load_grid()

    # ---------------- VIEW USERS ----------------
    def view_users():
        for w in content_frame.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            content_frame,
            text="Registered Users",
            font=("Arial Black", 36, "bold"),
            text_color="#cc0066"
        ).pack(anchor="w", padx=20, pady=(10, 10))

        # ----------- Top Controls (Search Bar Only) -----------
        top_frame = ctk.CTkFrame(content_frame, fg_color="white")
        top_frame.pack(fill="x", padx=20, pady=(0, 10))

        search_var = StringVar()

        # --- Search Frame ---
        search_frame = ctk.CTkFrame(
            top_frame,
            fg_color="#ffe6f0",
            corner_radius=20,
            height=40,
            border_color="#ff99cc",
            border_width=2
        )
        search_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)

        search_entry = ctk.CTkEntry(
            search_frame,
            width=1,
            height=30,
            corner_radius=20,
            font=("Arial", 14),
            fg_color="#ffe6f0",
            border_width=0,
            textvariable=search_var
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))

        # Clear Button
        def clear_search():
            search_var.set("")
            remove_placeholder(None)

        clear_btn = ctk.CTkButton(
            search_frame,
            text="×",
            width=20,
            height=30,
            fg_color="#ffe6f0",
            hover_color="#ffe6f0",
            text_color="gray",
            font=("Arial", 16, "bold"),
            corner_radius=30,
            command=clear_search
        )
        clear_btn.pack(side="right", padx=10, pady=5)

        # --- Placeholder Handling ---
        placeholder_active = True

        def set_placeholder(event=None):
            nonlocal placeholder_active
            if search_entry.get().strip() == "":
                search_entry.delete(0, "end")
                search_entry.insert(0, "Search users...")
                search_entry.configure(text_color="gray")
                placeholder_active = True

        def remove_placeholder(event):
            nonlocal placeholder_active
            if placeholder_active:
                search_entry.delete(0, "end")
                search_entry.configure(text_color="black")
                placeholder_active = False

        search_entry.bind("<FocusIn>", remove_placeholder)
        search_entry.bind("<FocusOut>", set_placeholder)
        set_placeholder()

        # ----------- Table Container -----------
        table_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        headers = [
            "ID", "Full Name", "Email", "Phone Number", "City",
            "Province", "Barangay", "Postal Code", "Action"
        ]

        current_page = 1
        items_per_page = 14  # same as product grid
        total_users_var = StringVar(value="Total Users: 0")

        # ----------- LOAD TABLE -----------
        def load_table():
            nonlocal current_page
            for w in table_frame.winfo_children():
                w.destroy()

            users = get_all_users()

            # --- Filter search ---
            s = search_var.get().lower().strip()
            if placeholder_active:
                s = ""

            filtered = []
            for u in users:
                full_name = f"{u.get('first_name', '')} {u.get('last_name', '')}".lower()
                fields = [
                    str(u.get("id", "")).lower(),
                    full_name,
                    str(u.get("email", "")).lower(),
                    str(u.get("phone", "")).lower(),
                    str(u.get("city", "")).lower(),
                    str(u.get("province", "")).lower(),
                    str(u.get("barangay", "")).lower(),
                    str(u.get("postal_code", "")).lower()
                ]
                if any(s in field for field in fields):
                    filtered.append(u)

            total_users_var.set(f"Total Users: {len(filtered)}")

            total_items = len(filtered)
            total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)
            if current_page > total_pages:
                current_page = total_pages
            if current_page < 1:
                current_page = 1

            start = (current_page - 1) * items_per_page
            end = start + items_per_page
            page_data = filtered[start:end]

            # ----------- HEADERS -----------
            for col, header in enumerate(headers):
                h = ctk.CTkLabel(
                    table_frame,
                    text=header,
                    font=("Arial", 18, "bold"),
                    text_color="white",
                    fg_color="#ff66aa",
                    corner_radius=5
                )
                h.grid(row=0, column=col, sticky="nsew", padx=1, pady=1, ipadx=10, ipady=10)
                table_frame.grid_columnconfigure(col, weight=1)

            # Keep references to images to prevent garbage collection
            profile_imgs = []

            # ----------- ROWS -----------
            for row, user in enumerate(page_data, start=1):
                full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
                vals = [
                    user.get("id", ""),
                    full_name,
                    user.get("email", ""),
                    user.get("phone", ""),
                    user.get("city", ""),
                    user.get("province", ""),
                    user.get("barangay", ""),
                    user.get("postal_code", "")
                ]

                bg_color = "#ffd6e6" if row % 2 == 0 else "#ffe6f2"

                for col, value in enumerate(vals):
                    if headers[col] == "Email":
                        cell = ctk.CTkFrame(table_frame, fg_color=bg_color)
                        cell.grid(row=row, column=col, sticky="nsew", padx=1, pady=1)
                        inner = ctk.CTkFrame(cell, fg_color=bg_color)
                        inner.grid(row=0, column=0)

                        def load_circle(path, size=30):
                            default_img = os.path.join("pics", "unknown.jpg")
                            path = path if path and os.path.exists(path) else default_img
                            img = Image.open(path).resize((size, size)).convert("RGBA")
                            mask = Image.new("L", (size, size), 0)
                            draw = ImageDraw.Draw(mask)
                            draw.ellipse((0, 0, size, size), fill=255)
                            img.putalpha(mask)
                            return ImageTk.PhotoImage(img)

                        img_path = user.get("profile_img", "")
                        profile_img = load_circle(img_path)
                        profile_imgs.append(profile_img)
                        img_label = ctk.CTkLabel(inner, image=profile_img, text="")
                        img_label.pack(side="left", padx=(0, 6))
                        email_label = ctk.CTkLabel(
                            inner, text=value, font=("Arial", 16),
                            text_color="#cc0066", fg_color=bg_color
                        )
                        email_label.pack(side="left")
                    else:
                        ctk.CTkLabel(
                            table_frame,
                            text=value,
                            font=("Arial", 16),
                            text_color="#cc0066",
                            fg_color=bg_color,
                            corner_radius=5
                        ).grid(row=row, column=col, sticky="nsew", padx=1, pady=1, ipadx=10, ipady=7)

                # ----------- DELETE BUTTON -----------
                def delete_this_user(uid=user["id"]):
                    confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this user?")
                    if confirm:
                        success = delete_user(uid)
                        if success:
                            messagebox.showinfo("Success", "User deleted successfully!")
                            load_table()
                        else:
                            messagebox.showerror("Error", "Failed to delete user.")

                delete_btn = ctk.CTkButton(
                    table_frame,
                    text="Delete",
                    fg_color="#ff4d6d",
                    hover_color="#d90429",
                    text_color="white",
                    width=80,
                    corner_radius=10,
                    command=delete_this_user
                )
                delete_btn.grid(row=row, column=len(headers) - 1, padx=5, pady=5)

            # ----------- BOTTOM CONTROLS -----------
            bottom_frame = ctk.CTkFrame(table_frame, fg_color="white")
            bottom_frame.grid(row=20, column=0, columnspan=len(headers), pady=10, sticky="ew")
            bottom_frame.grid_columnconfigure(0, weight=1)
            bottom_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                bottom_frame, textvariable=total_users_var,
                font=("Arial", 16, "bold"),
                text_color="#cc0066"
            ).grid(row=0, column=0, sticky="w", padx=10)

            pag_frame = ctk.CTkFrame(bottom_frame, fg_color="white")
            pag_frame.grid(row=0, column=1, sticky="e")
            pag_frame.grid_columnconfigure((0, 1, 2), weight=1)

            def prev():
                nonlocal current_page
                if current_page > 1:
                    current_page -= 1
                    load_table()

            def nextp():
                nonlocal current_page
                if current_page < total_pages:
                    current_page += 1
                    load_table()

            ctk.CTkButton(
                pag_frame, text="⟨  Prev", width=100,
                fg_color="#ff99cc" if current_page > 1 else "#ffd6e8",
                text_color="white" if current_page > 1 else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page > 1 else "disabled",
                command=prev
            ).grid(row=0, column=0, padx=5)

            ctk.CTkLabel(
                pag_frame, text=f"Page {current_page} of {total_pages}",
                font=("Arial", 16, "bold"), text_color="#cc0066"
            ).grid(row=0, column=1, padx=5)

            ctk.CTkButton(
                pag_frame, text="Next  ⟩", width=100,
                fg_color="#ff99cc" if current_page < total_pages else "#ffd6e8",
                text_color="white" if current_page < total_pages else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page < total_pages else "disabled",
                command=nextp
            ).grid(row=0, column=2, padx=5)

        # Autorun when typing
        search_var.trace_add("write", lambda *_: load_table())
        load_table()

    def view_orders():
        for w in content_frame.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            content_frame,
            text="All Orders",
            font=("Arial Black", 36, "bold"),
            text_color="#cc0066"
        ).pack(anchor="w", padx=20, pady=(0, 20))

        # ===== ORDERS TABLE FRAME =====
        table_frame = ctk.CTkFrame(content_frame, fg_color="white", corner_radius=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        orders = get_all_orders()  # <-- Make sure you have this function in database.py

        # Table Headers
        headers = ["Order ID", "User Email", "Product", "Quantity", "Total Price", "Status"]
        for col, header in enumerate(headers):
            ctk.CTkLabel(
                table_frame,
                text=header,
                font=("Arial Black", 15),
                text_color="#cc0066"
            ).grid(row=0, column=col, padx=10, pady=10)

        # Table Rows
        for r, order in enumerate(orders, start=1):
            ctk.CTkLabel(table_frame, text=order["order_id"]).grid(row=r, column=0, padx=10, pady=5)
            ctk.CTkLabel(table_frame, text=order["email"]).grid(row=r, column=1, padx=10, pady=5)
            ctk.CTkLabel(table_frame, text=order["product"]).grid(row=r, column=2, padx=10, pady=5)
            ctk.CTkLabel(table_frame, text=order["quantity"]).grid(row=r, column=3, padx=10, pady=5)
            ctk.CTkLabel(table_frame, text=f"₱{order['total']:.2f}").grid(row=r, column=4, padx=10, pady=5)
            ctk.CTkLabel(table_frame, text=order["status"]).grid(row=r, column=5, padx=10, pady=5)
    # ---------------- SIDEBAR BUTTONS ----------------
    ctk.CTkButton(
            sidebar, text="      📦   Inventory",
            command=show_inventory, fg_color="#ff99cc",
            hover_color="#ff66aa", text_color="white",
            width=300, height=60, corner_radius=0,
            font=("Arial", 25, "bold"), anchor="w"
        ).pack(pady=7)

    ctk.CTkButton(
            sidebar, text="      👤   View Users",
            command=view_users, fg_color="#ff99cc",
            hover_color="#ff66aa", text_color="white",
            width=300, height=60, corner_radius=0,
            font=("Arial", 25, "bold"), anchor="w"
        ).pack(pady=7)

    ctk.CTkButton(
            sidebar, text="      📑   View Orders",
            command=view_orders, fg_color="#ff99cc",
            hover_color="#ff66aa", text_color="white",
            width=300, height=60, corner_radius=0,
            font=("Arial", 25, "bold"), anchor="w"
    ).pack(pady=7)

        # ---------------- LOGOUT WITH CONFIRMATION ----------------
    def confirm_logout():
            if messagebox.askyesno("Confirm Logout", "Do you want to logout?"):
                logout_callback()  # Proceed to logout

    ctk.CTkButton(
            sidebar, text="      🔓   Logout",
            command=confirm_logout, fg_color="#ff99cc",
            hover_color="#ff66aa", text_color="white",
            width=300, height=60, corner_radius=0,
            font=("Arial", 25, "bold"), anchor="w"
        ).pack(side="bottom", pady=0)

        # Show default panel
    show_inventory()
