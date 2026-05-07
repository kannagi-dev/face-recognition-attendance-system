from flask import Flask, render_template, request, redirect, url_for
import subprocess# your face detection code file
import threading

app = Flask(__name__)

# Route for login page
@app.route('/')
def login():
    
    return render_template('pro.html')  # your HTML file

# Route for form submission
@app.route('/login', methods=['GET','POST'])
def do_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check credentials
        if username == "kannagi" and password == "12345678":
            return redirect(url_for("result"))  # Redirect to another page after login
        else:
            return "Incorrect username or password"
    return render_template("pro.html")  # Show login page for GET request
@app.route('/result')
def result():
    return render_template("result.html")


if __name__ == "__main__":
 app.run(host="0.0.0.0", port=8080, debug=True)
