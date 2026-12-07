import mysql.connector
from mysql.connector import Error

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "nikesh12345" 
DB_NAME = "veloride_db"


def get_connection(include_db=True):
    config = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
    }
    if include_db:
        config["database"] = DB_NAME
    return mysql.connector.connect(**config)


def calculate_npr_fare(distance_km):
    base_fare = 58
    per_km_rate = 60
    return round(base_fare + (float(distance_km) * per_km_rate))


def init_db():
    conn = get_connection(include_db=False)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.commit()
    cursor.close()
    conn.close()

    conn = get_connection(include_db=True)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(120),
            username VARCHAR(120) UNIQUE NOT NULL,
            password VARCHAR(120) NOT NULL,
            role VARCHAR(30) NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS passengers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNIQUE,
            full_name VARCHAR(120) NOT NULL,
            username VARCHAR(120) UNIQUE NOT NULL,
            phone VARCHAR(30),
            default_area VARCHAR(120),
            preferred_payment VARCHAR(40) DEFAULT 'eSewa',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drivers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNIQUE,
            full_name VARCHAR(120) NOT NULL,
            username VARCHAR(120) UNIQUE NOT NULL,
            phone VARCHAR(30),
            license_no VARCHAR(60),
            vehicle_model VARCHAR(80),
            plate_no VARCHAR(40),
            experience_years INT DEFAULT 0,
            status VARCHAR(30) DEFAULT 'AVAILABLE',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            passenger_name VARCHAR(120) NOT NULL,
            pickup VARCHAR(150) NOT NULL,
            dropoff VARCHAR(150) NOT NULL,
            scheduled_time VARCHAR(80) NOT NULL,
            distance_km DECIMAL(6,2) DEFAULT 1.00,
            fare_npr INT DEFAULT 118,
            payment_method VARCHAR(40) DEFAULT 'eSewa',
            payment_status VARCHAR(30) DEFAULT 'UNPAID',
            status VARCHAR(30) DEFAULT 'PENDING',
            driver_name VARCHAR(120)
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def register_user(
    full_name,
    username,
    password,
    role,
    phone="",
    default_area="",
    preferred_payment="eSewa",
    license_no="",
    vehicle_model="",
    plate_no="",
    experience_years=0,
):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (full_name, username, password, role)
            VALUES (%s, %s, %s, %s)
            """,
            (full_name, username, password, role),
        )
        user_id = cursor.lastrowid

        if role == "Passenger":
            cursor.execute(
                """
                INSERT INTO passengers (
                    user_id, full_name, username, phone, default_area, preferred_payment
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user_id, full_name, username, phone, default_area, preferred_payment or "eSewa"),
            )
        elif role == "Driver":
            cursor.execute(
                """
                INSERT INTO drivers (
                    user_id, full_name, username, phone, license_no,
                    vehicle_model, plate_no, experience_years, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'AVAILABLE')
                """,
                (
                    user_id,
                    full_name,
                    username,
                    phone,
                    license_no,
                    vehicle_model,
                    plate_no,
                    int(experience_years or 0),
                ),
            )

        conn.commit()
        return True, "Account created."
    except Error as err:
        if err.errno == 1062:
            return False, "Username already exists."
        return False, f"Database error: {err}"
    finally:
        cursor.close()
        conn.close()


def login_user(username, password, role):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, full_name, username, role
        FROM users
        WHERE username = %s AND password = %s AND role = %s
        """,
        (username, password, role),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def get_all_passengers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, full_name, username, phone, default_area, preferred_payment
        FROM passengers
        ORDER BY id DESC
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_all_drivers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, full_name, phone, license_no, vehicle_model, plate_no, experience_years, status
        FROM drivers
        ORDER BY id DESC
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def create_booking(passenger_name, pickup, dropoff, scheduled_time, distance_km, payment_method):
    fare_npr = calculate_npr_fare(distance_km)
    pay_status = "PAID" if payment_method in ("eSewa", "Khalti", "IME Pay", "Mobile Banking") else "UNPAID"

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO bookings (
            passenger_name, pickup, dropoff, scheduled_time,
            distance_km, fare_npr, payment_method, payment_status, status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'PENDING')
        """,
        (passenger_name, pickup, dropoff, scheduled_time, distance_km, fare_npr, payment_method, pay_status),
    )
    conn.commit()
    booking_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return booking_id, fare_npr


def get_all_bookings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, passenger_name, pickup, dropoff, scheduled_time,
               distance_km, fare_npr, payment_method, payment_status, status, driver_name
        FROM bookings
        ORDER BY id DESC
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_passenger_bookings(passenger_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, pickup, dropoff, scheduled_time, fare_npr, payment_method, payment_status, status, driver_name
        FROM bookings
        WHERE passenger_name = %s
        ORDER BY id DESC
        """,
        (passenger_name,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, full_name, username, role
        FROM users
        ORDER BY id DESC
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def accept_booking(booking_id, driver_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE bookings
        SET status = 'ACCEPTED', driver_name = %s
        WHERE id = %s
        """,
        (driver_name, booking_id),
    )
    conn.commit()
    cursor.close()
    conn.close()


def complete_booking(booking_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE bookings
        SET status = 'COMPLETED', payment_status = 'PAID'
        WHERE id = %s
        """,
        (booking_id,),
    )
    conn.commit()
    cursor.close()
    conn.close()