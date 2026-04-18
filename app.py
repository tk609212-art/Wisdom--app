from flask import Flask, render_template, request, redirect, session
import json
import os

app = Flask(__name__)
app.secret_key = "secret123"

FILE = "data.json"
USERS_FILE = "users.json"

# Load tasks
if os.path.exists(FILE):
    with open(FILE, "r") as f:
        data = json.load(f)
else:
    data = {}

# Load users
if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r") as f:
        users = json.load(f)
else:
    users = {}

def save_data():
    with open(FILE, "w") as f:
        json.dump(data, f)

def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users and users[username] == password:
            session["user"] = username
            return redirect("/dashboard")
    
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        users[username] = password
        save_users()

        # Create empty task list for user
        data[username] = []
        save_data()

        return redirect("/")
    
    return render_template("register.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    user = session["user"]

    if request.method == "POST":
        task = request.form.get("task")
        if task:
            data[user].append({"text": task, "done": False})
            save_data()

    tasks = data.get(user, [])
    return render_template("dashboard.html", tasks=tasks, user=user)

@app.route("/complete/<int:index>")
def complete(index):
    user = session["user"]
    if index < len(data[user]):
        data[user][index]["done"] = True
        save_data()
    return redirect("/dashboard")

@app.route("/delete/<int:index>")
def delete(index):
    user = session["user"]
    if index < len(data[user]):
        data[user].pop(index)
        save_data()
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":

    import os

app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
