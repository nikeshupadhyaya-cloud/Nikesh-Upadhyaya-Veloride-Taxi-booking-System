import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import database

BG_DARK = "#121212"
CARD_BG = "#1E1E1E"
AMBER = "#F5A623"
TEXT_WHITE = "#FFFFFF"


def create_time_picker(parent):
    picker_frame = tk.Frame(parent, bg=CARD_BG)

    today = datetime.now()
    dates = [(today + timedelta(days=i)).strftime("%Y-%m-%d (%a)") for i in range(14)]
    hours = [f"{h:02d}" for h in range(1, 13)]
    minutes = ["00", "15", "30", "45"]
    ampm = ["AM", "PM"]

    date_cb = ttk.Combobox(picker_frame, values=dates, width=16, state="readonly")
    date_cb.current(0)
    date_cb.pack(side="left", padx=(0, 6))

    hour_cb = ttk.Combobox(picker_frame, values=hours, width=4, state="readonly")
    hour_cb.set("09")
    hour_cb.pack(side="left", padx=2)

    tk.Label(picker_frame, text=":", bg=CARD_BG, fg=TEXT_WHITE).pack(side="left")

    min_cb = ttk.Combobox(picker_frame, values=minutes, width=4, state="readonly")
    min_cb.set("00")
    min_cb.pack(side="left", padx=2)

    ampm_cb = ttk.Combobox(picker_frame, values=ampm, width=4, state="readonly")
    ampm_cb.set("AM")
    ampm_cb.pack(side="left", padx=(4, 0))

    return picker_frame, date_cb, hour_cb, min_cb, ampm_cb


def open_user_dashboard(parent, default_role="Passenger", username="User", on_logout=None):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TNotebook", background=BG_DARK, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background="#2C2C2C",
        foreground=TEXT_WHITE,
        padding=[16, 8],
        font=("Segoe UI", 10, "bold"),
    )
    style.map("TNotebook.Tab", background=[("selected", AMBER)], foreground=[("selected", "#000000")])

    header = tk.Frame(parent, bg=BG_DARK)
    header.pack(fill="x", padx=20, pady=12)
    tk.Label(
        header, text="VELORIDE", font=("Segoe UI", 18, "bold"), bg=BG_DARK, fg=AMBER
    ).pack(side="left")

    if on_logout:
        tk.Button(
            header,
            text="Logout",
            font=("Segoe UI", 9, "bold"),
            bg="#2C2C2C",
            fg=TEXT_WHITE,
            relief="flat",
            padx=10,
            pady=4,
            command=on_logout,
        ).pack(side="right", padx=(10, 0))

    tk.Label(
        header, text=f"Signed in: {username}", font=("Segoe UI", 10), bg=BG_DARK, fg=TEXT_WHITE
    ).pack(side="right")

    notebook = ttk.Notebook(parent)
    notebook.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    passenger_tab = tk.Frame(notebook, bg=CARD_BG, padx=25, pady=20)
    notebook.add(passenger_tab, text="Passenger: Book a Taxi")

    tk.Label(
        passenger_tab, text="Request a Ride", font=("Segoe UI", 14, "bold"), bg=CARD_BG, fg=AMBER
    ).pack(anchor="w", pady=(0, 12))

    tk.Label(passenger_tab, text="Pickup Location", bg=CARD_BG, fg=TEXT_WHITE).pack(anchor="w")
    pickup_entry = tk.Entry(
        passenger_tab, bg="#2C2C2C", fg=TEXT_WHITE, insertbackground=TEXT_WHITE, relief="flat"
    )
    pickup_entry.pack(fill="x", ipady=6, pady=(2, 10))

    tk.Label(passenger_tab, text="Drop-off Destination", bg=CARD_BG, fg=TEXT_WHITE).pack(anchor="w")
    dropoff_entry = tk.Entry(
        passenger_tab, bg="#2C2C2C", fg=TEXT_WHITE, insertbackground=TEXT_WHITE, relief="flat"
    )
    dropoff_entry.pack(fill="x", ipady=6, pady=(2, 12))

    tk.Label(passenger_tab, text="Pickup Date & Time", bg=CARD_BG, fg=TEXT_WHITE).pack(anchor="w", pady=(0, 4))
    picker_ui, date_cb, hour_cb, min_cb, ampm_cb = create_time_picker(passenger_tab)
    picker_ui.pack(anchor="w", pady=(0, 16))

    driver_tab = tk.Frame(notebook, bg=CARD_BG, padx=25, pady=20)
    notebook.add(driver_tab, text="Driver: Active Jobs")

    tk.Label(
        driver_tab, text="Incoming Ride Requests", font=("Segoe UI", 14, "bold"), bg=CARD_BG, fg=AMBER
    ).pack(anchor="w", pady=(0, 10))

    driver_jobs_list = tk.Listbox(
        driver_tab,
        bg="#2C2C2C",
        fg=TEXT_WHITE,
        font=("Segoe UI", 10),
        selectbackground=AMBER,
        selectforeground="#000000",
        relief="flat",
    )
    driver_jobs_list.pack(fill="both", expand=True, pady=(0, 12))

    booking_ids = []

    def refresh_bookings():
        driver_jobs_list.delete(0, tk.END)
        booking_ids.clear()
        for row in database.get_all_bookings():
            b_id, passenger, pickup, dropoff, sched, status, driver = row
            booking_ids.append(b_id)
            driver_text = f" (Driver: {driver})" if driver else ""
            line = f"#{b_id} | {sched} | {pickup} -> {dropoff} | {passenger} [{status}]{driver_text}"
            driver_jobs_list.insert(tk.END, line)

    def book_ride():
        pickup = pickup_entry.get().strip()
        dropoff = dropoff_entry.get().strip()
        scheduled_time = f"{date_cb.get()} at {hour_cb.get()}:{min_cb.get()} {ampm_cb.get()}"

        if not pickup or not dropoff:
            messagebox.showwarning("Missing Details", "Enter pickup and drop-off locations.")
            return

        b_id = database.create_booking(username, pickup, dropoff, scheduled_time)
        refresh_bookings()
        messagebox.showinfo("Booked", f"Booking #{b_id} saved for {scheduled_time}.")
        pickup_entry.delete(0, tk.END)
        dropoff_entry.delete(0, tk.END)

    tk.Button(
        passenger_tab,
        text="Confirm Booking",
        font=("Segoe UI", 11, "bold"),
        bg=AMBER,
        fg="#000000",
        relief="flat",
        command=book_ride,
    ).pack(fill="x", ipady=8)

    def accept_job():
        selected = driver_jobs_list.curselection()
        if not selected:
            messagebox.showinfo("Select Job", "Click a ride request first.")
            return
        b_id = booking_ids[selected[0]]
        database.accept_booking(b_id, username)
        refresh_bookings()

    btn_row = tk.Frame(driver_tab, bg=CARD_BG)
    btn_row.pack(fill="x")

    tk.Button(
        btn_row,
        text="Accept Selected Ride",
        font=("Segoe UI", 11, "bold"),
        bg=AMBER,
        fg="#000000",
        relief="flat",
        command=accept_job,
    ).pack(side="left", expand=True, fill="x", padx=(0, 6), ipady=8)

    tk.Button(
        btn_row,
        text="Refresh",
        font=("Segoe UI", 11, "bold"),
        bg="#2C2C2C",
        fg=TEXT_WHITE,
        relief="flat",
        command=refresh_bookings,
    ).pack(side="right", fill="x", padx=(6, 0), ipadx=12, ipady=8)

    refresh_bookings()

    if default_role == "Driver":
        notebook.select(driver_tab)
    else:
        notebook.select(passenger_tab)