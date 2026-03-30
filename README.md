# 💬 Flask Chat App

A real-time chat application built with Flask, MySQL, and WebSockets.

---

## ✨ Features

- User registration and login
- Create and manage chat rooms
- Real-time messaging with WebSockets
- Add / remove members from rooms

---

## 🛠️ Tech Stack

| Part | Technology |
|---|---|
| Backend | Python / Flask |
| Database | MySQL |
| Real-time | Flask-SocketIO |
| Auth | Flask-Login |

---

## ⚙️ Setup & Run

### 1. Clone the project
```bash
git clone <your-repo-url>
cd flask-chat-app
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set your MySQL credentials
Open `db.py` and update:
```python
DB_CONFIG = dict(
    host='localhost',
    user='root',
    password='your_password',   # ← change this
    database='chatapp',
)
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

> The database and tables are created **automatically** on first run.

---

## 📁 Project Structure

```
flask-chat-app/
│
├── app.py              # Routes and SocketIO events
├── db.py               # All database operations
├── user.py             # User model
├── requirements.txt    # Python dependencies
│
└── templates/
    ├── base.html       # Shared layout & CSS
    ├── index.html      # Home / room list
    ├── login.html      # Login page
    ├── signup.html     # Sign up page
    ├── create_room.html
    ├── edit_room.html
    └── view_room.html  # Chat room
```

---

## 🚀 How to Use

1. **Sign up** at `/signup`
2. **Login** at `/login`
3. **Create a room** — click `+ New Room`, enter a name and invite usernames
4. **Chat** — open the room and send messages in real-time
5. **Edit room** — room admin can add/remove members

---

## 📦 Requirements

- Python 3.8+
- MySQL Server running locally
- Internet connection (for Google Fonts & Socket.IO CDN)
