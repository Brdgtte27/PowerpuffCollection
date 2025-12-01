import customtkinter as ctk
import re
from tkinter import messagebox
from tkcalendar import Calendar, DateEntry
from datetime import datetime
from tkinter import Toplevel
from PIL import Image, ImageTk, ImageDraw
import os
import threading
import time
from database import get_all_products, add_order_full, get_orders_by_user_full, update_order_status, find_user_by_email, \
    update_user_profile, update_user_profile_with_img


def is_profile_complete(username):
    user = find_user_by_email(username)
    if not user:
        return False

    # Required fields, street_address is now optional
    required_fields = [
        user.get("full_name") or (user.get("first_name") and user.get("last_name")),
        user.get("age"),
        user.get("phone"),
        user.get("email"),
        user.get("birthday"),
        user.get("province"),
        user.get("city"),
        user.get("barangay"),
        user.get("postal_code"),
        # street_address is optional, so not included here
    ]

    # Check if any required field is None, empty string, or whitespace
    return all(field and str(field).strip() != "" for field in required_fields)

# CART ITEMS
cart_items = []

# Add product to cart (if already exists, increase quantity)
def add_to_cart(product):
    global cart_items
    for item in cart_items:
        if item['name'] == product['name']:
            item['quantity'] += 1
            return
    product_copy = product.copy()
    product_copy['quantity'] = 1
    cart_items.append(product_copy)

# Remove product from cart (decrease quantity or remove entirely)
def remove_from_cart(product_name):
    for item in cart_items:
        if item['name'] == product_name:
            item['quantity'] -= 1
            if item['quantity'] <= 0:
                cart_items.remove(item)
            return


# Display cart in a given frame
def display_cart(cart_frame):
    # Clear previous widgets
    for widget in cart_frame.winfo_children():
        widget.destroy()


    if not cart_items:
        ctk.CTkLabel(cart_frame, text="Your cart is empty").grid(row=0, column=0)
        return


    # Create table headers
    ctk.CTkLabel(cart_frame, text="Product").grid(row=0, column=0, padx=5, pady=2)
    ctk.CTkLabel(cart_frame, text="Price").grid(row=0, column=1, padx=5, pady=2)
    ctk.CTkLabel(cart_frame, text="Quantity").grid(row=0, column=2, padx=5, pady=2)
    ctk.CTkLabel(cart_frame, text="Total").grid(row=0, column=3, padx=5, pady=2)


    total_price = 0
    for idx, item in enumerate(cart_items, start=1):
        item_total = item['price'] * item['quantity']
        total_price += item_total


        ctk.CTkLabel(cart_frame, text=item['name']).grid(row=idx, column=0, padx=5, pady=2)
        ctk.CTkLabel(cart_frame, text=f"₱{item['price']}").grid(row=idx, column=1, padx=5, pady=2)
        ctk.CTkLabel(cart_frame, text=item['quantity']).grid(row=idx, column=2, padx=5, pady=2)
        ctk.CTkLabel(cart_frame, text=f"₱{item_total}").grid(row=idx, column=3, padx=5, pady=2)


    # Show total at the bottom
    ctk.CTkLabel(cart_frame, text=f"Total: ₱{total_price}").grid(row=len(cart_items)+1, column=0, columnspan=4, pady=10)




# Categories
categories = ["Base", "Lip", "Eyes", "Others"]


def dashboard_page(app, username, logout_callback):
    for widget in app.winfo_children():
        widget.destroy()


    sidebar = ctk.CTkFrame(app, fg_color="#ff99cc", width=300, corner_radius=0)
    sidebar.pack(side="left", fill="y")


    main = ctk.CTkFrame(app, fg_color="white")
    main.pack(side="right", expand=True, fill="both")


    ctk.CTkLabel(
        sidebar,
        text="POWERPUFF",
        text_color="white",
        font=("Arial", 26, "bold")
    ).pack(pady=(20, 170))


    # ================= PROFILE PAGE =================
    def show_profile():
        for widget in main.winfo_children():
            widget.destroy()


        user = find_user_by_email(username)
        if not user:
            messagebox.showerror("Error", "User not found.")
            return


        # ================= HEADER =================
        ctk.CTkLabel(main, text="My Profile", font=("Arial Black", 36, "bold"),
                     text_color="#cc0066", anchor="w").pack(anchor="w", padx=60, pady=(40, 20))


        content = ctk.CTkFrame(main, fg_color="white")
        content.pack(fill="both", expand=True, padx=60, pady=10)
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)


        # ================= LEFT PANEL =================
        left = ctk.CTkFrame(content, fg_color="white", border_color="#ff66aa",
                            border_width=3, corner_radius=10, width=250, height=400)
        left.grid(row=0, column=0, sticky="n", padx=(0, 40), pady=10)
        left.grid_propagate(False)
        left.pack_propagate(False)


        # Function to load circular profile image
        def load_circle_image(path, size=180):
            try:
                img = Image.open(path).resize((size, size)).convert("RGBA")
                mask = Image.new("L", (size, size), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, size, size), fill=255)
                img.putalpha(mask)
                return ImageTk.PhotoImage(img)
            except:
                return None


        default_img = os.path.join("pics", "unknown.jpg")
        image_path = user.get("profile_img") or default_img
        if not os.path.exists(image_path):
            image_path = default_img


        # Profile Image Frame
        img_frame = ctk.CTkFrame(left, fg_color="white")
        img_frame.pack(pady=(27, 7))
        photo = load_circle_image(image_path)
        img_label = ctk.CTkLabel(img_frame, image=photo, text="")
        img_label.image = photo
        img_label.pack()


        # Full Name
        full_name = f"{user['first_name']} {user['last_name']}".strip()
        ctk.CTkLabel(left, text=full_name, font=("Arial Black", 17, "bold"),
                     text_color="black").pack(pady=(5, 15))


        # Upload Picture Button
        def upload_picture():
            from tkinter.filedialog import askopenfilename
            path = askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
            if not path:
                return


            update_user_profile_with_img(user["email"], path)
            new_img = load_circle_image(path)
            if new_img:
                img_label.configure(image=new_img)
                img_label.image = new_img


        ctk.CTkButton(left, text="Upload Picture", fg_color="#ff66aa", hover_color="#ff3385",
                      text_color="white", width=200, height=40, corner_radius=10,
                      command=upload_picture).pack(pady=(0, 20))


        # Contact Information
        ctk.CTkLabel(left, text="CONTACT INFORMATION", font=("Arial", 14, "bold"),
                     text_color="#cc0066").pack(anchor="w", padx=25)
        email_label = ctk.CTkLabel(left, text=f"📧 {user['email']}", font=("Arial", 14), text_color="black")
        email_label.pack(anchor="w", padx=25, pady=(5, 0))
        phone_label = ctk.CTkLabel(left, text=f"📞 {user.get('phone', '')}", font=("Arial", 14), text_color="black")
        phone_label.pack(anchor="w", padx=25, pady=(0, 20))


        # ================= RIGHT PANEL =================
        right = ctk.CTkFrame(content, fg_color="white", border_color="#ff66aa",
                             border_width=3, corner_radius=10, width=850, height=700)
        right.grid(row=0, column=1, sticky="nsew", pady=10)
        right.grid_propagate(True)


        form = ctk.CTkFrame(right, fg_color="white")
        form.pack(padx=30, pady=20, fill="both", expand=True)
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)


        # ================= HELPER TO ADD FIELDS =================
        def add_field(parent, label, value="", is_combo=False, combo_values=None, combo_var=None):
            wrapper = ctk.CTkFrame(parent, fg_color="white")
            wrapper.pack(fill="x", pady=8)


            # Label sa ibabaw
            ctk.CTkLabel(wrapper, text=label, font=("Arial", 14, "bold"),
                         text_color="#cc0066").pack(anchor="w")


            # If combo box
            if is_combo:
                combo = ctk.CTkComboBox(
                    wrapper,
                    values=combo_values or [],
                    variable=combo_var,
                    width=400, height=38,
                    fg_color="#ffe6f2",
                    border_color="#ff66aa",  # pink border
                    border_width=2,
                    dropdown_fg_color="white",
                    dropdown_text_color="black",  # black text
                    button_color="#ff66aa",  # dropdown button color (pink)
                    button_hover_color="#ff3385"
                )
                combo.pack(fill="x")
                return combo


            # If birthday, use DateEntry calendar
            if label.lower() == "birthday":
                try:
                    date_val = datetime.strptime(value, "%Y-%m-%d") if value else datetime.today()
                except:
                    date_val = datetime.today()

                # Wrapper frame with pink background and border
                entry_wrapper = ctk.CTkFrame(
                    wrapper,
                    fg_color="#ffe6f2",  # pink like other CTkEntry
                    border_color="#ff66aa",  # border color like other CTkEntry
                    border_width=2,
                    height=38
                )
                entry_wrapper.pack(fill="x")

                # DateEntry inside wrapper
                date_entry = DateEntry(
                    entry_wrapper,
                    width=17,
                    background="#ff66aa",  # calendar popup background
                    foreground="white",  # calendar popup text
                    borderwidth=0,  # remove default border
                    year=date_val.year,
                    month=date_val.month,
                    day=date_val.day,
                    date_pattern="yyyy-mm-dd",
                    font=("Arial", 14)
                )
                date_entry.pack(fill="both", expand=True, padx=2, pady=2)  # expand to fill wrapper

                return date_entry


            # Normal entry
            entry = ctk.CTkEntry(
                wrapper, width=400, height=38,
                fg_color="#ffe6f2",
                border_color="#ff66aa",  # pink border
                border_width=2,
                text_color="black",  # black text
                placeholder_text_color="gray"
            )
            entry.insert(0, value or "")
            entry.pack(fill="x")
            return entry


        # Columns
        col1 = ctk.CTkFrame(form, fg_color="white")
        col1.grid(row=0, column=0, padx=10, pady=5, sticky="n")
        col2 = ctk.CTkFrame(form, fg_color="white")
        col2.grid(row=0, column=1, padx=10, pady=5, sticky="n")


        # Left Column Fields
        fname_entry = add_field(col1, "Full Name", full_name)
        age_entry = add_field(col1, "Age", str(user.get("age", "")))
        phone_entry = add_field(col1, "Phone Number", user.get("phone", ""))
        email_entry = add_field(col1, "Email Account", user.get("email", ""))
        birthday_entry = add_field(col1, "Birthday", user.get("birthday", ""))


        # Right Column Fields with Province → City → Barangay
        # ---------------- FULL PH PROVINCES, CITIES, BARANGAYS ----------------
        # NOTE: For simplicity, I'm only including major cities per province;
        # you can expand barangays per city if needed. Full list is huge.


        provinces_cities = {
            "Abra": ["Bangued", "Boliney", "Bucay"],
            "Agusan del Norte": ["Butuan", "Cabadbaran"],
            "Agusan del Sur": ["Bayugan", "Sibagat", "San Francisco"],
            "Aklan": ["Kalibo", "Malay", "Nabas"],
            "Albay": ["Legazpi", "Tabaco", "Ligao"],
            "Antique": ["San Jose", "Sibalom", "Patnongon"],
            "Apayao": ["Kabugao", "Conner"],
            "Aurora": ["Baler", "Casiguran"],
            "Basilan": ["Isabela", "Lamitan", "Tipo-Tipo"],
            "Bataan": ["Balanga", "Dinalupihan", "Orani"],
            "Batanes": ["Basco", "Itbayat"],
            "Batangas": ["Batangas City", "Lipa", "Tanauan"],
            "Benguet": ["Baguio", "La Trinidad", "Tuba"],
            "Biliran": ["Naval", "Biliran"],
            "Bohol": ["Tagbilaran", "Carmen", "Tubigon"],
            "Bukidnon": ["Malaybalay", "Valencia", "Manolo Fortich"],
            "Bulacan": ["Malolos", "Meycauayan", "San Jose del Monte"],
            "Cagayan": ["Tuguegarao", "Aparri", "Cauayan"],
            "Camarines Norte": ["Daet", "Labo", "Capalonga"],
            "Camarines Sur": ["Naga", "Iriga", "Pasacao"],
            "Camiguin": ["Mambajao", "Mahinog"],
            "Capiz": ["Roxas", "Panay", "Dao"],
            "Catanduanes": ["Virac", "Baras"],
            "Cavite": ["Imus", "Bacoor", "Tagaytay"],
            "Cebu": ["Cebu City", "Lapu-Lapu", "Mandaue", "Danao"],
            "Cotabato": ["Kidapawan", "Midsayap", "Cotabato City"],
            "Davao de Oro": ["Nabunturan", "Monkayo"],
            "Davao del Norte": ["Tagum", "Panabo", "Samal"],
            "Davao del Sur": ["Davao City", "Digos", "Santa Cruz"],
            "Davao Occidental": ["Malita", "Santa Maria"],
            "Davao Oriental": ["Mati", "Baganga", "Boston"],
            "Dinagat Islands": ["San Jose", "Libjo"],
            "Eastern Samar": ["Borongan", "Balangkayan", "Salcedo"],
            "Guimaras": ["Jordan", "Nueva Valencia"],
            "Ifugao": ["Lagawe", "Kiangan"],
            "Ilocos Norte": ["Laoag", "Batac", "Paoay"],
            "Ilocos Sur": ["Vigan", "Candon", "Santa"],
            "Iloilo": ["Iloilo City", "Passi", "Dumangas"],
            "Isabela": ["Ilagan", "Cauayan", "Santiago"],
            "Kalinga": ["Tabuk", "Lubuagan"],
            "La Union": ["San Fernando", "Agoo", "Bauang"],
            "Laguna": ["Santa Rosa", "Calamba", "San Pablo", "Alaminos"],
            "Lanao del Norte": ["Iligan", "Tubod", "Kapatagan"],
            "Lanao del Sur": ["Marawi", "Bacolod-Kalawi"],
            "Leyte": ["Tacloban", "Ormoc", "Baybay"],
            "Maguindanao": ["Buluan", "Cotabato City", "Sultan Kudarat"],
            "Marinduque": ["Boac", "Mogpog"],
            "Masbate": ["Masbate City", "Cataingan"],
            "Metro Manila": ["Manila", "Quezon City", "Makati", "Pasig", "Taguig"],
            "Misamis Occidental": ["Ozamiz", "Tangub"],
            "Misamis Oriental": ["Cagayan de Oro", "El Salvador"],
            "Mountain Province": ["Bontoc", "Sagada"],
            "Negros Occidental": ["Bacolod", "Silay", "Victorias"],
            "Negros Oriental": ["Dumaguete", "Bais", "Tanjay"],
            "Northern Samar": ["Catarman", "Laoang"],
            "Nueva Ecija": ["Cabanatuan", "Gapan", "Palayan"],
            "Nueva Vizcaya": ["Bayombong", "Solano"],
            "Occidental Mindoro": ["Mamburao", "San Jose"],
            "Oriental Mindoro": ["Calapan", "Pinamalayan"],
            "Palawan": ["Puerto Princesa", "El Nido", "Roxas"],
            "Pampanga": ["San Fernando", "Angeles", "Mabalacat"],
            "Pangasinan": ["Lingayen", "Dagupan", "Urdaneta"],
            "Quezon": ["Lucena", "Tayabas", "Sariaya"],
            "Quirino": ["Cabugao", "Diffun"],
            "Rizal": ["Antipolo", "Cainta", "Tanay"],
            "Romblon": ["Romblon", "Odiongan", "San Agustin"],
            "Samar": ["Catbalogan", "Calbayog"],
            "Sarangani": ["Alabel", "Glan"],
            "Siquijor": ["Siquijor", "Larena", "Lazi"],
            "Sorsogon": ["Sorsogon City", "Bulusan", "Irosin"],
            "South Cotabato": ["Koronadal", "Santo Niño"],
            "Southern Leyte": ["Maasin", "Sogod"],
            "Sultan Kudarat": ["Tacurong", "Isulan"],
            "Sulu": ["Jolo", "Indanan", "Patikul"],
            "Surigao del Norte": ["Surigao", "Placer"],
            "Surigao del Sur": ["Tandag", "Bislig"],
            "Tarlac": ["Tarlac City", "Concepcion", "Paniqui"],
            "Tawi-Tawi": ["Bongao", "Sapa-Sapa"],
            "Zambales": ["Iba", "Olongapo", "Castillejos"],
            "Zamboanga del Norte": ["Dipolog", "Dapitan"],
            "Zamboanga del Sur": ["Pagadian", "Dumingag"],
            "Zamboanga Sibugay": ["Ipil", "Titay"]
        }


        # Sample barangays (for demonstration, not full PH list)
        city_barangays = {
            "San Pablo": [
                "Bagong Bayan II-A", "Bagong Pook VI-C",
                "Barangay I-A", "Barangay I-B",
                "Barangay II-A", "Barangay II-B", "Barangay II-C",
                "Barangay II-D", "Barangay II-E", "Barangay II-F",
                "Barangay III-A", "Barangay III-B", "Barangay III-C",
                "Barangay III-D", "Barangay III-E", "Barangay III-F",
                "Barangay IV-A", "Barangay IV-B", "Barangay IV-C",
                "Barangay V-A", "Barangay V-B", "Barangay V-C", "Barangay V-D",
                "Barangay VI-A", "Barangay VI-B", "Barangay VI-D", "Barangay VI-E",
                "Barangay VII-A", "Barangay VII-B", "Barangay VII-C", "Barangay VII-D", "Barangay VII-E",
                "Bautista", "Concepcion", "Del Remedio", "Dolores",
                "San Antonio 1", "San Antonio 2", "San Bartolome",
                "San Buenaventura", "San Crispin", "San Cristobal",
                "San Diego", "San Francisco", "San Gabriel", "San Gregorio",
                "San Ignacio", "San Isidro", "San Joaquin", "San Jose",
                "San Juan", "San Lorenzo", "San Lucas 1", "San Lucas 2",
                "San Marcos", "San Mateo", "San Miguel", "San Nicolas",
                "San Pedro", "San Rafael", "San Roque", "San Vicente",
                "Santa Ana", "Santa Catalina", "Santa Cruz", "Santa Elena",
                "Santa Felomina", "Santa Isabel", "Santa Maria", "Santa Maria Magdalena",
                "Santa Monica", "Santa Veronica", "Santiago I", "Santiago II",
                "Santisimo Rosario", "Santo Angel", "Santo Cristo", "Santo Niño",
                "Soledad", "Atisan"
            ],
            "Alaminos": [
                "Barangay I (Poblacion)", "Barangay II (Poblacion)", "Barangay III (Poblacion)",
                "Barangay IV (Poblacion)",
                "Del Carmen", "Palma", "San Agustin", "San Andres", "San Benito",
                "San Gregorio", "San Ildefonso", "San Juan", "San Miguel", "San Roque", "Santa Rosa"
            ]
        }


        province_var = ctk.StringVar(value=user.get("province", ""))
        city_var = ctk.StringVar(value=user.get("city", ""))
        barangay_var = ctk.StringVar(value=user.get("barangay", ""))


        province_entry = add_field(col2, "Province", is_combo=True,
                                   combo_values=list(provinces_cities.keys()),
                                   combo_var=province_var)


        city_entry = add_field(col2, "City", is_combo=True,
                               combo_values=provinces_cities.get(province_var.get(), []),
                               combo_var=city_var)


        barangay_entry = add_field(col2, "Barangay", is_combo=True,
                                   combo_values=city_barangays.get(city_var.get(), []),
                                   combo_var=barangay_var)


        postal_entry = add_field(col2, "Postal Code", user.get("postal_code", ""))
        street_entry = add_field(col2, "Street Address", user.get("address", ""))


        # Update cities when province changes
        def update_cities(*args):
            selected = province_var.get()
            city_entry.configure(values=provinces_cities.get(selected, []))
            city_var.set("")
            barangay_entry.configure(values=[])  # clear barangays
            barangay_var.set("")


        province_var.trace("w", update_cities)


        # Update barangays when city changes
        def update_barangays(*args):
            selected_city = city_var.get()
            barangay_entry.configure(values=city_barangays.get(selected_city, []))
            barangay_var.set("")


        city_var.trace("w", update_barangays)


        # ================= SAVE CHANGES =================
        def save_changes():
            # Get values
            full_name_val = fname_entry.get().strip()
            phone_val = phone_entry.get().strip()
            email_val = email_entry.get().strip()
            province_val = province_var.get().strip()
            city_val = city_var.get().strip()
            barangay_val = barangay_var.get().strip()
            postal_val = postal_entry.get().strip()


            # Check required fields
            if not full_name_val:
                messagebox.showerror("Error", "Full Name is required.")
                return
            if not phone_val:
                messagebox.showerror("Error", "Phone Number is required.")
                return
            if not email_val:
                messagebox.showerror("Error", "Email is required.")
                return
            if not province_val:
                messagebox.showerror("Error", "Province is required.")
                return
            if not city_val:
                messagebox.showerror("Error", "City is required.")
                return
            if not barangay_val:
                messagebox.showerror("Error", "Barangay is required.")
                return
            if not postal_val:
                messagebox.showerror("Error", "Postal Code is required.")
                return


            # ---------------- PHONE NUMBER AUTO +63 ----------------
            if not phone_val.startswith("+63"):
                # Remove leading zero if user typed 09xxxxxxxxx
                if phone_val.startswith("0") and len(phone_val) == 11:
                    phone_val = "+63" + phone_val[1:]
                else:
                    phone_val = "+63" + phone_val


            # ---------------- PHONE NUMBER VALIDATION ----------------
            phone_pattern = r'^\+63\d{10}$'  # +63 followed by 10 digits
            if not re.match(phone_pattern, phone_val):
                messagebox.showerror("Error", "Must enter a valid phone number.")
                return


            # Split full name
            parts = full_name_val.split(" ", 1)
            first_name_val = parts[0]
            last_name_val = parts[1] if len(parts) > 1 else ""


            # Update database
            update_user_profile(
                email_val,
                first_name=first_name_val,
                last_name=last_name_val,
                age=age_entry.get(),
                birthday=birthday_entry.get(),
                phone=phone_val,
                barangay=barangay_val,
                city=city_val,
                province=province_val,
                postal_code=postal_val,
                address=street_entry.get()
            )


            # Update labels
            email_label.configure(text=f"📧 {email_val}")
            phone_label.configure(text=f"📞 {phone_val}")
            img_label.configure(image=img_label.image)
            messagebox.showinfo("Success", "Profile updated successfully!")


        ctk.CTkButton(right, text="💾  Save Changes", fg_color="#ff66aa", hover_color="#ff3385",
                      text_color="white", width=220, height=44, corner_radius=12,
                      font=("Arial", 14, "bold"), command=save_changes).pack(side="bottom", pady=(7, 35))


    # ================= PRODUCTS =================
    def show_products():
        for w in main.winfo_children():
            w.destroy()

        ctk.CTkLabel(main, text="Available Products", font=("Arial Black", 36, "bold"),
                     text_color="#cc0066", anchor="w").pack(anchor="w", padx=60, pady=(40, 10))

        # ---------------- TOP FRAME: SEARCH + CATEGORY ----------------
        top_frame = ctk.CTkFrame(main, fg_color="white")
        top_frame.pack(fill="x", padx=60, pady=(0, 20))

        # --- Search Entry with Clear Button ---
        search_var = ctk.StringVar()
        search_frame = ctk.CTkFrame(top_frame, fg_color="#ffe6f0", corner_radius=20, height=40,
                                    border_color="#ff99cc", border_width=2)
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

        # Clear Button (×)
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

        # --- Category Dropdown ---
        ctk.CTkLabel(top_frame, text="Categories: ", font=("Arial", 16, "bold"),
                     text_color="black").pack(side="left", padx=(0, 5))
        cat_var = ctk.StringVar(value="All")
        ctk.CTkComboBox(
            top_frame,
            values=["All"] + categories,
            variable=cat_var,
            width=220,
            height=40,
            fg_color="#ffe6f2",
            button_color="#ff66aa",
            border_color="#ff66aa",
            border_width=2,
            dropdown_fg_color="white",
            state="readonly"
        ).pack(side="left", padx=(0, 10))

        # ---------------- PRODUCT CANVAS ----------------
        canvas = ctk.CTkCanvas(main, bg="white", highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True, padx=60, pady=(0, 20))

        product_frame = ctk.CTkFrame(canvas, fg_color="white")
        canvas.create_window((0, 0), window=product_frame, anchor="nw")

        def view_product_popup(product):
            popup = Toplevel(app)
            popup.title(product['name'])
            popup.resizable(False, False)

            # ADD THIS LINE
            from database import add_browsing_history
            add_browsing_history(username, product["name"], product["price"], product["img"])

            # ----------------- LEFT AND VERTICAL CENTER POPUP -----------------
            window_width = 450
            window_height = 760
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

            # ----------------- MAIN FRAME -----------------
            frame = ctk.CTkFrame(popup, fg_color="#ffe6f0")
            frame.pack(fill="both", expand=True, padx=0, pady=0)

            # ==================== IMAGE ====================
            try:
                img_path = os.path.join("pics", product.get("img", "pr1.jpg"))
                img = Image.open(img_path).resize((275, 275))
                photo = ImageTk.PhotoImage(img)
                img_label = ctk.CTkLabel(frame, image=photo, text="")
                img_label.image = photo
                img_label.pack(pady=(5, 5))
            except:
                ctk.CTkLabel(frame, text="No Image", font=("Arial", 16), text_color="gray").pack(pady=(0, 10))

            # ==================== INFO ====================
            ctk.CTkLabel(frame, text=product['name'], font=("Arial Black", 18), text_color="#ff3399").pack()
            ctk.CTkLabel(frame, text=f"₱{product['price']}", font=("Arial", 16, "bold"), text_color="black").pack()

            desc = product.get("description", "No description available.")
            ctk.CTkLabel(frame, text=desc, font=("Arial", 13), text_color="gray",
                         wraplength=300, justify="center").pack(pady=(5, 16))

            # ==================== QUANTITY ====================
            qty_frame = ctk.CTkFrame(frame, fg_color="#ffe6f0")
            qty_frame.pack()

            qty_var = ctk.IntVar(value=1)

            ctk.CTkLabel(qty_frame, text="Quantity:", font=("Arial", 14, "bold")).pack(side="left", padx=5)

            def decrease_qty():
                if qty_var.get() > 1:
                    qty_var.set(qty_var.get() - 1)

            def increase_qty():
                qty_var.set(qty_var.get() + 1)

            ctk.CTkButton(qty_frame, text="-", width=35, fg_color="#ff66aa",
                          command=decrease_qty).pack(side="left", padx=3)

            qty_display = ctk.CTkEntry(qty_frame, width=50, textvariable=qty_var,
                                       justify="center", state="disabled")
            qty_display.pack(side="left", padx=3)

            ctk.CTkButton(qty_frame, text="+", width=35, fg_color="#ff66aa",
                          command=increase_qty).pack(side="left", padx=3)

            # ==================== SUBTOTAL ====================
            subtotal_var = ctk.StringVar(value=f"Subtotal: ₱{product['price']}")

            def update_subtotal(*args):
                subtotal_var.set(f"Subtotal: ₱{product['price'] * qty_var.get()}")

            qty_var.trace("w", update_subtotal)

            ctk.CTkLabel(frame, textvariable=subtotal_var,
                         font=("Arial", 16, "bold"), text_color="#cc0066").pack(pady=10)

            # ============================================================
            #                PAYMENT METHOD  (NEW PART)
            # ============================================================
            ctk.CTkLabel(frame, text="Payment Method", font=("Arial Black", 17),
                         text_color="#cc0066").pack(pady=(7, 7), anchor="w", padx=30)

            payment_var = ctk.StringVar(value="Cash on Delivery")

            ctk.CTkRadioButton(frame, text="Cash on Delivery", variable=payment_var, font=("Arial", 15),
                               value="Cash on Delivery", text_color="#cc0066",
                               fg_color="#ffd0e6", border_color="#cc0066",
                               hover_color="#ff66aa").pack(anchor="w", padx=30)

            ctk.CTkRadioButton(frame, text="GCash", variable=payment_var, font=("Arial", 15),
                               value="GCash", text_color="#cc0066",
                               fg_color="#ffd0e6", border_color="#cc0066",
                               hover_color="#ff66aa").pack(anchor="w", padx=30, pady=(0, 15))

            # ============================================================
            #                      BUTTONS
            # ============================================================

            btn_frame = ctk.CTkFrame(frame, fg_color="#ffe6f0")
            btn_frame.pack(pady=10)

            # Add to Cart
            def add_to_cart_popup(product, qty):
                for _ in range(qty):
                    add_to_cart(product)
                messagebox.showinfo("Added to Cart", f"{product['name']} x{qty} added to cart!")

            ctk.CTkButton(btn_frame, text="Add to Cart", text_color="white", fg_color="#ff66aa", hover_color="#ff3385",
                          command=lambda: add_to_cart_popup(product, qty_var.get()),
                          width=130).pack(side="left", padx=5)

            # ==================== BUY NOW with PAYMENT ====================
            def place_order():
                qty = qty_var.get()

                # ============================================================
                # ✅ PROFILE COMPLETENESS CHECK (ADD THIS AT THE TOP)
                # ============================================================
                if not is_profile_complete(username):
                    popup.destroy()
                    messagebox.showwarning(
                        "Incomplete Profile",
                        "Please complete your profile information before placing an order."
                    )
                    show_profile()
                    return
                # ============================================================

                # If paying with GCash → open login popup
                if payment_var.get() == "GCash":

                    gc = ctk.CTkToplevel(popup)
                    gc.title("GCash Login")
                    gc.geometry("400x300")
                    gc.grab_set()
                    gc.configure(fg_color="#fff0f5")

                    ctk.CTkLabel(gc, text="Login to GCash", font=("Arial Black", 20),
                                 text_color="#cc0066").pack(pady=10)

                    phone_var = ctk.StringVar()
                    pin_var = ctk.StringVar()

                    # Phone
                    ctk.CTkLabel(gc, text="GCash Number", text_color="#cc0066").pack(anchor="w", padx=40)
                    ctk.CTkEntry(gc, textvariable=phone_var, placeholder_text="09XXXXXXXXX").pack(pady=5, padx=40)

                    # PIN (circle bullets)
                    ctk.CTkLabel(gc, text="6-digit PIN", text_color="#cc0066").pack(anchor="w", padx=40)
                    ctk.CTkEntry(gc, textvariable=pin_var, placeholder_text="••••••", show="•").pack(pady=5, padx=40)

                    def pay_gcash():
                        num = phone_var.get()
                        pin = pin_var.get()

                        if not (num.isdigit() and num.startswith("09") and len(num) == 11):
                            messagebox.showerror("Error", "Invalid GCash number!")
                            return
                        if not (pin.isdigit() and len(pin) == 6):
                            messagebox.showerror("Error", "PIN must be exactly 6 digits!")
                            return

                        # Success
                        messagebox.showinfo("Success", "Payment Successful!")

                        # Close both popups
                        gc.destroy()
                        popup.destroy()

                        # Save order
                        add_order_full(username,
                                       [{"name": product["name"], "price": product["price"], "quantity": qty}])

                    ctk.CTkButton(gc, text="Pay Now", fg_color="#ff66aa",
                                  text_color="white", command=pay_gcash).pack(pady=20)

                else:
                    # Cash on Delivery
                    add_order_full(username,
                                   [{"name": product["name"], "price": product["price"], "quantity": qty}])
                    messagebox.showinfo("Order Placed", "Your COD order has been placed!")
                    popup.destroy()

            ctk.CTkButton(btn_frame, text="Place Order", text_color="white", hover_color="#ff66aa", fg_color="#cc0066",
                          command=place_order, width=130).pack(side="left", padx=5)

        # ================= DISPLAY PRODUCTS =================
        current_page = 1
        items_per_page = 8  # 2 rows x 4 columns

        def display_products(*args):
            nonlocal current_page
            for widget in product_frame.winfo_children():
                widget.destroy()

            all_products = get_all_products()
            category_filter = cat_var.get()
            search_filter = "" if placeholder_active else search_var.get().lower().strip()

            # ---- Filter products ----
            filtered = all_products
            if category_filter != "All":
                filtered = [p for p in filtered if p.get("category") == category_filter]
            if search_filter:
                filtered = [p for p in filtered if search_filter in p["name"].lower()]

            total_items = len(filtered)
            total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)

            # Fix invalid pages
            if current_page > total_pages:
                current_page = total_pages
            if current_page < 1:
                current_page = 1

            # ---- Pagination slice ----
            start = (current_page - 1) * items_per_page
            end = start + items_per_page
            page_items = filtered[start:end]

            columns = 4
            rows = 2
            total_slots = rows * columns  # always 8
            box_width, box_height = 255, 270

            image_refs = []

            # Equal column weights
            for c in range(columns):
                product_frame.grid_columnconfigure(c, weight=1)

            # ---- Create boxes ----
            for i in range(total_slots):
                row = i // columns
                col = i % columns

                product = page_items[i] if i < len(page_items) else None

                box = ctk.CTkFrame(
                    product_frame,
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

                if not product:
                    continue

                # ---- Image ----
                img_path = os.path.join("pics", product.get("img", "default.png"))
                if not os.path.isfile(img_path):
                    img_path = os.path.join("pics", "default.png")
                try:
                    pil_img = Image.open(img_path).resize((200, 180))
                    img = ImageTk.PhotoImage(pil_img)
                    image_refs.append(img)
                except:
                    img = None

                if img:
                    img_label = ctk.CTkLabel(box, image=img, text="")
                    img_label.image = img
                    img_label.pack(pady=(5, 5))

                # ---- Name & Price ----
                ctk.CTkLabel(box, text=product["name"], font=("Arial", 16), text_color="#cc0066").pack()
                ctk.CTkLabel(box, text=f"₱{product['price']}", font=("Arial", 14, "bold"), text_color="black").pack()

                # ---- Buttons ----
                btns = ctk.CTkFrame(box, fg_color="#ffe6f2")
                btns.pack(pady=8)

                def add_to_cart_popup_from_box(p):
                    add_to_cart(p)
                    messagebox.showinfo("Added to Cart",
                                        f"'{p['name']}' x1 has been added to your cart!")

                ctk.CTkButton(
                    btns,
                    text="Add to Cart",
                    width=100,
                    height=30,
                    fg_color="#ff66aa",
                    text_color="white",
                    hover_color="#ff3385",
                    command=lambda p=product: add_to_cart_popup_from_box(p)
                ).pack(side="left", padx=5)

                ctk.CTkButton(btns, text="Buy Now", width=100, height=30,
                              fg_color="#cc0066", text_color="white",
                              hover_color="#ff66aa", command=lambda p=product: view_product_popup(p)).pack(side="left",
                                                                                                           padx=5)

            # ---- Pagination Controls ----
            pagination = ctk.CTkFrame(product_frame, fg_color="white")
            pagination.grid(row=rows, column=0, columnspan=columns, pady=20)

            def prev_page():
                nonlocal current_page
                if current_page > 1:
                    current_page -= 1
                    display_products()

            def next_page():
                nonlocal current_page
                current_page += 1
                display_products()

            # Prev button
            ctk.CTkButton(
                pagination,
                text="⟨  Prev",
                width=90,
                fg_color="#ff99cc" if current_page > 1 else "#ffd6e8",
                text_color="white" if current_page > 1 else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page > 1 else "disabled",
                command=prev_page
            ).grid(row=0, column=0, padx=10)

            # Page display
            page_label = ctk.CTkLabel(
                pagination,
                text=f"Page {current_page} of {total_pages}",
                font=("Arial", 16, "bold"),
                text_color="#cc0066"
            )
            page_label.grid(row=0, column=1, padx=10)

            # Next button
            ctk.CTkButton(
                pagination,
                text="Next  ⟩",
                width=90,
                fg_color="#ff99cc" if current_page < total_pages else "#ffd6e8",
                text_color="white" if current_page < total_pages else "gray",
                hover_color="#ff66aa",
                state="normal" if current_page < total_pages else "disabled",
                command=next_page
            ).grid(row=0, column=2, padx=10)

        # Traces for search & category filter
        search_var.trace_add("write", lambda *a: display_products())
        cat_var.trace_add("write", lambda *a: display_products())

        display_products()  # initial display

    # ================= CART / ORDERS =================
    def add_to_cart(product):
        # Check if product already exists in cart
        for item in cart_items:
            if item['name'] == product['name']:  # or 'id' if you use unique IDs
                item['quantity'] += 1  # just increase the quantity
                # Do NOT show cart page here
                return

        # If product not in cart, add it with quantity 1
        product_copy = product.copy()
        product_copy['quantity'] = 1
        cart_items.append(product_copy)
        # Do NOT show cart page here either

    def buy_now(product):
        add_order_full(username, product['name'], product['price'], status="Pending")
        threading.Thread(target=process_single_order, args=(username, product['name'])).start()
        messagebox.showinfo("Purchase", f"Order placed: {product['name']}")

    def show_cart():
        global cart_items, username

        # Clear main window
        for w in main.winfo_children():
            w.destroy()

        # --- Colors ---
        dark_pink = "#C71585"
        light_pink = "#FF69B4"
        light_bg = "#ffe6f2"
        popup_bg = "#fff0f5"

        # --- Header ---
        ctk.CTkLabel(
            main, text="Your Cart",
            font=("Arial Black", 36, "bold"),
            text_color=dark_pink,
            anchor="w"
        ).pack(anchor="w", padx=60, pady=(40, 10))

        # --- Scrollable container ---
        container = ctk.CTkFrame(main, fg_color="white")
        container.pack(fill="both", expand=True, padx=60, pady=(0, 0))  # Leave space for bottom_frame

        canvas = ctk.CTkCanvas(container, bg="white", highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ctk.CTkScrollbar(container, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        cart_frame = ctk.CTkFrame(canvas, fg_color="white")
        canvas.create_window((0, 0), window=cart_frame, anchor="nw")

        def on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        cart_frame.bind("<Configure>", on_configure)

        def resize_cart(event):
            canvas.itemconfigure(cart_frame, width=event.width)

        canvas.bind("<Configure>", resize_cart)

        # --- Variables ---
        total_price_var = ctk.StringVar(value="Total: ₱0")
        select_all_var = ctk.BooleanVar(value=True)

        for item in cart_items:
            item.setdefault("selected_var", ctk.BooleanVar(value=True))
            item.setdefault(
                "subtotal_var",
                ctk.StringVar(value=f"₱{item['price'] * item.get('quantity', 1):,.2f}")
            )

        # --- Compute Totals ---
        def update_total(*args):
            total = 0
            for item in cart_items:
                subtotal = item["price"] * item.get("quantity", 1)
                item["subtotal_var"].set(f"₱{subtotal:,.2f}")
                if item["selected_var"].get():
                    total += subtotal
            total_price_var.set(f"Total: ₱{total:,.2f}")

            # --- Select All ---
            def toggle_select_all():
                for item in cart_items:
                    item["selected_var"].set(select_all_var.get())
                update_total()

            select_all_frame = ctk.CTkFrame(cart_frame, fg_color="white")
            select_all_frame.pack(fill="x", padx=20, pady=(0, 10))

            ctk.CTkCheckBox(
                select_all_frame,
                variable=select_all_var,
                text="Select All",
                font=("Arial", 16, "bold"),  # Set desired font size
                text_color=dark_pink,
                checkmark_color=light_pink,
                fg_color="white",
                corner_radius=15,  # Makes the checkbox circular
                border_width=2,  # Thickness of the border
                border_color=light_pink,  # Pink border color
                command=toggle_select_all
            ).pack(anchor="w")

        # --- Cart Items ---
            for item in cart_items:
                item_frame = ctk.CTkFrame(cart_frame, fg_color=light_bg, corner_radius=12)
                item_frame.pack(fill="x", pady=10, padx=20)
                item_frame.grid_columnconfigure(1, weight=1)

                # Checkbox
                ctk.CTkCheckBox(
                    item_frame,
                    variable=item["selected_var"],
                    text="",
                    checkmark_color=light_pink,
                    fg_color="white",
                    command=update_total
                ).grid(row=0, column=0, padx=10, pady=10, sticky="w")

                # Info
                info_frame = ctk.CTkFrame(item_frame, fg_color=light_bg)
                info_frame.grid(row=0, column=1, sticky="w", padx=10, pady=10)

                ctk.CTkLabel(
                    info_frame,
                    text=item["name"],
                    font=("Arial", 18, "bold"),
                    text_color=dark_pink
                ).pack(anchor="w")

                # Price + Quantity
                price_qty_frame = ctk.CTkFrame(info_frame, fg_color=light_bg)
                price_qty_frame.pack(anchor="w", pady=(5, 0))

                ctk.CTkLabel(
                    price_qty_frame,
                    text=f"₱{item['price']:,.2f}",
                    font=("Arial", 16),
                    text_color=dark_pink
                ).pack(side="left", padx=(0, 15))

                qty_var = ctk.IntVar(value=item.get("quantity", 1))

                def update_qty(v, i):
                    i["quantity"] = v.get()
                    update_total()

                ctk.CTkButton(
                    price_qty_frame, text="-", width=35, height=35,
                    fg_color=light_pink, hover_color="#FF1493",
                    text_color=dark_pink,
                    command=lambda v=qty_var, i=item: (v.set(max(v.get() - 1, 1)), update_qty(v, i))
                ).pack(side="left")

                ctk.CTkLabel(
                    price_qty_frame, textvariable=qty_var, width=40,
                    font=("Arial", 16), text_color=dark_pink
                ).pack(side="left", padx=5)

                ctk.CTkButton(
                    price_qty_frame, text="+", width=35, height=35,
                    fg_color=light_pink, hover_color="#FF1493",
                    text_color=dark_pink,
                    command=lambda v=qty_var, i=item: (v.set(v.get() + 1), update_qty(v, i))
                ).pack(side="left")

                # Subtotal
                ctk.CTkLabel(
                    info_frame,
                    textvariable=item["subtotal_var"],
                    font=("Arial", 16, "bold"),
                    text_color=dark_pink
                ).pack(anchor="w", pady=(5, 0))

                # Remove X button
                ctk.CTkButton(
                    item_frame,
                    text="X", width=40, height=40,
                    fg_color=light_pink, hover_color="#FF1493",
                    text_color="white",
                    command=lambda i=item: (cart_items.remove(i), show_cart())
                ).grid(row=0, column=2, padx=10, pady=10)

        # --- Bottom frame with total + checkout button ---
        bottom_frame = ctk.CTkFrame(main, fg_color="white")
        bottom_frame.pack(side="bottom", fill="x", padx=60, pady=(10, 20))

        ctk.CTkLabel(
            bottom_frame,
            textvariable=total_price_var,
            font=("Arial Black", 24, "bold"),
            text_color=dark_pink
        ).pack(side="left", padx=10)

        def open_checkout():

            # =====================================================
            # ✅ PROFILE CHECK (ADD THIS AT THE VERY TOP)
            # =====================================================
            if not is_profile_complete(username):
                messagebox.showwarning(
                    "Incomplete Profile",
                    "Please complete your profile information before checking out."
                )
                show_profile()
                return
            # =====================================================

            selected_items = [i for i in cart_items if i["selected_var"].get()]
            if not selected_items:
                messagebox.showinfo("Info", "No items selected!")
                return

            popup = ctk.CTkToplevel(main)
            popup.title("Checkout")
            popup.geometry("1000x600")
            popup.grab_set()
            popup.configure(fg_color=popup_bg)
            popup.protocol("WM_DELETE_WINDOW", lambda: None)

            # --- Left panel ---
            left_frame = ctk.CTkFrame(popup, fg_color=popup_bg, width=600)
            left_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)

            ctk.CTkLabel(left_frame, text="Shopping Cart", font=("Arial Black", 26),
                         text_color=dark_pink).pack(anchor="w", pady=(0, 10))

            scroll_frame = ctk.CTkScrollableFrame(left_frame, fg_color=popup_bg)
            scroll_frame.pack(fill="both", expand=True)

            for item in selected_items:
                row = ctk.CTkFrame(scroll_frame, fg_color=light_bg, corner_radius=12)
                row.pack(fill="x", pady=5, padx=5)
                ctk.CTkLabel(row, text=item["name"], font=("Arial", 15, "bold"),
                             text_color=dark_pink).grid(row=0, column=0, sticky="w", padx=15, pady=10)
                ctk.CTkLabel(row, text=f"₱{item['price']:,.2f}", font=("Arial", 14),
                             text_color=dark_pink).grid(row=0, column=1, sticky="e", padx=20)
                row.grid_columnconfigure(0, weight=1)

            # --- Right panel ---
            right_frame = ctk.CTkFrame(popup, fg_color=light_bg, corner_radius=15, width=350)
            right_frame.pack(side="right", fill="y", padx=(25, 20), pady=20)

            ctk.CTkLabel(right_frame, text="Payment Info", font=("Arial Black", 22),
                         text_color=dark_pink).pack(anchor="w", pady=(20, 10), padx=15)

            payment_var = ctk.StringVar(value="Cash on Delivery")
            ctk.CTkRadioButton(right_frame, text="Cash on Delivery", variable=payment_var,
                               value="Cash on Delivery", text_color=dark_pink,
                               fg_color="#ffd0e6", border_color=dark_pink, hover_color=light_pink) \
                .pack(anchor="w", pady=5, padx=15)
            ctk.CTkRadioButton(right_frame, text="GCash", variable=payment_var,
                               value="GCash", text_color=dark_pink,
                               fg_color="#ffd0e6", border_color=dark_pink, hover_color=light_pink) \
                .pack(anchor="w", pady=5, padx=15)

            total_price = sum(item["price"] * item.get("quantity", 1) for item in selected_items)
            ctk.CTkLabel(right_frame, text=f"Total Amount: ₱{total_price:,.2f}",
                         font=("Arial Black", 20), text_color=dark_pink).pack(anchor="w", pady=25, padx=15)

            # --- Proceed Payment ---
            def proceed_payment():
                if payment_var.get() == "GCash":
                    gcash_popup = ctk.CTkToplevel(popup)
                    gcash_popup.title("GCash Login")
                    gcash_popup.geometry("400x300")
                    gcash_popup.grab_set()
                    gcash_popup.configure(fg_color=popup_bg)

                    ctk.CTkLabel(gcash_popup, text="Login to GCash",
                                 font=("Arial Black", 20), text_color=dark_pink).pack(pady=(20, 10))

                    # --- Labels and Entries ---
                    ctk.CTkLabel(gcash_popup, text="GCash Number", font=("Arial", 14), text_color=dark_pink) \
                        .pack(anchor="w", padx=40, pady=(10, 0))
                    phone_var = ctk.StringVar()
                    ctk.CTkEntry(gcash_popup, placeholder_text="09XXXXXXXXX", textvariable=phone_var) \
                        .pack(pady=5, padx=40)

                    ctk.CTkLabel(gcash_popup, text="6-digit PIN", font=("Arial", 14), text_color=dark_pink) \
                        .pack(anchor="w", padx=40, pady=(10, 0))
                    password_var = ctk.StringVar()
                    ctk.CTkEntry(gcash_popup, placeholder_text="****", show="*", textvariable=password_var) \
                        .pack(pady=5, padx=40)

                    # --- GCash login validation ---
                    def gcash_login():
                        number = phone_var.get()
                        pin = password_var.get()

                        # Validate PH mobile number
                        if not (number.isdigit() and number.startswith("09") and len(number) == 11):
                            messagebox.showerror("Error",
                                                 "Enter a valid 11-digit Philippine mobile number starting with 09!")
                            return

                        # Validate 6-digit PIN
                        if not (pin.isdigit() and len(pin) == 6):
                            messagebox.showerror("Error", "PIN must be exactly 6 digits!")
                            return

                        # If both are valid
                        messagebox.showinfo("Success", "Successfully Paid!")
                        gcash_popup.destroy()
                        popup.destroy()
                        global cart_items
                        cart_items = [i for i in cart_items if not i["selected_var"].get()]
                        show_cart()

                    ctk.CTkButton(gcash_popup, text="Pay Now", width=200, height=40,
                                  fg_color=light_pink, hover_color="#FF1493",
                                  text_color="white", command=gcash_login).pack(pady=20)


                else:
                    global cart_items
                    cart_items = [i for i in cart_items if not i["selected_var"].get()]
                    popup.destroy()
                    show_cart()
                    messagebox.showinfo("Success", "Order placed successfully!")

            # --- Single Place Order Button ---
            ctk.CTkButton(right_frame, text="Place Order", fg_color=light_pink, hover_color="#FF1493",
                          text_color="white", width=220, height=50, corner_radius=12,
                          command=proceed_payment).pack(pady=10)

        ctk.CTkButton(
            bottom_frame,
            text="Checkout",
            fg_color=light_pink, hover_color="#FF1493",
            text_color="white", width=150, height=45,
            command=open_checkout
        ).pack(side="right", padx=10)

        update_total()

    def show_orders():
        for widget in main.winfo_children():
            widget.destroy()

        dark_pink = "#C71585"
        light_bg = "#ffe6f2"

        # Header
        ctk.CTkLabel(main, text="My Orders", font=("Arial Black", 36, "bold"),
                     text_color=dark_pink, anchor="w").pack(anchor="w", padx=60, pady=(40, 20))

        # ---------------- TAB BAR ----------------
        tab_frame = ctk.CTkFrame(main, fg_color="white")
        tab_frame.pack(fill="x", padx=60)

        status_options = ["To Ship", "To Receive", "Completed"]
        active_status = ctk.StringVar(value="To Ship")

        def switch_tab(status):
            active_status.set(status)
            display_orders()

        for status in status_options:
            btn = ctk.CTkButton(
                tab_frame, text=status,
                fg_color="#ff66aa" if status == active_status.get() else "white",
                text_color="white" if status == active_status.get() else "#cc0066",
                hover_color="#ff3385",
                corner_radius=8, width=130, height=35,
                command=lambda s=status: switch_tab(s)
            )
            btn.pack(side="left", padx=5, pady=10)

        # ---------------- SEARCH ENTRY ----------------
        search_entry = ctk.CTkEntry(main, placeholder_text="Search for product or order ID...")
        search_entry.pack(fill="x", padx=60, pady=(10, 0))

        # ---------------- SCROLL AREA ----------------
        canvas = ctk.CTkCanvas(main, bg="white", highlightthickness=0)
        canvas.pack(fill="both", expand=True, padx=60, pady=20)

        scrollbar = ctk.CTkScrollbar(main, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        order_frame = ctk.CTkFrame(canvas, fg_color="white")
        canvas.create_window((0, 0), window=order_frame, anchor="nw")

        def on_config(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        order_frame.bind("<Configure>", on_config)

        # ---------------- DISPLAY ORDERS ----------------
        def display_orders():
            for w in order_frame.winfo_children():
                w.destroy()

            orders = get_orders_by_user_full(username)
            # Filter by tab status
            orders = [o for o in orders if o["status"] == active_status.get()]
            # Filter by search query
            query = search_entry.get().lower()
            if query:
                orders = [
                    o for o in orders if any(
                        query in str(item['name']).lower() or query in str(o['id']).lower()
                        for item in o['items']
                    )
                ]

            if not orders:
                ctk.CTkLabel(order_frame, text="No orders under this category.",
                             text_color="gray", font=("Arial", 16)).pack(pady=20)
                return

            # Status colors
            status_colors = {
                "To Ship": "#FF6B6B",
                "To Receive": "#4DABF7",
                "Completed": "#51CF66"
            }

            for order in orders:
                for item in order['items']:
                    item_frame = ctk.CTkFrame(order_frame, fg_color=status_colors.get(order['status'], light_bg),
                                              corner_radius=12)
                    item_frame.pack(fill="x", pady=10, padx=20)
                    item_frame.grid_columnconfigure(1, weight=1)

                    # Product Name + Quantity
                    ctk.CTkLabel(item_frame, text=f"{item['name']} x{item['quantity']}",
                                 font=("Arial", 16, "bold"), text_color=dark_pink) \
                        .grid(row=0, column=0, sticky="w", padx=10, pady=10)

                    # Subtotal
                    subtotal = item['price'] * item['quantity']
                    ctk.CTkLabel(item_frame, text=f"₱{subtotal}", font=("Arial", 16, "bold"), text_color="#ff3399") \
                        .grid(row=0, column=1, sticky="e", padx=10)

                    # View Details button
                    def view_details(order_item=item, order_data=order):
                        popup = Toplevel()
                        popup.title(order_item['name'])
                        popup.geometry("400x450")
                        popup.resizable(False, False)

                        frame = ctk.CTkFrame(popup, fg_color="white")
                        frame.pack(fill="both", expand=True, padx=20, pady=20)

                        ctk.CTkLabel(frame, text=order_item['name'], font=("Arial Black", 18, "bold"),
                                     text_color=dark_pink).pack(pady=(0, 10))
                        ctk.CTkLabel(frame, text=f"Price: ₱{order_item['price']}", font=("Arial", 16),
                                     text_color="black").pack(pady=(0, 5))
                        ctk.CTkLabel(frame, text=f"Quantity: {order_item['quantity']}", font=("Arial", 16),
                                     text_color="black").pack(pady=(0, 5))
                        ctk.CTkLabel(frame, text=f"Subtotal: ₱{order_item['price'] * order_item['quantity']}",
                                     font=("Arial", 16, "bold"), text_color="#ff3399").pack(pady=(0, 10))
                        ctk.CTkLabel(frame, text=f"Order Status: {order_data['status']}", font=("Arial", 15),
                                     text_color="#ff3385").pack(pady=(5, 5))
                        ctk.CTkLabel(frame, text=f"Mode of Payment: {order_data.get('payment_mode', 'Cash')}",
                                     font=("Arial", 15), text_color="gray").pack(pady=(5, 5))
                        ctk.CTkLabel(frame, text=f"Ordered on: {order_data['created_at']}", font=("Arial", 14),
                                     text_color="gray").pack(pady=(5, 5))

                    ctk.CTkButton(item_frame, text="View Details", fg_color="#ff66aa", text_color="white",
                                  hover_color="#ff3385", width=120, height=35,
                                  command=view_details).grid(row=0, column=2, padx=10)

        # Bind search
        search_entry.bind("<KeyRelease>", lambda e: display_orders())
        display_orders()

    # ================= CLEAR BROWSING HISTORY =================
    def clear_browsing_history():
        from database import clear_user_browsing_history
        confirm = messagebox.askyesno("Clear History", "Are you sure you want to clear your browsing history?")
        if confirm:
            clear_user_browsing_history(username)
            show_browsing_history()  # refresh the page

    # ================= BROWSING HISTORY =================
    def show_browsing_history(page=1):
        for w in main.winfo_children():
            w.destroy()

        ITEMS_PER_PAGE = 9  # 3x3 grid

        # --- Header ---
        ctk.CTkLabel(
            main, text="Browsing History",
            font=("Arial Black", 36, "bold"),
            text_color="#cc0066",
            anchor="w"
        ).pack(anchor="w", padx=60, pady=(40, 25))

        # --- Fetch data ---
        from database import get_browsing_history_by_user
        browsing_history = get_browsing_history_by_user(username)

        # --- Remove duplicates: keep only latest view per product ---
        unique_history = {}
        for item in browsing_history:
            pid = item["name"]  # adjust if your key is different
            unique_history[pid] = item  # later overwrites earlier

        browsing_history = list(unique_history.values())

        if not browsing_history:
            ctk.CTkLabel(main, text="No browsing history yet.", font=("Arial", 20), text_color="gray").pack(pady=30)
            return

        total_items = len(browsing_history)
        total_pages = (total_items + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE

        # Clamp page within range
        page = max(1, min(page, total_pages))

        start = (page - 1) * ITEMS_PER_PAGE
        end = start + ITEMS_PER_PAGE
        items_to_show = browsing_history[start:end]

        # --- Main container (NO SCROLLBAR) ---
        container = ctk.CTkFrame(main, fg_color="white")
        container.pack(fill="both", expand=True, padx=40)

        # --- GRID DISPLAY (3 columns × 3 rows) ---
        rows = 3
        cols = 3

        grid_index = 0
        for r in range(rows):
            for c in range(cols):
                if grid_index >= len(items_to_show):
                    break

                item = items_to_show[grid_index]

                # Main frame for item
                frame = ctk.CTkFrame(container, fg_color="#ff99cc", corner_radius=10)
                frame.grid(row=r, column=c, padx=20, pady=15, sticky="n")

                frame.grid_propagate(False)
                frame.configure(width=100, height=100)  # FIXED SIZE BOX


                # --- LEFT IMAGE ---
                try:
                    img_path = os.path.join("pics", item.get("img", "default.png"))
                    img = Image.open(img_path).resize((170, 170))
                    photo = ImageTk.PhotoImage(img)
                    label_img = ctk.CTkLabel(frame, image=photo, text="")
                    label_img.image = photo
                    label_img.pack(side="left", padx=(10, 5), pady=5)
                except:
                    ctk.CTkLabel(frame, text="No Image", font=("Arial", 14), text_color="gray").pack(
                        side="left", padx=10, pady=10
                    )

                details = ctk.CTkFrame(frame, fg_color="#ffe6f2", corner_radius=10)
                details.pack(side="left", fill="both", expand=True, padx=10, pady=10)

                details.configure(width=175, height=165)
                details.pack_propagate(False)  # keep layout fixed

                ctk.CTkLabel(details, text=item['name'], font=("Arial", 14), text_color="black").pack(
                    anchor="w", pady=(20, 0), padx=10
                )
                ctk.CTkLabel(details, text=f"₱{item['price']}", font=("Arial", 15, "bold"), text_color="#cc0066").pack(
                    anchor="w", padx=10
                )
                ctk.CTkLabel(details, text=f"Viewed on: {item['date']}", font=("Arial", 13), text_color="gray").pack(
                    anchor="w", pady=(0, 0), padx=10
                )

                # Button
                ctk.CTkButton(
                    details,
                    text="View Again",
                    font=("Arial", 13),
                    fg_color="#ff66aa",
                    hover_color="#ff3385",
                    text_color="white",
                    width=100,
                    height=30,
                    command=lambda p=item: view_product_again(p)
                ).pack(pady=(5, 0))

                grid_index += 1

        # ================== PAGINATION + CLEAR HISTORY ==================
        pagination_frame = ctk.CTkFrame(main, fg_color="white")
        pagination_frame.pack(pady=20, fill="x", padx=60)

        # Make right side expandable
        pagination_frame.grid_columnconfigure(0, weight=1)  # left side (Clear)
        pagination_frame.grid_columnconfigure(1, weight=5)  # right side (pagination)

        # --- Clear History (LEFT) ---
        ctk.CTkButton(
            pagination_frame,
            text="🗑️Clear History",
            font=("Arial", 14, "bold"),
            width=160,
            fg_color="#cc0066",
            text_color="white",
            hover_color="#ff66aa",
            command=lambda: clear_browsing_history()
        ).grid(row=0, column=0, sticky="w")

        # --- Pagination container (RIGHT SIDE) ---
        pager = ctk.CTkFrame(pagination_frame, fg_color="white")
        pager.grid(row=0, column=1, sticky="e")  # RIGHT ALIGN

        # Prev button
        ctk.CTkButton(
            pager,
            text="⟨  Prev",
            width=90,
            fg_color="#ff99cc" if page > 1 else "#ffd6e8",
            text_color="white" if page > 1 else "gray",
            hover_color="#ff66aa",
            state="normal" if page > 1 else "disabled",
            command=lambda: show_browsing_history(page - 1)
        ).pack(side="left", padx=5)

        # Page label
        ctk.CTkLabel(
            pager,
            text=f"Page {page} of {total_pages}",
            font=("Arial", 16, "bold"),
            text_color="#cc0066"
        ).pack(side="left", padx=5)

        # Next button
        ctk.CTkButton(
            pager,
            text="Next  ⟩",
            width=90,
            fg_color="#ff99cc" if page < total_pages else "#ffd6e8",
            text_color="white" if page < total_pages else "gray",
            hover_color="#ff66aa",
            state="normal" if page < total_pages else "disabled",
            command=lambda: show_browsing_history(page + 1)
        ).pack(side="left", padx=5)

    # ================= FUNCTION TO SHOW PRODUCT AGAIN AND LOG =================
    def view_product_again(product):
        from database import get_product_by_name, add_browsing_history

        # Fetch the full product with description
        full_product = get_product_by_name(product['name'])
        if full_product:
            product = full_product  # overwrite product so description exists
        else:
            messagebox.showerror("Error", f"Product '{product['name']}' not found.")
            return

        # Add to browsing history
        add_browsing_history(username, product["name"], product["price"], product["img"])

        # ----------------- POPUP WINDOW -----------------
        popup = Toplevel(app)
        popup.title(product['name'])
        popup.resizable(False, False)

        # ----------------- LEFT AND VERTICAL CENTER POPUP -----------------
        window_width = 450
        window_height = 760
        x = 800
        y = 130
        popup.geometry(f"{window_width}x{window_height}+{x}+{y}")
        popup.configure(bg="white")

        # Make popup disappear if clicking outside
        def close_if_click_outside(event):
            if not (popup.winfo_x() <= event.x_root <= popup.winfo_x() + popup.winfo_width() and
                    popup.winfo_y() <= event.y_root <= popup.winfo_y() + popup.winfo_height()):
                popup.destroy()

        app.bind("<Button-1>", close_if_click_outside)

        popup.grab_set()
        popup.focus_force()

        def on_close():
            app.unbind("<Button-1>")
            popup.destroy()

        popup.protocol("WM_DELETE_WINDOW", on_close)

        # ----------------- MAIN FRAME -----------------
        frame = ctk.CTkFrame(popup, fg_color="#ffe6f0")
        frame.pack(fill="both", expand=True, padx=0, pady=0)

        # ==================== IMAGE ====================
        try:
            img_path = os.path.join("pics", product.get("img", "pr1.jpg"))
            img = Image.open(img_path).resize((275, 275))
            photo = ImageTk.PhotoImage(img)
            img_label = ctk.CTkLabel(frame, image=photo, text="")
            img_label.image = photo
            img_label.pack(pady=(5, 5))
        except:
            ctk.CTkLabel(frame, text="No Image", font=("Arial", 16), text_color="gray").pack(pady=(0, 10))

        ctk.CTkLabel(frame, text=product['name'], font=("Arial Black", 18), text_color="#ff3399").pack()
        ctk.CTkLabel(frame, text=f"₱{product['price']}", font=("Arial", 16, "bold"), text_color="black").pack()

        # --- Description (this was missing) ---
        desc = product.get("description", "No description available.")
        ctk.CTkLabel(frame, text=desc, font=("Arial", 13), text_color="gray",
                     wraplength=300, justify="center").pack(pady=(5, 16))

        # ==================== QUANTITY ====================
        qty_frame = ctk.CTkFrame(frame, fg_color="#ffe6f0")
        qty_frame.pack()
        qty_var = ctk.IntVar(value=1)
        ctk.CTkLabel(qty_frame, text="Quantity:", font=("Arial", 14, "bold")).pack(side="left", padx=5)

        def decrease_qty():
            if qty_var.get() > 1:
                qty_var.set(qty_var.get() - 1)

        def increase_qty():
            qty_var.set(qty_var.get() + 1)

        ctk.CTkButton(qty_frame, text="-", width=35, fg_color="#ff66aa", command=decrease_qty).pack(side="left", padx=3)
        qty_display = ctk.CTkEntry(qty_frame, width=50, textvariable=qty_var, justify="center", state="disabled")
        qty_display.pack(side="left", padx=3)
        ctk.CTkButton(qty_frame, text="+", width=35, fg_color="#ff66aa", command=increase_qty).pack(side="left", padx=3)

        # ==================== SUBTOTAL ====================
        subtotal_var = ctk.StringVar(value=f"Subtotal: ₱{product['price']}")

        def update_subtotal(*args):
            subtotal_var.set(f"Subtotal: ₱{product['price'] * qty_var.get()}")

        qty_var.trace("w", update_subtotal)
        ctk.CTkLabel(frame, textvariable=subtotal_var, font=("Arial", 16, "bold"), text_color="#cc0066").pack(pady=10)

        # ============================================================
        # PAYMENT METHOD
        # ============================================================
        ctk.CTkLabel(frame, text="Payment Method", font=("Arial Black", 17),
                     text_color="#cc0066").pack(pady=(7, 7), anchor="w", padx=30)

        payment_var = ctk.StringVar(value="Cash on Delivery")

        ctk.CTkRadioButton(frame, text="Cash on Delivery", variable=payment_var, font=("Arial", 15),
                           value="Cash on Delivery", text_color="#cc0066",
                           fg_color="#ffd0e6", border_color="#cc0066",
                           hover_color="#ff66aa").pack(anchor="w", padx=30)

        ctk.CTkRadioButton(frame, text="GCash", variable=payment_var, font=("Arial", 15),
                           value="GCash", text_color="#cc0066",
                           fg_color="#ffd0e6", border_color="#cc0066",
                           hover_color="#ff66aa").pack(anchor="w", padx=30, pady=(0, 15))

        # ============================================================
        # BUTTONS
        # ============================================================
        btn_frame = ctk.CTkFrame(frame, fg_color="#ffe6f0")
        btn_frame.pack(pady=10)

        # Add to Cart
        def add_to_cart_popup(product, qty):
            for _ in range(qty):
                add_to_cart(product)

            messagebox.showinfo("Added to Cart", f"{product['name']} x{qty} added to cart!")
            popup.destroy()  # ← CLOSE THE POPUP AFTER ADDING TO CART

        ctk.CTkButton(
            btn_frame,
            text="Add to Cart",
            text_color="white",
            fg_color="#ff66aa",
            hover_color="#ff3385",
            command=lambda: add_to_cart_popup(product, qty_var.get()),
            width=130
        ).pack(side="left", padx=5)

        # BUY NOW with PAYMENT
        def place_order():
            qty = qty_var.get()
            if not is_profile_complete(username):
                popup.destroy()
                messagebox.showwarning("Incomplete Profile",
                                       "Please complete your profile information before placing an order.")
                show_profile()
                return

            if payment_var.get() == "GCash":
                gc = ctk.CTkToplevel(popup)
                gc.title("GCash Login")
                gc.geometry("400x300")
                gc.grab_set()
                gc.configure(fg_color="#fff0f5")

                ctk.CTkLabel(gc, text="Login to GCash", font=("Arial Black", 20),
                             text_color="#cc0066").pack(pady=10)
                phone_var = ctk.StringVar()
                pin_var = ctk.StringVar()

                ctk.CTkLabel(gc, text="GCash Number", text_color="#cc0066").pack(anchor="w", padx=40)
                ctk.CTkEntry(gc, textvariable=phone_var, placeholder_text="09XXXXXXXXX").pack(pady=5, padx=40)
                ctk.CTkLabel(gc, text="6-digit PIN", text_color="#cc0066").pack(anchor="w", padx=40)
                ctk.CTkEntry(gc, textvariable=pin_var, placeholder_text="••••••", show="•").pack(pady=5, padx=40)

                def pay_gcash():
                    num = phone_var.get()
                    pin = pin_var.get()
                    if not (num.isdigit() and num.startswith("09") and len(num) == 11):
                        messagebox.showerror("Error", "Invalid GCash number!")
                        return
                    if not (pin.isdigit() and len(pin) == 6):
                        messagebox.showerror("Error", "PIN must be exactly 6 digits!")
                        return

                    messagebox.showinfo("Success", "Payment Successful!")
                    gc.destroy()
                    popup.destroy()
                    add_order_full(username, [{"name": product["name"], "price": product["price"], "quantity": qty}])

                ctk.CTkButton(gc, text="Pay Now", fg_color="#ff66aa", text_color="white", command=pay_gcash).pack(
                    pady=20)
            else:
                # Cash on Delivery
                add_order_full(username, [{"name": product["name"], "price": product["price"], "quantity": qty}])
                messagebox.showinfo("Order Placed", "Your COD order has been placed!")
                popup.destroy()

        ctk.CTkButton(btn_frame, text="Place Order", text_color="white", hover_color="#ff66aa", fg_color="#cc0066",
                      command=place_order, width=130).pack(side="left", padx=5)

    # ================= LOGOUT =================
    def logout():
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
            logout_callback()


    # ================= PROCESS ORDERS =================
    def process_single_order(user_email, product_name):
        time.sleep(1)
        orders = get_orders_by_user(user_email)
        target = None
        for ord_ in reversed(orders):
            if ord_["product_name"] == product_name and ord_["status"] == "Pending":
                target = ord_["id"]
                break
        if target is None:
            return
        update_order_status(target, "Processing")
        time.sleep(3)
        update_order_status(target, "Shipped")
        time.sleep(3)
        update_order_status(target, "Delivered")


    # ================= SIDEBAR BUTTONS =================
    buttons = [
        ("👤   Profile", show_profile),
        ("📦   Products", show_products),
        ("🛒   Cart", show_cart),
        ("📝   Orders", show_orders),
        ("🕒   Activity", show_browsing_history)
    ]


    for text, func in buttons:
        ctk.CTkButton(sidebar, text="     " + text, command=func,
                      fg_color="#ff99cc", hover_color="#ff66aa",
                      text_color="white", width=300, height=60,
                      corner_radius=0, font=("Arial", 25, "bold"), anchor="w").pack(pady=7)


    ctk.CTkButton(sidebar, text="     🔓   Logout", command=logout,
                  fg_color="#ff99cc", hover_color="#ff66aa",
                  text_color="white", width=300, height=60,
                  corner_radius=0, font=("Arial", 25, "bold"), anchor="w").pack(side="bottom", pady=0)


    show_profile()  # default page
