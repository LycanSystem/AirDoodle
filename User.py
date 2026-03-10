import subprocess
import sys
import tkinter as tk
from tkinter import messagebox

import mysql.connector
from PIL import Image, ImageTk

print(sys.executable)  # This will print the path to the Python interpreter being used

# MySQL Connection
def connect_db():
    return mysql.connector.connect(
        host="localhost", user="root", password="", database="AirDoodleDB"
    )


# Function to handle login
def login():
    user_id = entry_userid.get()
    pass_key = entry_passkey.get()

    if not user_id or not pass_key:
        messagebox.showwarning("Login Failed", "Please enter UserID and PassKey.")
        return

    db = connect_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE userid = %s AND passkey = %s", (user_id, pass_key))
    user = cursor.fetchone()
    db.close()

    if user:
        messagebox.showinfo("Login", "Login Successful!")
        root.destroy()  # Close login window

        try:
            # Trigger VirtualPainter.py with error handling
            virtual_painter_path = r"C:\Users\vipul\PycharmProjects\AirDoodle\VirtualPainter.py"

            # Run the command with error handling in place
            process = subprocess.Popen(["python", virtual_painter_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()  # Capture stdout and stderr

            if process.returncode != 0:
                error_message = stderr.decode("utf-8")
                messagebox.showerror("Execution Error", f"Error in executing VirtualPainter.py:\n{error_message}")
            else:
                print(stdout.decode("utf-8"))  # Optional: display standard output in the terminal
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while starting VirtualPainter.py: {str(e)}")
            print("Error:", e)
    else:
        messagebox.showerror("Login Failed", "Invalid UserID or PassKey.")


# Function to register a new user
def register():
    user_id = entry_userid.get()
    pass_key = entry_passkey.get()

    if not user_id or not pass_key:
        messagebox.showwarning("Registration Failed", "Please enter UserID and PassKey.")
        return

    db = connect_db()
    cursor = db.cursor()
    try:
        cursor.execute("INSERT INTO users (userid, passkey) VALUES (%s, %s)", (user_id, pass_key))
        db.commit()
        messagebox.showinfo("Success", "User Registered Successfully!")
    except mysql.connector.IntegrityError:
        messagebox.showerror("Error", "UserID already exists!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred during registration: {str(e)}")
    finally:
        db.close()


# Create the main window
root = tk.Tk()
root.title("AirDoodle Login")
root.geometry("400x450")
root.resizable(False, False)

# Load and display the AirDoodle logo
try:
    img = Image.open("AirDoodle.png")
    img = img.resize((150, 150), Image.Resampling.LANCZOS)
    logo = ImageTk.PhotoImage(img)
    label_logo = tk.Label(root, image=logo)
    label_logo.pack(pady=10)
except Exception as e:
    print("Error loading logo:", e)

# UserID Label & Entry
tk.Label(root, text="UserID:", font=("Arial", 12)).pack(pady=5)
entry_userid = tk.Entry(root, font=("Arial", 12))
entry_userid.pack(pady=5)

# PassKey Label & Entry
tk.Label(root, text="PassKey:", font=("Arial", 12)).pack(pady=5)
entry_passkey = tk.Entry(root, font=("Arial", 12), show="*")
entry_passkey.pack(pady=5)

# Buttons
tk.Button(root, text="Login", font=("Arial", 12), command=login).pack(pady=10)
tk.Button(root, text="Register", font=("Arial", 12), command=register).pack(pady=5)

# Run the application
root.mainloop()
