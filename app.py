from flask import Flask, request, redirect, session
import os, json, random, requests
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

USER_FILE = "users.json"
users = json.load(open(USER_FILE)) if os.path.exists(USER_FILE) else {}

def save_users():
    json.dump(users, open(USER_FILE, "w"))

chat_history = []


# ---------------- SIMPLE AI ----------------
import requests

def ai_reply(msg):

    try:
        url = "https://api.mistral.ai/v1/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer ZWFBXsjmFhsJVgi2puxP8T5lN1Rzwmrg"
        }

        data = {
            "model": "mistral-small-latest",
            "messages": [
                {"role": "user", "content": msg}
            ]
        }

        response = requests.post(url, headers=headers, json=data)

        result = response.json()

        return result["choices"][0]["message"]["content"]

    except:
        return "AI error or no response"

# ---------------- UI TEMPLATE ----------------
def page(content, user=None):

    return f"""
    <html>
    <head>
    <style>
    body {{
        margin:0;
        font-family:Arial;
        background:linear-gradient(135deg,#0f172a,#1e3a8a,#7c3aed);
        color:white;
    }}

    .sidebar {{
        width:200px;
        height:100vh;
        position:fixed;
        background:rgba(0,0,0,0.4);
        padding:10px;
    }}

    .sidebar a {{
        display:block;
        padding:10px;
        color:white;
        text-decoration:none;
    }}

    .main {{
        margin-left:210px;
        padding:20px;
    }}

    .btn {{
        padding:8px 12px;
        background:#2563eb;
        color:white;
        border:none;
        border-radius:5px;
        margin:5px;
        cursor:pointer;
    }}

    .card {{
        background:rgba(255,255,255,0.1);
        padding:10px;
        border-radius:10px;
        margin:10px;
    }}

    .user {{
        text-align:right;
        background:#2563eb;
        padding:10px;
        margin:10px;
        border-radius:10px;
    }}

    .ai {{
        text-align:left;
        background:#1e293b;
        padding:10px;
        margin:10px;
        border-radius:10px;
    }}

    input {{
        padding:10px;
        width:70%;
    }}

    </style>
    </head>

    <body>

    <div class="sidebar">
        <h3>AI System</h3>
        <a href="/">Home</a>
        <a href="/chat">Chat</a>
        <a href="/upload">Upload</a>
        <a href="/logout">Logout</a>
    </div>

    <div class="main">

    <button class="btn" onclick="history.back()">⬅ Back</button>
    <button class="btn" onclick="location.href='/'">🏠 Home</button>

    {content}

    </div>

    </body>
    </html>
    """


# ---------------- HOME ----------------
@app.route("/")
def home():

    if "user" not in session:
        return page("""
        <h2>Welcome</h2>
        <a href='/login'>Login</a> | <a href='/signup'>Signup</a>
        """)

    return page(f"""
    <h2>Welcome {session['user']}</h2>

    <div class="card">
        <h3>Quick Commands</h3>
        hello | joke | time
    </div>
    """)


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":
        users[request.form["username"]] = request.form["password"]
        save_users()
        return redirect("/login")

    return page("""
    <h2>Signup</h2>
    <form method='POST'>
    <input name='username' placeholder='Username'><br><br>
    <input name='password' type='password' placeholder='Password'><br><br>
    <button class='btn'>Signup</button>
    </form>
    """)


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        if u in users and users[u] == p:
            session["user"] = u
            return redirect("/")
        return "Wrong login"

    return page("""
    <h2>Login</h2>
    <form method='POST'>
    <input name='username'><br><br>
    <input name='password' type='password'><br><br>
    <button class='btn'>Login</button>
    </form>
    """)


# ---------------- CHAT ----------------
@app.route("/chat", methods=["GET","POST"])
def chat():

    if "user" not in session:
        return redirect("/login")

    reply = ""

    if request.method == "POST":
        msg = request.form["message"]
        reply = ai_reply(msg)

        chat_history.append(("user", msg))
        chat_history.append(("ai", reply))

    html = ""

    for role, text in chat_history:
        if role == "user":
            html += f"<div style='text-align:right;background:#2563eb;padding:10px;margin:10px;border-radius:10px'>{text}</div>"
        else:
            html += f"""
            <div style='text-align:left;background:#1e293b;padding:10px;margin:10px;border-radius:10px'>
                {text}
                <button onclick="speak('{text}')">🔊</button>
            </div>
            """

    return f"""
    <html>
    <body style="font-family:Arial;background:linear-gradient(135deg,#0f172a,#1e3a8a,#7c3aed);color:white;">

    <h2>🎤 Voice AI Assistant</h2>

    <form method="POST">
        <input id="msg" name="message" style="padding:10px;width:60%">
        <button>Send</button>
        <button type="button" onclick="startVoice()">🎤 Speak</button>
    </form>

    <br>

    {html}

    <script>

    function startVoice() {{
        let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.lang = "en-US";

        recognition.onresult = function(event) {{
            document.getElementById("msg").value = event.results[0][0].transcript;
        }}

        recognition.start();
    }}

    function speak(text) {{
        let speech = new SpeechSynthesisUtterance(text);
        speech.lang = "en-US";
        speechSynthesis.speak(speech);
    }}

    </script>

    </body>
    </html>
    """


# ---------------- UPLOAD ----------------
@app.route("/upload", methods=["GET","POST"])
def upload():

    if "user" not in session:
        return redirect("/login")

    msg = ""

    if request.method == "POST":
        f = request.files["file"]
        if f.filename:
            f.save(os.path.join(UPLOAD_FOLDER, secure_filename(f.filename)))
            msg = "Uploaded"

    files = os.listdir(UPLOAD_FOLDER)

    return page(f"""
    <h2>Upload</h2>

    <form method="POST" enctype="multipart/form-data">
    <input type="file" name="file">
    <button class="btn">Upload</button>
    </form>

    <p>{msg}</p>

    <h3>Files</h3>
    {"<br>".join(files)}
    """)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
