import tkinter as tk
from tkinter import ttk, messagebox
import database

WHITE = "#FFFFFF"


def open_admin_dashboard(parent, on_logout):
    parent.configure(bg=WHITE)

    top = tk.Frame(parent, bg=WHITE, padx=15, pady=10)
    top.pack(fill="x")
    tk.Label(
        top,
        text="Admin Dashboard",
        font=("Arial", 13, "bold"),
        bg=WHITE,
        fg="#000000",
    ).pack(side="left")
    tk.Button(
        top,
        text="Back to Login",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=on_logout,
    ).pack(side="right")

    notebook = ttk.Notebook(parent)
    notebook.pack(fill="both", expand=True, padx=15, pady=10)

    bookings_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(bookings_tab, text="All Bookings")

    b_cols = ("id", "passenger", "pickup", "dropoff", "time", "fare", "payment", "status", "driver")
    b_tree = ttk.Treeview(bookings_tab, columns=b_cols, show="headings")
    for col in b_cols:
        b_tree.heading(col, text=col.capitalize())
        b_tree.column(col, width=88)
    b_tree.pack(fill="both", expand=True, pady=(0, 10))

    passengers_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(passengers_tab, text="Passenger Details")

    p_cols = ("id", "name", "username", "phone", "area", "payment")
    p_tree = ttk.Treeview(passengers_tab, columns=p_cols, show="headings")
    for col in p_cols:
        p_tree.heading(col, text=col.capitalize())
        p_tree.column(col, width=110)
    p_tree.pack(fill="both", expand=True, pady=(0, 10))

    drivers_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(drivers_tab, text="Driver Details")

    d_cols = ("id", "name", "phone", "license", "model", "plate", "exp", "status")
    d_tree = ttk.Treeview(drivers_tab, columns=d_cols, show="headings")
    for col in d_cols:
        d_tree.heading(col, text=col.capitalize())
        d_tree.column(col, width=95)
    d_tree.pack(fill="both", expand=True, pady=(0, 10))

    users_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(users_tab, text="All Users")

    u_cols = ("id", "name", "username", "role")
    u_tree = ttk.Treeview(users_tab, columns=u_cols, show="headings")
    for col in u_cols:
        u_tree.heading(col, text=col.capitalize())
        u_tree.column(col, width=150)
    u_tree.pack(fill="both", expand=True, pady=(0, 10))

    def load_data():
        for item in b_tree.get_children():
            b_tree.delete(item)
        for row in database.get_all_bookings():
            b_id, passenger, pickup, dropoff, sched, dist, fare, p_method, p_status, status, driver = row
            b_tree.insert(
                "",
                tk.END,
                values=(b_id, passenger, pickup, dropoff, sched, f"NPR {fare}", f"{p_method} ({p_status})", status, driver or "-"),
            )

        for item in p_tree.get_children():
            p_tree.delete(item)
        for row in database.get_all_passengers():
            p_tree.insert("", tk.END, values=row)

        for item in d_tree.get_children():
            d_tree.delete(item)
        for row in database.get_all_drivers():
            d_tree.insert("", tk.END, values=row)

        for item in u_tree.get_children():
            u_tree.delete(item)
        for row in database.get_all_users():
            u_tree.insert("", tk.END, values=row)

    def mark_completed():
        selected = b_tree.selection()
        if not selected:
            messagebox.showinfo("Select Row", "Select a booking first.")
            return
        b_id = b_tree.item(selected[0], "values")[0]
        database.complete_booking(b_id)
        load_data()

    btn_row = tk.Frame(bookings_tab, bg=WHITE)
    btn_row.pack(fill="x")
    tk.Button(
        btn_row,
        text="Mark Completed",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=mark_completed,
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        btn_row,
        text="Refresh",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_data,
    ).pack(side="left")

    tk.Button(
        passengers_tab,
        text="Refresh Passengers",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_data,
    ).pack(anchor="w")
    tk.Button(
        drivers_tab,
        text="Refresh Drivers",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_data,
    ).pack(anchor="w")
    tk.Button(
        users_tab,
        text="Refresh Users",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_data,
    ).pack(anchor="w")

    load_data()