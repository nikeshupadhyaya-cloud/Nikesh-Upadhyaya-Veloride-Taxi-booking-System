import tkinter as tk
import database
from login_page import start_login_app
from passenger_dashboard import open_passenger_dashboard
from driver_dashboard import open_driver_dashboard
from admin_dashboard import open_admin_dashboard

WHITE = "#FFFFFF"


def launch_app():
    database.init_db()
    root = tk.Tk()
    root.title("VeloRide")
    root.geometry("440x620")
    root.configure(bg=WHITE)

    def clear():
        for widget in root.winfo_children():
            widget.destroy()

    def show_login():
        clear()
        root.geometry("440x620")
        start_login_app(
            parent=root,
            on_passenger_login=show_passenger,
            on_driver_login=show_driver,
            on_admin_login=show_admin,
        )

    def show_passenger(username):
        clear()
        root.geometry("820x500")
        open_passenger_dashboard(parent=root, username=username, on_logout=show_login)

    def show_driver(username):
        clear()
        root.geometry("820x500")
        open_driver_dashboard(parent=root, username=username, on_logout=show_login)

    def show_admin():
        clear()
        root.geometry("880x540")
        open_admin_dashboard(parent=root, on_logout=show_login)

    show_login()
    root.mainloop()


if __name__ == "__main__":
    launch_app()