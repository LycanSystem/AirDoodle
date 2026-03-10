import os
import cv2
import numpy as np
import HandTrackingModule as htm
import subprocess
import tkinter as tk
from tkinter import messagebox

import mysql.connector
from PIL import Image, ImageTk


########################################## LOGIN / USER REG ##############################################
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

        #try:
            #Trigger VirtualPainter.py with error handling
            #virtual_painter_path = r"C:\Users\vipul\PycharmProjects\AirDoodle\VirtualPainter.py"

            # Run the command with error handling in place
            #process = subprocess.Popen(["python", virtual_painter_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            #stdout, stderr = process.communicate()  # Capture stdout and stderr

            #if process.returncode != 0:
                #error_message = stderr.decode("utf-8")
                #messagebox.showerror("Execution Error", f"Error in executing VirtualPainter.py:\n{error_message}")
           # else:
             #   print(stdout.decode("utf-8"))  # Optional: display standard output in the terminal
        #except Exception as e:
          #  messagebox.showerror("Error", f"An error occurred while starting VirtualPainter.py: {str(e)}")
            #print("Error:", e)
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

#### APPLICATION PART ##################################################################################

####Variables set eka #######
brushThickness = 15
eraserThickness = 50

#############################

folderPath = r"C:\Users\vipul\PycharmProjects\AirDoodle\Header"
myList = os.listdir(folderPath)
print(myList)

overlayList = []
for imPath in myList:
    image = cv2.imread(f'{folderPath}/{imPath}')
    overlayList.append(image)
    print(len(overlayList))

header = overlayList[0]
drawColor = (0,0,255)#defualt i made this is red so its easier to navigate without freezing

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

detector = htm.handDetector(detectionCon=0.85)
xp, yp = 0,0
imgCanvas = np.zeros((720, 1280, 3), np.uint8)
while True:
    #import image
    success, img = cap.read()
    img = cv2.flip(img, 1)

    #display hand landmakrs
    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if len(lmList)!= 0:

        #print(lmList)

#tip of index and middle finger
        x1, y1 = lmList[8][1:]
        x2, y2 = lmList[12][1:]

    #check which fingers are up to track accurately

    fingers = detector.fingersUp()
    #print(fingers)
    #if selection gesture ( 2 fingers )
    if fingers[1] and fingers[2]:
        xp, yp = 0, 0 #will make sure that the previous and new points aare seperate when drawing
        print("selection Mode")
        #check for the click #Colors configuration tika
        if y1 < 125:
            if 250<x1<450:
                header = overlayList[0]
                drawColor = (0,0,255)
            elif 550 < x1 < 750:
                header = overlayList[1]
                drawColor = (255, 0, 0)
            elif 800 < x1 < 950:
                header = overlayList[2]
                drawColor = (0, 255, 0)
            elif 1050 < x1 < 1200:
                header = overlayList[3]
                drawColor = (0,0,0)
            #elif 1250 < x1 <1280:
               # header = overlayList[4]#when needed to save from the save icon

        cv2.rectangle(img, (x1, y1 - 25), (x2, y2 + 25), drawColor, cv2.FILLED)


    #If drawing mode ( index finger )
    if fingers[1] and fingers[2]==False:
        cv2.circle(img, (x1, y1), 15, drawColor,cv2.FILLED)
        print("Drawing Mode")
        if xp==0 and yp==0:
            xp,yp = x1, y1

        if drawColor == (0,0,0):
            cv2.line(img, (xp, yp), (x1, y1), drawColor, eraserThickness)
            cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, eraserThickness)
        else:

            cv2.line(img, (xp,yp),(x1,y1),drawColor, brushThickness)
            cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)

        xp, yp = x1, y1

    # Reset canvas when only the thumb is up
    if fingers[0] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
        imgCanvas = np.zeros((720, 1280, 3), np.uint8)

    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
    imgInv = cv2.cvtColor(imgInv,cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img,imgInv)
    img = cv2.bitwise_or(img, imgCanvas)

#set the header images
    img[0:125, 0:1280] = header  # Match slice dimensions with the header image
    #img = cv2.addWeighted(img, 0.5, imgCanvas,0.5,0)
    cv2.imshow("Image", img)
    cv2.imshow("Canvas", imgCanvas)
    cv2.waitKey(1)
