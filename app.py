from flask import Flask, render_template, request, redirect, url_for, session
from face_code import run_recognize_face

app = Flask(__name__)
app.secret_key = "secret123"

USERS = { "ambani":"12344566"}

@app.route("/")
def home():
    return render_template("pro.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")

    print("Submitted:", username, password)

    if username in USERS and USERS[username] == password:
        session["user"] = username
        return redirect(url_for("face"))
    else:
        return "Invalid credentials, try again!"


@app.route("/face")
def face():
    if "user" not in session:
        return redirect(url_for("home"))

    # 🔴 OPEN CAMERA HERE
    detected_name =  run_recognize_face()

    if detected_name is None:
        detected_name = "Unknown"

    return render_template("result.html", user=detected_name)


if __name__ == "__main__":
    app.run(debug=True)
