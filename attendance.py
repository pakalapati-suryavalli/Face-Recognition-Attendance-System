import cv2
import pandas as pd
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import os

# Create attendance file if not exists
FILE = "attendance.csv"
if not os.path.exists(FILE):
    df = pd.DataFrame(columns=["Name", "Date", "Time", "Status"])
    df.to_csv(FILE, index=False)

# Load face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

students = {}

def register_student():
    name = entry_name.get()
    if not name:
        messagebox.showerror("Error", "Enter student name!")
        return
    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Info", f"Camera opens! Look at camera. Press 'S' to save photo for {name}")
    while True:
        ret, frame = cap.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.imshow("Register - Press S to Save", frame)
        key = cv2.waitKey(1)
        if key == ord('s') and len(faces) > 0:
            face_img = gray[y:y+h, x:x+w]
            os.makedirs("faces", exist_ok=True)
            cv2.imwrite(f"faces/{name}.jpg", face_img)
            students[name] = face_img
            messagebox.showinfo("Success", f"{name} registered!")
            break
        elif key == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

def mark_attendance():
    if not students:
        messagebox.showerror("Error", "No students registered!")
        return
    cap = cv2.VideoCapture(0)
    messagebox.showinfo("Info", "Camera opens! Press 'M' to mark attendance, 'Q' to quit")
    marked = []
    while True:
        ret, frame = cap.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            cv2.putText(frame, "Face Detected", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
        cv2.imshow("Mark Attendance - Press M to Mark, Q to Quit", frame)
        key = cv2.waitKey(1)
        if key == ord('m') and len(faces) > 0:
            now = datetime.now()
            for name in students:
                if name not in marked:
                    df = pd.read_csv(FILE)
                    new_row = {"Name": name, "Date": now.strftime("%Y-%m-%d"),
                               "Time": now.strftime("%H:%M:%S"), "Status": "Present"}
                    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                    df.to_csv(FILE, index=False)
                    marked.append(name)
            messagebox.showinfo("Success", f"Attendance marked for {len(marked)} students!")
            load_table()
        elif key == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

def load_table():
    for row in tree.get_children():
        tree.delete(row)
    if os.path.exists(FILE):
        df = pd.read_csv(FILE)
        for _, row in df.iterrows():
            tree.insert("", "end", values=list(row))

def load_faces():
    if os.path.exists("faces"):
        for file in os.listdir("faces"):
            if file.endswith(".jpg"):
                name = file.replace(".jpg", "")
                img = cv2.imread(f"faces/{file}", 0)
                students[name] = img

# GUI
root = tk.Tk()
root.title("Face Attendance System")
root.geometry("800x600")
root.configure(bg="#1a1a2e")

tk.Label(root, text="📷 Face Recognition Attendance System",
         font=("Arial", 16, "bold"), bg="#1a1a2e", fg="white").pack(pady=10)

frame_input = tk.Frame(root, bg="#1a1a2e")
frame_input.pack(pady=5)
tk.Label(frame_input, text="Student Name:", bg="#1a1a2e", fg="white", font=("Arial", 11)).pack(side=tk.LEFT)
entry_name = tk.Entry(frame_input, font=("Arial", 11), width=25)
entry_name.pack(side=tk.LEFT, padx=10)

frame_btn = tk.Frame(root, bg="#1a1a2e")
frame_btn.pack(pady=10)
tk.Button(frame_btn, text="📸 Register Student", command=register_student,
          bg="#e94560", fg="white", font=("Arial", 11, "bold"), padx=15).pack(side=tk.LEFT, padx=10)
tk.Button(frame_btn, text="✅ Mark Attendance", command=mark_attendance,
          bg="#0f3460", fg="white", font=("Arial", 11, "bold"), padx=15).pack(side=tk.LEFT, padx=10)
tk.Button(frame_btn, text="🔄 Refresh", command=load_table,
          bg="#16213e", fg="white", font=("Arial", 11, "bold"), padx=15).pack(side=tk.LEFT, padx=10)

cols = ["Name", "Date", "Time", "Status"]
tree = ttk.Treeview(root, columns=cols, show="headings", height=15)
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=180, anchor="center")
tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

load_faces()
load_table()
root.mainloop()