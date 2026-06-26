import os
import string
import random
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'supersecretkey'

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

users = {
    "admin": "admin123",
    "user": "password"
}

mahasiswa_list = [
    "Dimas", "Shabrina", "Popoy", "Bagus", "Aulia",
    "Dani", "Ari", "Andhika", "Vera", "Evandri",
    "Gading", "Gilang", "Ismi", "Mauren", "Jonathan"
]
chat_history = []
url_mapping = {}
http_logs = []  

web_data = [
    {"title": "Google", "url": "https://www.google.com", "desc": "Search Engine."},
    {"title": "Flask", "url": "https://flask.palletsprojects.com", "desc": "Web Framework."},
    {"title": "Python", "url": "https://www.python.org", "desc": "Programming Language."},
    {"title": "GitHub", "url": "https://github.com", "desc": "Code Hosting."},
    {"title": "Wikipedia", "url": "https://www.wikipedia.org", "desc": "Free Encyclopedia."}
]

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.before_request
def log_request_info():
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "method": request.method,
        "path": request.path,
        "remote_addr": request.remote_addr,
        "headers": dict(request.headers),
        "data": request.get_data(as_text=True)
    }
    http_logs.insert(0, log_entry)
    if len(http_logs) > 50:
        http_logs.pop()

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username in users and users[username] == password:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            error = "Username atau password salah!"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route("/", methods=["GET", "POST"])
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    name = None
    if request.method == "POST":
        name = request.form.get("name")
    elif request.method == "GET":
        name = request.args.get("name")
    return render_template("index.html", name=name)

@app.route("/mahasiswa", methods=["GET", "POST"])
def mahasiswa():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        nama = request.form.get("nama")
        if nama:
            mahasiswa_list.append(nama)
        return redirect(url_for('mahasiswa'))
    return render_template("mahasiswa.html", mahasiswa=mahasiswa_list)

@app.route("/mahasiswa/delete/<int:index>")
def delete_mahasiswa(index):
    if 'username' not in session:
        return redirect(url_for('login'))
    if 0 <= index < len(mahasiswa_list):
        mahasiswa_list.pop(index)
    return redirect(url_for('mahasiswa'))

@app.route("/logger", methods=["GET", "POST"])
def http_logger():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    # POST di sini hanya untuk mentrigger logger agar mencatat data
    if request.method == "POST":
        return redirect(url_for('http_logger'))
        
    return render_template("logger.html", logs=http_logs)

@app.route("/about")
def about():
    if 'username' not in session:
        return redirect(url_for('login'))
    return "Hello World"

@app.route("/chat", methods=["GET", "POST"])
def chat():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        nama = request.form.get("nama")
        pesan = request.form.get("pesan")
        if nama and pesan:
            chat_history.append({"nama": nama, "pesan": pesan})
        return redirect(url_for('chat'))
    return render_template("chat.html", history=chat_history)

@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            return redirect(url_for('upload_file'))
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template("upload.html", files=files)

@app.route("/search")
def search():
    if 'username' not in session:
        return redirect(url_for('login'))
    query = request.args.get('q', '').lower()
    results = []
    if query:
        for data in web_data:
            if query in data['title'].lower() or query in data['desc'].lower() or query in data['url'].lower():
                results.append(data)
    return render_template("search.html", query=query, results=results)

@app.route("/shorten", methods=["GET", "POST"])
def url_shortener():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        original_url = request.form.get("url")
        if original_url:
            if not original_url.startswith(("http://", "https://")):
                original_url = "http://" + original_url
            short_code = generate_short_code()
            while short_code in url_mapping:
                short_code = generate_short_code()
            url_mapping[short_code] = original_url
        return redirect(url_for('url_shortener'))
    return render_template("shortener.html", urls=url_mapping)

@app.route("/s/<short_code>")
def redirect_to_url(short_code):
    original_url = url_mapping.get(short_code)
    if original_url:
        return redirect(original_url)
    return "URL tidak ditemukan", 404

@app.route("/uploads/<filename>")
def download_file(filename):
    if 'username' not in session:
        return redirect(url_for('login'))
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == "__main__":
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(host='0.0.0.0', port=5000, debug=True)
