from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests

API_URL = "http://localhost:8000"
app = Flask(__name__)


@app.route("/")
def home():
    return redirect(url_for('index.html'))

@app.route("/adminlogin")
def adminlogin():
    return render_template("adminlogin.html")

@app.route("/adminloginAction", methods=["GET", "POST"])
def adminloginAction():
    username=request.form["username"]
    password=request.form["password"]
    res = requests.post(f"{API_URL}/admin/login", json={"username":username, "password":password})
    if res.status_code == 200:
        session["Admin_id"]=res.json()["admin_id"]
        return render_template("admin")
    return render_template("adminlogin.html")
