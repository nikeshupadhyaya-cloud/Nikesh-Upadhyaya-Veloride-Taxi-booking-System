import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import database

WHITE = "#FFFFFF"


def create_time_picker(parent):
    frame = tk.Frame(parent, bg=WHITE)
    today = datetime.now()
    dates = [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(14)]
    hours = [f"{h:02d}" for h in range(1, 13)]
    minutes = ["00", "15", "30", "45"]
    ampm = ["AM", "PM"]

    date_cb = ttk.Combobox(frame, values=dates, width=12, state="readonly")
    date_cb.current(0)
    date_cb.pack(side="left", padx=2)

    hour_cb = ttk.Combobox(frame, values=hours, width=4, state="readonly")
    hour_cb.set("09")
    hour_cb.pack(side="left", padx=2)

    min_cb = ttk.Combobox(frame, values=minutes, width=4, state="readonly")
    min_cb.set("00")
    min_cb.pack(side="left", padx=2)

    ampm_cb = ttk.Combobox(frame, values=ampm, width=4, state="readonly")
    ampm_cb.set("AM")
    ampm_cb.pack(side="left", padx=2)

    return frame, date_cb, hour_cb, min_cb, ampm_cb


def open_passenger_dashboard(parent, username, on_logout):
    parent.configure(bg=WHITE)

    top = tk.Frame(parent, bg=WHITE, padx=15, pady=10)
    top.pack(fill="x")
    tk.Label(
        top,
        text=f"Passenger Dashboard - {username}",
        font=("Arial", 13, "bold"),
        bg=WHITE,
        fg="#000000",
    ).pack(side="left")
    tk.Button(
        top,
        text="Logout",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=on_logout,
    ).pack(side="right")

    notebook = ttk.Notebook(parent)
    notebook.pack(fill="both", expand=True, padx=15, pady=10)

    book_tab = tk.Frame(notebook, bg=WHITE, padx=20, pady=15)
    notebook.add(book_tab, text="Book a Taxi")

    tk.Label(book_tab, text="Pickup Location", bg=WHITE, fg="#000000").pack(anchor="w")
    pickup_entry = tk.Entry(book_tab, bg=WHITE, fg="#000000")
    pickup_entry.pack(fill="x", pady=(2, 8))

    tk.Label(book_tab, text="Drop-off Location", bg=WHITE, fg="#000000").pack(anchor="w")
    dropoff_entry = tk.Entry(book_tab, bg=WHITE, fg="#000000")
    dropoff_entry.pack(fill="x", pady=(2, 8))

    tk.Label(book_tab, text="Date & Time", bg=WHITE, fg="#000000").pack(anchor="w")
    picker, date_cb, hour_cb, min_cb, ampm_cb = create_time_picker(book_tab)
    picker.pack(anchor="w", pady=(2, 8))

    dist_row = tk.Frame(book_tab, bg=WHITE)
    dist_row.pack(fill="x", pady=(2, 8))
    tk.Label(dist_row, text="Estimated Distance (km):", bg=WHITE, fg="#000000").pack(side="left")
    dist_entry = tk.Entry(dist_row, width=10, bg=WHITE, fg="#000000")
    dist_entry.insert(0, "3")
    dist_entry.pack(side="left", padx=8)

    fare_label = tk.Label(
        dist_row,
        text="Estimated Fare: NPR 238",
        font=("Arial", 10, "bold"),
        bg=WHITE,
        fg="#000000",
    )
    fare_label.pack(side="left", padx=12)

    def update_fare(*args):
        try:
            km = float(dist_entry.get().strip())
            if km < 0:
                km = 0
            fare = database.calculate_npr_fare(km)
            fare_label.config(text=f"Estimated Fare: NPR {fare}")
        except ValueError:
            fare_label.config(text="Estimated Fare: NPR --")

    dist_entry.bind("<KeyRelease>", update_fare)

    tk.Label(book_tab, text="Select Payment Method (NPR)", bg=WHITE, fg="#000000").pack(anchor="w", pady=(4, 2))
    pay_var = tk.StringVar(value="eSewa")
    pay_frame = tk.Frame(book_tab, bg=WHITE)
    pay_frame.pack(anchor="w", pady=(0, 12))

    for method in ["eSewa", "Khalti", "IME Pay", "Mobile Banking", "Cash"]:
        tk.Radiobutton(
            pay_frame,
            text=method,
            variable=pay_var,
            value=method,
            bg=WHITE,
            fg="#000000",
            activebackground=WHITE,
            selectcolor=WHITE,
        ).pack(side="left", padx=6)

    history_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(history_tab, text="My Bookings")

    cols = ("id", "pickup", "dropoff", "time", "fare", "payment", "pay_status", "status", "driver")
    tree = ttk.Treeview(history_tab, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col.replace("_", " ").capitalize())
        tree.column(col, width=82)
    tree.pack(fill="both", expand=True, pady=(0, 10))

    def load_my_bookings():
        for item in tree.get_children():
            tree.delete(item)
        for row in database.get_passenger_bookings(username):
            b_id, pickup, dropoff, sched, fare, p_method, p_status, status, driver = row
            tree.insert(
                "",
                tk.END,
                values=(b_id, pickup, dropoff, sched, f"NPR {fare}", p_method, p_status, status, driver or "-"),
            )

    def confirm_booking():
        pickup = pickup_entry.get().strip()
        dropoff = dropoff_entry.get().strip()
        sched = f"{date_cb.get()} {hour_cb.get()}:{min_cb.get()} {ampm_cb.get()}"
        method = pay_var.get()

        if not pickup or not dropoff:
            messagebox.showwarning("Missing Info", "Enter pickup and drop-off locations.")
            return

        try:
            km = float(dist_entry.get().strip())
            if km <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Distance", "Enter a valid distance in km (e.g., 4.5).")
            return

        b_id, fare_npr = database.create_booking(username, pickup, dropoff, sched, km, method)
        pickup_entry.delete(0, tk.END)
        dropoff_entry.delete(0, tk.END)
        load_my_bookings()
        messagebox.showinfo(
            "Booking Confirmed",
            f"Booking #{b_id} confirmed!\nFare: NPR {fare_npr}\nPayment Method: {method}",
        )

    tk.Button(
        book_tab,
        text="Confirm Booking & Pay",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=confirm_booking,
    ).pack(fill="x", pady=5)
    tk.Button(
        history_tab,
        text="Refresh",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_my_bookings,
    ).pack(anchor="w")

    load_my_bookings()