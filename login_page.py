import tkinter as tk
from tkinter import ttk, messagebox
import database

WHITE = "#FFFFFF"


def start_login_app(parent, on_passenger_login, on_driver_login, on_admin_login):
    parent.configure(bg=WHITE)

    role_var = tk.StringVar(value="Passenger")
    mode_var = tk.StringVar(value="Login")
    ui_ready = False

    tk.Label(
        parent,
        text="VeloRide Taxi System",
        font=("Arial", 16, "bold"),
        bg=WHITE,
        fg="#000000",
    ).pack(pady=12)

    form = tk.Frame(parent, bg=WHITE, padx=24, pady=6)
    form.pack(fill="both", expand=True)

    # Current role indicator + digital switch button
    role_bar = tk.Frame(form, bg=WHITE)
    role_bar.pack(fill="x", pady=(0, 8))

    role_badge = tk.Label(
        role_bar,
        text="Passenger Login",
        font=("Consolas", 10, "bold"),
        bg=WHITE,
        fg="#000000",
        bd=1,
        relief="solid",
        padx=10,
        pady=3,
    )
    role_badge.pack(side="left")

    def update_fields():
        if not ui_ready:
            return
        current_role = role_var.get()
        role_badge.config(
            text=f"{current_role} {'Register' if mode_var.get() == 'Register' else 'Login'}"
        )
        switch_role_btn.config(
            text="Switch to Driver Login" if current_role == "Passenger" else "Switch to Passenger Login"
        )

        if mode_var.get() == "Register":
            name_frame.pack(fill="x", pady=3, before=user_frame)
            if current_role == "Passenger":
                driver_extra_frame.pack_forget()
                passenger_extra_frame.pack(fill="x", pady=3, after=pass_frame)
            else:
                passenger_extra_frame.pack_forget()
                driver_extra_frame.pack(fill="x", pady=3, after=pass_frame)
        else:
            name_frame.pack_forget()
            passenger_extra_frame.pack_forget()
            driver_extra_frame.pack_forget()

    def switch_role():
        role_var.set("Driver" if role_var.get() == "Passenger" else "Passenger")
        update_fields()

    switch_role_btn = tk.Button(
        role_bar,
        text="Switch to Driver Login",
        font=("Consolas", 9, "bold"),
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        bd=1,
        relief="groove",
        padx=10,
        pady=3,
        command=switch_role,
    )
    switch_role_btn.pack(side="right")

    name_frame = tk.Frame(form, bg=WHITE)
    tk.Label(name_frame, text="Full Name", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_name = tk.Entry(name_frame, bg=WHITE, fg="#000000")
    entry_name.pack(fill="x")

    user_frame = tk.Frame(form, bg=WHITE)
    user_frame.pack(fill="x", pady=4)
    tk.Label(user_frame, text="Email or Username", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_user = tk.Entry(user_frame, bg=WHITE, fg="#000000")
    entry_user.pack(fill="x")

    pass_frame = tk.Frame(form, bg=WHITE)
    pass_frame.pack(fill="x", pady=4)
    tk.Label(pass_frame, text="Password", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_pass = tk.Entry(pass_frame, show="*", bg=WHITE, fg="#000000")
    entry_pass.pack(fill="x")

    passenger_extra_frame = tk.Frame(form, bg=WHITE)
    tk.Label(passenger_extra_frame, text="Phone Number", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_p_phone = tk.Entry(passenger_extra_frame, bg=WHITE, fg="#000000")
    entry_p_phone.pack(fill="x", pady=(0, 3))

    tk.Label(passenger_extra_frame, text="Default Pickup Area", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_area = tk.Entry(passenger_extra_frame, bg=WHITE, fg="#000000")
    entry_area.pack(fill="x", pady=(0, 3))

    tk.Label(passenger_extra_frame, text="Preferred Payment Method", bg=WHITE, fg="#000000").pack(anchor="w")
    pay_cb = ttk.Combobox(
        passenger_extra_frame,
        values=["eSewa", "Khalti", "IME Pay", "Mobile Banking", "Cash"],
        state="readonly",
    )
    pay_cb.set("eSewa")
    pay_cb.pack(fill="x", pady=(0, 3))

    driver_extra_frame = tk.Frame(form, bg=WHITE)
    tk.Label(driver_extra_frame, text="Phone Number", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_d_phone = tk.Entry(driver_extra_frame, bg=WHITE, fg="#000000")
    entry_d_phone.pack(fill="x", pady=(0, 3))

    tk.Label(driver_extra_frame, text="Driving License No.", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_license = tk.Entry(driver_extra_frame, bg=WHITE, fg="#000000")
    entry_license.pack(fill="x", pady=(0, 3))

    tk.Label(driver_extra_frame, text="Taxi Model (e.g., Suzuki Swift)", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_model = tk.Entry(driver_extra_frame, bg=WHITE, fg="#000000")
    entry_model.pack(fill="x", pady=(0, 3))

    tk.Label(driver_extra_frame, text="Plate Number (e.g., BA 2 JA 1234)", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_plate = tk.Entry(driver_extra_frame, bg=WHITE, fg="#000000")
    entry_plate.pack(fill="x", pady=(0, 3))

    tk.Label(driver_extra_frame, text="Years of Experience", bg=WHITE, fg="#000000").pack(anchor="w")
    entry_exp = tk.Entry(driver_extra_frame, bg=WHITE, fg="#000000")
    entry_exp.pack(fill="x", pady=(0, 3))

    def submit():
        full_name = entry_name.get().strip()
        user = entry_user.get().strip()
        pwd = entry_pass.get().strip()
        role = role_var.get()

        if not user or not pwd:
            messagebox.showwarning("Missing Info", "Enter email/username and password.")
            return

        if mode_var.get() == "Register":
            exp_text = entry_exp.get().strip()
            exp_years = int(exp_text) if exp_text.isdigit() else 0
            phone_val = entry_p_phone.get().strip() if role == "Passenger" else entry_d_phone.get().strip()

            ok, msg = database.register_user(
                full_name or user,
                user,
                pwd,
                role,
                phone=phone_val,
                default_area=entry_area.get().strip(),
                preferred_payment=pay_cb.get(),
                license_no=entry_license.get().strip(),
                vehicle_model=entry_model.get().strip(),
                plate_no=entry_plate.get().strip(),
                experience_years=exp_years,
            )
            if not ok:
                messagebox.showerror("Error", msg)
                return
            display_name = full_name or user
        else:
            account = database.login_user(user, pwd, role)
            if not account:
                messagebox.showerror("Login Failed", f"Invalid {role} login.")
                return
            display_name = account[1] or account[2]

        if role == "Passenger":
            on_passenger_login(display_name)
        else:
            on_driver_login(display_name)

    tk.Button(
        form,
        textvariable=mode_var,
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=submit,
    ).pack(fill="x", pady=12)

    def toggle_mode():
        if mode_var.get() == "Login":
            mode_var.set("Register")
            toggle_btn.config(text="Already have an account? Login")
        else:
            mode_var.set("Login")
            toggle_btn.config(text="Create a new account")
        update_fields()

    toggle_btn = tk.Button(
        form,
        text="Create a new account",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        relief="flat",
        command=toggle_mode,
    )
    toggle_btn.pack(pady=4)

    tk.Button(
        parent,
        text="Admin Login",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=on_admin_login,
    ).pack(pady=10)

    ui_ready = True
    update_fields()