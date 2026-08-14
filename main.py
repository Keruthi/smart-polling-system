import cv2
import face_recognition
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pickle
from docx import Document
import zipfile
import io
from PIL import Image, ImageTk
import datetime

print("OpenCV:", cv2.__version__)
print("NumPy:", np.__version__)
print("Face Recognition loaded")
# --------- STORAGE ---------
os.makedirs("voters", exist_ok=True)
os.makedirs("captured", exist_ok=True)

voted_file = "voted.txt"
results_file = "results.txt"

# --------- CLEAR VOTER LIST ON STARTUP ---------
# CHANGE: Every time the system starts, delete all captured face images
# and clear the voted log so the voter list always starts fresh.
for _f in os.listdir("captured"):
    if _f.endswith(".jpg"):
        os.remove(os.path.join("captured", _f))

if os.path.exists(voted_file):
    os.remove(voted_file)
# --------- END OF CHANGE ---------

# --------- COLORS (INDIAN THEME 🇮🇳) ---------
BG = "#0f172a"
SIDEBAR = "#111827"
CARD = "#1e293b"
PRIMARY = "#3b82f6"
SUCCESS = "#22c55e"
TEXT = "#f1f5f9"
HOVER = "#1f2937"

# --------- LOAD VOTERS ---------
def load_voters():
    encodings = []
    names = []

    for file in os.listdir("voters"):
        if file.endswith(".pkl"):
            with open(os.path.join("voters", file), "rb") as f:
                encodings.append(pickle.load(f))
                names.append(file.split(".")[0])

    return encodings, names

# --------- DUPLICATE CHECK ---------
def has_voted(name):
    if not os.path.exists(voted_file):
        return False
    with open(voted_file, "r") as f:
        return name in f.read()

def mark_voted(name):
    with open(voted_file, "a") as f:
        f.write(name + "\n")

# --------- ADMIN UPLOAD ---------
def upload_voters():
    file_path = filedialog.askopenfilename(
        title="Select Voter File",
        filetypes=[("Word File", "*.docx")]
    )

    if not file_path:
        return

    document = Document(file_path)
    names = [p.text.strip() for p in document.paragraphs if p.text.strip()]

    images = []
    with zipfile.ZipFile(file_path) as docx:
        for file in docx.namelist():
            if file.startswith("word/media/"):
                try:
                    image_data = docx.read(file)
                    img = Image.open(io.BytesIO(image_data)).convert("RGB")
                    images.append(np.array(img))
                except:
                    pass

    success = 0

    for i in range(min(len(names), len(images))):
        try:
            img = cv2.cvtColor(images[i], cv2.COLOR_RGB2BGR)
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            enc = face_recognition.face_encodings(rgb)
            if enc:
                with open(f"voters/{names[i]}.pkl", "wb") as f:
                    pickle.dump(enc[0], f)
                success += 1
        except:
            pass

    messagebox.showinfo("Upload", f"{success} voters uploaded successfully!")

# --------- MANAGE VOTERS (TABLE + DELETE) ---------
def manage_voters():
    win = tk.Toplevel(root)
    win.title("Manage Voters")
    win.geometry("650x450")
    win.configure(bg=BG)

    tk.Label(win,
             text="📋 Voter Management",
             font=("Segoe UI", 18, "bold"),
             bg=BG,
             fg=TEXT).pack(pady=15)

    frame = tk.Frame(win, bg=CARD)
    frame.pack(fill="both", expand=True, padx=15, pady=10)

    style = ttk.Style()
    style.theme_use("default")

    style.configure("Treeview",
                    background=CARD,
                    foreground=TEXT,
                    rowheight=30,
                    fieldbackground=CARD,
                    bordercolor=CARD,
                    font=("Segoe UI", 10))

    style.configure("Treeview.Heading",
                    background=PRIMARY,
                    foreground="white",
                    font=("Segoe UI", 11, "bold"))

    style.map("Treeview",
              background=[("selected", PRIMARY)])

    tree = ttk.Treeview(frame,
                        columns=("Name", "File"),
                        show="headings")

    tree.heading("Name", text="Voter Name")
    tree.heading("File", text="File")

    tree.column("Name", anchor="center")
    tree.column("File", anchor="center")

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    def load():
        for i in tree.get_children():
            tree.delete(i)

        for file in os.listdir("voters"):
            if file.endswith(".pkl"):
                name = file.split(".")[0]
                tree.insert("", "end", values=(name, file))

    def delete():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a voter!")
            return

        item = tree.item(selected[0])
        name, file = item["values"]

        os.remove(os.path.join("voters", file))
        load()

        messagebox.showinfo("Deleted", f"{name} removed successfully!")

    btn_frame = tk.Frame(win, bg=BG)
    btn_frame.pack(pady=10)

    tk.Button(btn_frame,
              text="❌ Delete Selected",
              bg="#ef4444",
              fg="white",
              font=("Segoe UI", 10, "bold"),
              bd=0,
              padx=15,
              pady=8,
              cursor="hand2",
              activebackground="#dc2626",
              command=delete).pack()

    load()

def reset_system():
    confirm = messagebox.askyesno("Confirm Reset",
                                 "⚠️ This will delete ALL voting data.\nDo you want to continue?")

    if not confirm:
        return

    if os.path.exists(results_file):
        os.remove(results_file)

    if os.path.exists(voted_file):
        os.remove(voted_file)

    if os.path.exists("captured"):
        for file in os.listdir("captured"):
            os.remove(os.path.join("captured", file))

    messagebox.showinfo("Reset", "✅ System reset successfully!")

# --------- FACE RECOGNITION ---------
def recognize_and_open_dashboard():
    known_encodings, names = load_voters()

    if not known_encodings:
        messagebox.showerror("Error", "No voters found!")
        return

    # Windows camera - DirectShow
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        messagebox.showerror(
            "Camera Error",
            "Cannot access webcam.\n\n"
            "Close other applications using the camera and try again."
        )
        return

    # Camera settings
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    recognized_name = None

    while True:

        ret, frame = cap.read()

        # ------------------------------------------------
        # CAMERA FRAME VALIDATION
        # ------------------------------------------------
        if not ret:
            print("Camera frame could not be read")
            continue

        if frame is None:
            print("Empty camera frame")
            continue

        if frame.size == 0:
            print("Empty image")
            continue

        # Make sure image is uint8
        if frame.dtype != np.uint8:
            frame = frame.astype(np.uint8)

        # Make sure image has 3 channels
        if len(frame.shape) != 3 or frame.shape[2] != 3:
            print("Invalid camera frame shape:", frame.shape)
            continue

        # Force continuous memory
        frame = np.ascontiguousarray(frame, dtype=np.uint8)

        # ------------------------------------------------
        # CONVERT BGR -> RGB
        # ------------------------------------------------
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Force RGB array to correct format
        rgb = np.asarray(rgb, dtype=np.uint8)
        rgb = np.ascontiguousarray(rgb)

        # ------------------------------------------------
        # FACE RECOGNITION
        # ------------------------------------------------
        try:

            face_locations = face_recognition.face_locations(
                rgb,
                number_of_times_to_upsample=0,
                model="hog"
            )

            face_encodings = face_recognition.face_encodings(
                rgb,
                face_locations
            )

        except Exception as e:

            print("Face recognition error:", e)

            # Show camera even when recognition fails
            cv2.putText(
                frame,
                "CAMERA / FACE ERROR",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

            cv2.imshow("Face Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            continue

        # ------------------------------------------------
        # NO FACE
        # ------------------------------------------------
        if len(face_locations) == 0:

            cv2.putText(
                frame,
                "SCANNING...",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 255),
                2
            )

            cv2.imshow("Face Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            continue

        # ------------------------------------------------
        # PROCESS DETECTED FACES
        # ------------------------------------------------
        match_found = False

        for (top, right, bottom, left), face_encoding in zip(
            face_locations,
            face_encodings
        ):

            # Calculate distance from stored voter faces
            distances = face_recognition.face_distance(
                known_encodings,
                face_encoding
            )

            if len(distances) == 0:
                continue

            min_distance = np.min(distances)
            index = np.argmin(distances)

            # ------------------------------------------------
            # VALID VOTER
            # ------------------------------------------------
            if min_distance < 0.5:

                name = names[index]
                match_found = True

                # Green rectangle
                cv2.rectangle(
                    frame,
                    (left, top),
                    (right, bottom),
                    (0, 255, 0),
                    2
                )

                # Name
                cv2.putText(
                    frame,
                    name.upper(),
                    (left, max(top - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    2
                )

                # Access granted
                cv2.putText(
                    frame,
                    "ACCESS GRANTED",
                    (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                # ------------------------------------------------
                # ALREADY VOTED
                # ------------------------------------------------
                if has_voted(name):

                    cv2.putText(
                        frame,
                        "ALREADY VOTED",
                        (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        2
                    )

                    cv2.imshow("Face Recognition", frame)
                    cv2.waitKey(2000)

                    cap.release()
                    cv2.destroyAllWindows()

                    messagebox.showwarning(
                        "Already Voted",
                        f"{name} has already voted!"
                    )

                    return

                # ------------------------------------------------
                # VALID NEW VOTER
                # ------------------------------------------------
                cv2.imshow("Face Recognition", frame)
                cv2.waitKey(1000)

                # Save captured image
                cv2.imwrite(
                    f"captured/{name}.jpg",
                    frame
                )

                # Stop camera
                cap.release()
                cv2.destroyAllWindows()

                # Mark voter
                mark_voted(name)

                # Open dashboard
                open_dashboard(name)

                return

            # ------------------------------------------------
            # INVALID FACE
            # ------------------------------------------------
            else:

                cv2.rectangle(
                    frame,
                    (left, top),
                    (right, bottom),
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    frame,
                    "VOTER INVALID",
                    (left, max(top - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2
                )

        # ------------------------------------------------
        # INVALID VOTER MESSAGE
        # ------------------------------------------------
        if not match_found:

            cv2.putText(
                frame,
                "VOTER INVALID",
                (20, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

        # ------------------------------------------------
        # SHOW CAMERA
        # ------------------------------------------------
        cv2.imshow("Face Recognition", frame)

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # ------------------------------------------------
    # CLEANUP
    # ------------------------------------------------
    cap.release()
    cv2.destroyAllWindows()
# --------- DASHBOARD ---------
def open_dashboard(voter_name):
    win = tk.Toplevel(root)
    win.title("Voter Verified")
    win.geometry("420x480")
    win.configure(bg=BG)

    tk.Label(win,
             text="✅ Face Verified",
             font=("Segoe UI", 18, "bold"),
             bg=BG,
             fg=SUCCESS).pack(pady=15)

    tk.Label(win,
             text=f"👤 {voter_name}",
             font=("Segoe UI", 12, "bold"),
             bg=BG,
             fg=PRIMARY).pack(pady=5)

    img_path = f"captured/{voter_name}.jpg"
    if os.path.exists(img_path):
        img = Image.open(img_path).resize((200, 200))
        photo = ImageTk.PhotoImage(img)
        img_label = tk.Label(win, image=photo, bg=BG)
        img_label.image = photo
        img_label.pack(pady=15)

    tk.Label(win,
             text="Face verified successfully.\nVoter is allowed to vote.",
             font=("Segoe UI", 13),
             bg=BG,
             fg=TEXT,
             justify="center").pack(pady=15)

# --------- SHOW VOTED LIST ---------
def show_voted_list():
    win = tk.Toplevel(root)
    win.title("Verified Voters")
    win.geometry("600x500")
    win.configure(bg=BG)

    tk.Label(win,
             text="✅ Verified Voters",
             font=("Segoe UI", 16, "bold"),
             bg=BG,
             fg=TEXT).pack(pady=10)

    outer_frame = tk.Frame(win, bg=BG)
    outer_frame.pack(fill="both", expand=True, padx=10, pady=5)

    canvas = tk.Canvas(outer_frame, bg=BG, highlightthickness=0)
    scrollbar = ttk.Scrollbar(outer_frame, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg=BG)

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    verified_voters = [
        f.replace(".jpg", "")
        for f in os.listdir("captured")
        if f.endswith(".jpg")
    ]

    if not verified_voters:
        tk.Label(scroll_frame,
                 text="No verified voters yet.",
                 font=("Segoe UI", 12),
                 bg=BG,
                 fg=TEXT).pack(pady=20)
        return

    image_refs = []

    for voter_name in verified_voters:
        card = tk.Frame(scroll_frame, bg=CARD, pady=10, padx=15)
        card.pack(fill="x", padx=10, pady=6)

        img_path = f"captured/{voter_name}.jpg"
        try:
            img = Image.open(img_path).resize((80, 80))
            photo = ImageTk.PhotoImage(img)
            image_refs.append(photo)
            tk.Label(card, image=photo, bg=CARD).pack(side="left", padx=10)
        except Exception:
            tk.Label(card,
                     text="[No Image]",
                     font=("Segoe UI", 9),
                     bg=CARD,
                     fg=TEXT,
                     width=10).pack(side="left", padx=10)

        tk.Label(card,
                 text=f"👤  {voter_name}",
                 font=("Segoe UI", 12, "bold"),
                 bg=CARD,
                 fg=TEXT,
                 anchor="w").pack(side="left", padx=10)

    win.image_refs = image_refs

# --------- RESET ---------
def reset_system():
    for f in [results_file, voted_file]:
        if os.path.exists(f):
            os.remove(f)

    messagebox.showinfo("Reset", "System reset!")

# --------- MAIN UI (FINAL GRID DESIGN 🇮🇳) ---------
root = tk.Tk()
root.title("Smart Voting System")
root.geometry("900x600")
root.configure(bg=BG)

# -------- SIDEBAR --------
sidebar = tk.Frame(root, bg=SIDEBAR, width=220)
sidebar.pack(side="left", fill="y")

tk.Label(sidebar,
         text="Menu",
         bg=SIDEBAR,
         fg=TEXT,
         font=("Segoe UI", 12, "bold")).pack(pady=15)

# -------- MAIN AREA --------
main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True)

title = tk.Label(main,
                 text="🗳 Smart Voting System",
                 bg=BG,
                 fg=TEXT,
                 font=("Segoe UI", 22, "bold"))
title.pack(pady=30)

content = tk.Frame(main, bg=BG)
content.pack()

# -------- BUTTON STYLE --------
def nav_button(parent, text, command):
    return tk.Button(parent,
                     text=text,
                     command=command,
                     bg=HOVER,
                     fg=TEXT,
                     activebackground=PRIMARY,
                     font=("Segoe UI", 11),
                     bd=0,
                     width=20,
                     pady=8,
                     cursor="hand2")

# -------- SWITCH CONTENT --------
def clear_content():
    for widget in content.winfo_children():
        widget.destroy()

def show_home():
    clear_content()
    tk.Label(content,
             text="Face Recognition",
             bg=BG,
             fg=TEXT,
             font=("Segoe UI", 16)).pack(pady=10)

    tk.Button(content,
              text="Start Scan",
              bg=SUCCESS,
              fg="white",
              font=("Segoe UI", 12, "bold"),
              bd=0,
              width=20,
              height=2,
              command=recognize_and_open_dashboard
              ).pack(pady=10)

def show_admin():
    clear_content()

    tk.Label(content,
             text="Admin Panel",
             bg=BG,
             fg=TEXT,
             font=("Segoe UI", 16)).pack(pady=10)

    tk.Button(content, text="Upload Voters",
              bg=PRIMARY, fg="white", width=25, height=2,
              command=upload_voters).pack(pady=5)

    tk.Button(content, text="Voter List",
              bg=PRIMARY, fg="white", width=25, height=2,
              command=show_voted_list).pack(pady=5)

    tk.Button(content, text="Manage Voters",
              bg=PRIMARY, fg="white", width=25, height=2,
              command=manage_voters).pack(pady=5)

    tk.Button(content, text="🔄 Reset System",
          bg="#ef4444",
          fg="white",
          width=25,
          height=2,
          font=("Segoe UI", 10, "bold"),
          bd=0,
          cursor="hand2",
          activebackground="#dc2626",
          command=reset_system).pack(pady=5)

# -------- SIDEBAR BUTTONS --------
nav_button(sidebar, "📷 Face Scan", show_home).pack(pady=5)
nav_button(sidebar, "🛠 Admin Panel", show_admin).pack(pady=5)

# -------- DEFAULT --------
show_home()

root.mainloop()