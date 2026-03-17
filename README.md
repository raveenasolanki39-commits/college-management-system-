## College Management System (Streamlit)

Simple Streamlit app with login, student entry, and SQLite storage.

### Features
- Login page (default: admin/admin; override via CMS_USERNAME/CMS_PASSWORD)
- Add student: Student Name, Student ID, Enrollment No, Course, Branch
- View students as a sortable table
- SQLite database `college.db`

### Prerequisites
- Python 3.9+
- Windows PowerShell or terminal

### Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Optional: set credentials
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
$Env:CMS_PASSWORD = "admin"
```

### Run locally
```powershell
streamlit run app.py
```

Open the URL shown (usually 

### Notes
- The demo uses simple in-app auth for convenience. For production, integrate a proper auth provider.

http://localhost:8501).