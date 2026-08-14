# 🗳️ Smart Polling System — Face Recognition
**Final Year Project | Python + Tkinter + OpenCV**

---

## 📌 Project Overview
A secure, face-recognition-based electronic voting system with 4 modules:

| Module | Function |
|--------|----------|
| Module 1 | Admin uploads voter list (PDF/DOCX with name+photo) |
| Module 2 | Face scanner — GREEN/RED/YELLOW box feedback |
| Module 3 | Voting booth — select and cast vote |
| Module 4 | Records — view voted_voters.txt, live verify |

---

## 🛠️ Installation

### Step 1: Install Python 3.9+
Download from https://python.org

### Step 2: Install CMake and Visual C++ (Windows)
Required for `dlib` (face recognition engine).
- Download CMake: https://cmake.org/download/
- Install Visual Studio Build Tools: https://visualstudio.microsoft.com/downloads/

### Step 3: Install Dependencies
```bash
cd smart_polling_system
pip install -r requirements.txt
```

### For Linux/Ubuntu:
```bash
sudo apt-get update
sudo apt-get install -y cmake libboost-all-dev
pip install -r requirements.txt
```

### For Mac:
```bash
brew install cmake
pip install -r requirements.txt
```

---

## 🚀 Running the System
```bash
python main.py
```

---

## 📂 Project Structure
```
smart_polling_system/
│
├── main.py                  # Entry point
├── requirements.txt         # Dependencies
│
├── gui/                     # GUI modules (Tkinter)
│   ├── main_window.py       # Main window + tabs
│   ├── module1_admin.py     # Admin: upload voter list
│   ├── module2_scanner.py   # Face scanner (live cam)
│   ├── module3_voting.py    # Voting booth
│   └── module4_records.py  # Records + verify
│
├── core/                    # Business logic
│   ├── voter_db.py          # Voter database (JSON + pickle)
│   ├── face_engine.py       # Face recognition engine
│   └── doc_parser.py        # PDF/DOCX parser
│
└── voter_data/              # Auto-created data folder
    ├── voters.json          # Voter registry
    ├── voted_voters.txt     # Voting log (Module 4 reads this)
    ├── photos/              # Voter photos
    └── encodings/           # Face encoding pickles
```

---

## 📋 How to Use

### Module 1 — Admin Setup
1. Go to **MODULE 1 — ADMIN** tab
2. Either:
   - **Upload a PDF/DOCX** voter list (must have name + photo per voter)
   - **Add voters manually** (enter name + select photo)
3. Click **ADD VOTER** or **PROCESS UPLOADED FILE**
4. Voters are registered with face encodings automatically

### Module 2 — Face Scanning
1. Go to **MODULE 2 — FACE SCAN** tab
2. Click **START SCANNER**
3. Voter stands in front of camera:
   - ✅ **GREEN BOX** = Face matched, name shown, scan successful
   - 🔴 **RED BOX** = Face not in database — INVALID
   - 🟡 **YELLOW BOX** = Already voted
4. Click **PROCEED TO VOTE** if matched

### Module 3 — Voting Booth
1. Auto-opens after successful scan
2. Voter selects candidate
3. Clicks **CAST VOTE**
4. Confirms choice
5. Vote is recorded in `voter_data/voted_voters.txt`

### Module 4 — Records
1. Go to **MODULE 4 — RECORDS** tab
2. View all votes from `voted_voters.txt`
3. Use **Quick Face Verify** camera to check if a person has voted
4. Export log with **Export TXT**

---

## 📊 voted_voters.txt Format
```
# Smart Polling System — Voted Voters Log
# Format: voter_id | name | vote | timestamp
#------------------------------------------------------------------------
V1001 | Ramesh Kumar | Candidate A (Progressive Party) | 2024-04-17 10:23:45
V1002 | Priya Sharma | Candidate B (National Alliance) | 2024-04-17 10:31:12
```

---

## 🔧 Voter List Document Format (for PDF/DOCX upload)
Your voter list document should have each voter's:
- **Name** (text)
- **Photo** (embedded image)

Supported layouts:
- Table: Name in one column, photo in adjacent column
- Section: Name heading followed by photo
- Simple: List of names with embedded photos

---

## 👨‍💻 Technologies Used
- **Python 3.9+** — Core language
- **Tkinter** — GUI framework
- **OpenCV** — Camera capture and image processing
- **face_recognition (dlib)** — Face detection and recognition
- **Pillow** — Image handling
- **PyMuPDF** — PDF parsing
- **python-docx** — DOCX parsing
- **pickle** — Face encoding storage
- **JSON** — Voter database

---

## 🎓 Final Year Project
**Smart Polling System using Face Recognition**
Built with Python, Tkinter, and OpenCV.
