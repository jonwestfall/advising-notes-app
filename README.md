# Advising Log Tool 🗂️✍️
<img src="redact.png" width="500" height="600">

A lightweight web app for maintaining **student advising notes**.  
It has two main components:

- **Frontend** (`index.html`): A simple browser-based interface for searching students, viewing advising logs, and adding notes.  
- **Backend** (`main.py`): A Python API server that stores and retrieves student advising logs.

---

## ✨ Features

### Frontend (`index.html`)
- Clean, single-page interface (no frameworks).
- Stores **server URL** and **Bearer token** locally for quick reconnects.
- **Search students** by name, ID, or keyword.
- Displays a **list of students** with status (log exists / not yet).
- **View advising logs** with an adjustable “tail” (e.g., last 50 / 100 / full log).
- **Add notes** via textarea (Ctrl/Cmd+Enter shortcut supported).
- **Download log** as a text file for offline archiving.
- Status messages for feedback (loading, error, saved, etc.).

### Backend (`main.py`)
- Implements a **REST API** with endpoints like:
  - `GET /api/students?q=<query>` → search students
  - `GET /api/students/<student>/log?tail=N` → fetch advising log
  - `POST /api/students/<student>/log` → add new note
  - `GET /api/students/<student>/log/download` → download full log
- Handles **JSON requests** and plain-text log outputs.
- Enforces **Bearer token authentication** (configured by the user).
- Stores advising notes in a simple file-based or SQLite-backed log (depending on your version of `main.py`).
- Lightweight, dependency-minimal design for easy deployment.

---

## 🧩 Requirements

- **Python 3.8+** (for the backend)
- **Browser** (for the frontend)
- Recommended packages (for backend):
  ```bash
  pip install fastapi uvicorn
  ```
  *(Exact deps depend on your `main.py` version; some versions also use SQLite or JSON file storage.)*

---

## ⚙️ Setup

1. **Start the backend API server**:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8765
   ```
   - Replace `main:app` if your FastAPI/Flask entrypoint differs.
   - Adjust port as needed (default in frontend placeholder is `8765`).

2. **Open the frontend**:
   - Double-click `index.html` or serve it via any web server.
   - Enter your backend **Server URL** (e.g., `http://localhost:8765`) and **Bearer token**.
   - Click **Save**.

3. **Search students & log notes**:
   - Use the search bar to find a student.
   - Select them → view advising log.
   - Add notes and save; they appear instantly.

---

## 📄 Example Workflow

1. Launch backend: `uvicorn main:app --reload`  
2. Open `index.html` in Chrome/Firefox  
3. Configure:  
   - **Server URL** → `http://127.0.0.1:8765`  
   - **Token** → `supersecrettoken`  
4. Search `"Smith 2025"` → select → view existing notes  
5. Type `"Met with student about graduation plan"` → Save  
6. Notes now visible and downloadable.

---

## 🛡️ Authentication

- Backend requires a **Bearer token** for all requests.  
- Stored in `localStorage` in the browser (not re-asked each time).  
- Configure in `index.html` once → saved locally.

---

## 🚀 Deployment

- Run backend on a server (e.g., behind nginx or in Docker).  
- Serve `index.html` statically or integrate into your institution’s intranet.  
- Access via browser on campus network or VPN.

---

## 🔧 Future Enhancements

- Role-based access control (e.g., advisors vs admins).
- Richer student info (course enrollments, GPA trends).
- Export logs in CSV/JSON for batch reporting.
- Mobile-friendly tweaks (current UI works but can be refined).
