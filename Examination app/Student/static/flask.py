from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests

app = Flask(__name__)
app.secret_key = "secret"
API_URL = "http://localhost:8000"  # Change to FastAPI server if hosted

@app.route("/")
def home():
    return redirect(url_for('student_login'))

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        res = requests.post(f"{API_URL}/admin/login", json={
            "username": request.form['username'],
            "password": request.form['password']
        })
        if res.status_code == 200:
            session['admin_id'] = res.json()['admin_id']
            return redirect("/admin/dashboard")
        else:
            flash("Invalid admin credentials")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    return render_template("upload_csv.html")

@app.route("/admin/upload", methods=["POST"])
def upload_csv():
    file = request.files['file']
    res = requests.post(f"{API_URL}/admin/upload-csv", files={"file": file})
    flash("Upload successful" if res.ok else "Upload failed")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/students")
def view_students():
    res = requests.get(f"{API_URL}/admin/students")
    return render_template("admin_students.html", students=res.json())

@app.route("/admin/performance")
def view_performance():
    res = requests.get(f"{API_URL}/admin/performance")
    return render_template("admin_performance.html", records=res.json())

@app.route("/admin/generate", methods=["GET", "POST"])
def llama_generate():
    if request.method == "POST":
        res = requests.post(f"{API_URL}/admin/call_llama_create_questions", data={"topic": request.form['topic']})
        flash(f"{res.json().get('inserted', 0)} questions generated" if res.ok else "Generation failed")
    return render_template("llama_generate.html")

@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        res = requests.post(f"{API_URL}/student/register", json={
            "name": request.form['name'],
            "email": request.form['email'],
            "password": request.form['password']
        })
        if res.status_code == 200:
            flash("Registration successful")
            return redirect("/student/login")
        else:
            flash("Email already registered")
    return render_template("student_register.html")

@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        res = requests.post(f"{API_URL}/student/login", json={
            "email": request.form['email'],
            "password": request.form['password']
        })
        if res.status_code == 200:
            session['student'] = res.json()
            return redirect("/quiz")
        else:
            flash("Invalid credentials")
    return render_template("student_login.html")

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if 'student' not in session:
        return redirect("/student/login")
    if request.method == "POST":
        questions = request.form.getlist("qid")
        answers = [request.form[f"answer_{qid}"] for qid in questions]
        payload = {
            "student_id": session['student']['student_id'],
            "topic": request.form['topic'],
            "questions": list(map(int, questions)),
            "answers": answers
        }
        res = requests.post(f"{API_URL}/quiz/submit", json=payload)
        return render_template("result.html", result=res.json())

    topic = request.args.get("topic", "Python")
    res = requests.get(f"{API_URL}/quiz/questions/{topic}")
    return render_template("quiz.html", questions=res.json(), topic=topic)

@app.route("/results")
def student_results():
    sid = session.get("student", {}).get("student_id")
    res = requests.get(f"{API_URL}/student/results/{sid}")
    return render_template("result.html", result={"results": res.json()})
