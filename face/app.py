
from flask import Flask, render_template, redirect, url_for
from face_recognition import run_recognize_face

app = Flask(__name__)


# Main attendance page - no login required
@app.route('/')
def home():
    return render_template('attendance_home.html')


# Start Python face recognition
@app.route('/recognize', methods=['POST'])
def recognize():

    result = run_recognize_face()

    return render_template(
        'attendance_result.html',
        message=result
    )


# Keep your existing login route if needed elsewhere
@app.route('/login')
def login():
    return render_template('pro.html')


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8080,
        debug=True,
        use_reloader=False
    )
