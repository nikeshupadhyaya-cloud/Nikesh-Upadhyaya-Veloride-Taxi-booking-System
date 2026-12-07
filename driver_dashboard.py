import tkinter as tk
from tkinter import ttk, messagebox
import database

WHITE = "#FFFFFF"


def open_driver_dashboard(parent, username, on_logout):
    parent.configure(bg=WHITE)

    top = tk.Frame(parent, bg=WHITE, padx=15, pady=10)
    top.pack(fill="x")
    tk.Label(
        top,
        text=f"Driver Dashboard - {username}",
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

    cols = ("id", "passenger", "pickup", "dropoff", "time", "fare", "payment", "status")

    pending_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(pending_tab, text="Available Ride Requests")
    pending_tree = ttk.Treeview(pending_tab, columns=cols, show="headings")
    for col in cols:
        pending_tree.heading(col, text=col.capitalize())
        pending_tree.column(col, width=90)
    pending_tree.pack(fill="both", expand=True, pady=(0, 10))

    my_tab = tk.Frame(notebook, bg=WHITE, padx=15, pady=15)
    notebook.add(my_tab, text="My Trips")
    my_tree = ttk.Treeview(my_tab, columns=cols, show="headings")
    for col in cols:
        my_tree.heading(col, text=col.capitalize())
        my_tree.column(col, width=90)
    my_tree.pack(fill="both", expand=True, pady=(0, 10))

    def load_jobs():
        for item in pending_tree.get_children():
            pending_tree.delete(item)
        for item in my_tree.get_children():
            my_tree.delete(item)

        for row in database.get_all_bookings():
            b_id, passenger, pickup, dropoff, sched, dist, fare, p_method, p_status, status, driver = row
            values = (b_id, passenger, pickup, dropoff, sched, f"NPR {fare}", f"{p_method} ({p_status})", status)
            if status == "PENDING":
                pending_tree.insert("", tk.END, values=values)
            elif driver == username:
                my_tree.insert("", tk.END, values=values)

    def accept_selected():
        selected = pending_tree.selection()
        if not selected:
            messagebox.showinfo("Select Ride", "Select a pending ride first.")
            return
        b_id = pending_tree.item(selected[0], "values")[0]
        database.accept_booking(b_id, username)
        load_jobs()
        messagebox.showinfo("Accepted", f"You accepted booking #{b_id}.")

    def complete_selected():
        selected = my_tree.selection()
        if not selected:
            messagebox.showinfo("Select Trip", "Select one of your active trips first.")
            return
        b_id = my_tree.item(selected[0], "values")[0]
        database.complete_booking(b_id)
        load_jobs()
        messagebox.showinfo("Completed", f"Booking #{b_id} completed & marked PAID.")

    btn_bar = tk.Frame(pending_tab, bg=WHITE)
    btn_bar.pack(fill="x")
    tk.Button(
        btn_bar,
        text="Accept Ride",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=accept_selected,
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        btn_bar,
        text="Refresh",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_jobs,
    ).pack(side="left")

    my_btn_bar = tk.Frame(my_tab, bg=WHITE)
    my_btn_bar.pack(fill="x")
    tk.Button(
        my_btn_bar,
        text="Mark Completed",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=complete_selected,
    ).pack(side="left", padx=(0, 8))
    tk.Button(
        my_btn_bar,
        text="Refresh",
        bg=WHITE,
        fg="#000000",
        activebackground=WHITE,
        command=load_jobs,
    ).pack(side="left")

    load_jobs()