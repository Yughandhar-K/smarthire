from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# =========================
# SECRET KEY
# =========================
app.secret_key = os.environ.get("SECRET_KEY", "champ_secret_key_change_in_prod")

# =========================
# DATABASE CONFIG
# =========================
database_url = os.environ.get("DATABASE_URL")

if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///job_portal.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# =========================
# MODELS
# =========================

class Users(db.Model):
    user_id   = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email     = db.Column(db.String(100), unique=True, nullable=False)
    password  = db.Column(db.String(255), nullable=False)
    role      = db.Column(db.String(20),  default='applicant')


class Applications(db.Model):
    application_id = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    job_title      = db.Column(db.String(100), nullable=False)
    company        = db.Column(db.String(100), nullable=False)
    location       = db.Column(db.String(100), nullable=False)
    industry       = db.Column(db.String(50),  nullable=False)
    status         = db.Column(db.String(30),  default="Applied")
    applied_on     = db.Column(db.DateTime,    default=datetime.utcnow)


# =========================
# HOME
# =========================

@app.route("/")
def index():
    return render_template("index.html")


# =========================
# REGISTER
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name        = request.form["full_name"]
        email            = request.form["email"]
        password         = request.form["password"]
        confirm_password = request.form["confirm_password"]
        role             = request.form["role"]

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))

        if Users.query.filter_by(email=email).first():
            flash("Email already registered. Please login.", "error")
            return redirect(url_for("register"))

        new_user = Users(
            full_name=full_name,
            email=email,
            password=generate_password_hash(password),
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        flash("Account created successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form["email"]
        password = request.form["password"]
        user     = Users.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"]   = user.user_id
            session["full_name"] = user.full_name
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid email or password. Please try again.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


# =========================
# DASHBOARD
# =========================

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = db.session.get(Users, session["user_id"])

    if user.role == "recruiter":
        results = db.session.query(Applications, Users).join(
            Users, Applications.user_id == Users.user_id
        ).all()

        apps = [{
            "app_id":     a.application_id,
            "full_name":  u.full_name,
            "email":      u.email,
            "job_title":  a.job_title,
            "company":    a.company,
            "location":   a.location,
            "industry":   a.industry,
            "status":     a.status,
            "applied_on": a.applied_on.strftime("%Y-%m-%d")
        } for a, u in results]

        return render_template(
            "recruiter_dashboard.html",
            username=user.full_name,
            apps=apps,
            total_applications=len(apps),
            industries=len(set(a["industry"] for a in apps)),
            locations=len(set(a["location"]  for a in apps)),
            companies=len(set(a["company"]   for a in apps))
        )

    raw_apps = Applications.query.filter_by(user_id=session["user_id"]).all()

    apps = [{
        "app_id":     a.application_id,
        "job_title":  a.job_title,
        "company":    a.company,
        "location":   a.location,
        "industry":   a.industry,
        "status":     a.status,
        "applied_on": a.applied_on.strftime("%Y-%m-%d")
    } for a in raw_apps]

    return render_template(
        "dashboard.html",
        username=user.full_name,
        apps=apps,
        total_applications=len(apps),
        industries=len(set(a["industry"] for a in apps)),
        locations=len(set(a["location"]  for a in apps)),
        companies=len(set(a["company"]   for a in apps))
    )


# =========================
# APPLY
# =========================

@app.route("/apply", methods=["GET", "POST"])
def apply():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        new_app = Applications(
            user_id   =session["user_id"],
            job_title =request.form["job_title"],
            company   =request.form["company"],
            location  =request.form["location"],
            industry  =request.form["industry"],
            status    ="Applied",
            applied_on=datetime.utcnow()
        )
        db.session.add(new_app)
        db.session.commit()
        flash("Application added successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("apply.html")


# =========================
# MY APPLICATIONS
# =========================

@app.route("/my_applications")
def my_applications():
    if "user_id" not in session:
        return redirect(url_for("login"))

    applications = Applications.query.filter_by(
        user_id=session["user_id"]
    ).order_by(Applications.applied_on.desc()).all()

    return render_template("my_applications.html", applications=applications)


# =========================
# APPLICANT ANALYTICS
# =========================

@app.route("/analytics")
def analytics():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = db.session.get(Users, session["user_id"])

    if user.role == "recruiter":
        return redirect(url_for("recruiter_analytics"))

    applications  = Applications.query.filter_by(user_id=session["user_id"]).all()
    status_data   = {}
    industry_data = {}
    company_data  = {}
    timeline_data = {}

    for a in applications:
        status_data[a.status]     = status_data.get(a.status, 0) + 1
        industry_data[a.industry] = industry_data.get(a.industry, 0) + 1
        company_data[a.company]   = company_data.get(a.company, 0) + 1
        date = a.applied_on.strftime("%Y-%m")
        timeline_data[date]       = timeline_data.get(date, 0) + 1

    return render_template(
        "analytics.html",
        username=user.full_name,
        total_applications=len(applications),
        status_labels=list(status_data.keys()),
        status_values=list(status_data.values()),
        industry_labels=list(industry_data.keys()),
        industry_values=list(industry_data.values()),
        company_labels=list(company_data.keys()),
        company_values=list(company_data.values()),
        timeline_labels=sorted(timeline_data.keys()),
        timeline_values=[timeline_data[k] for k in sorted(timeline_data.keys())]
    )


# =========================
# RECRUITER ANALYTICS
# =========================

@app.route("/recruiter_analytics")
def recruiter_analytics():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = db.session.get(Users, session["user_id"])
    if user.role != "recruiter":
        return redirect(url_for("dashboard"))

    applications  = Applications.query.all()
    status_data   = {}
    industry_data = {}
    location_data = {}
    timeline_data = {}

    for a in applications:
        status_data[a.status]     = status_data.get(a.status, 0) + 1
        industry_data[a.industry] = industry_data.get(a.industry, 0) + 1
        location_data[a.location] = location_data.get(a.location, 0) + 1
        date = a.applied_on.strftime("%Y-%m")
        timeline_data[date]       = timeline_data.get(date, 0) + 1

    total             = len(applications)
    unique_applicants = len(set(a.user_id for a in applications))
    accepted_count    = status_data.get("Accepted", 0)
    acceptance_rate   = round((accepted_count / total * 100), 1) if total > 0 else 0

    return render_template(
        "recruiter_analytics.html",
        username=user.full_name,
        total_applications=total,
        unique_applicants=unique_applicants,
        acceptance_rate=acceptance_rate,
        status_labels=list(status_data.keys()),
        status_values=list(status_data.values()),
        industry_labels=list(industry_data.keys()),
        industry_values=list(industry_data.values()),
        location_labels=list(location_data.keys()),
        location_values=list(location_data.values()),
        timeline_labels=sorted(timeline_data.keys()),
        timeline_values=[timeline_data[k] for k in sorted(timeline_data.keys())]
    )


# =========================
# UPDATE STATUS
# =========================

@app.route("/update_status/<int:app_id>", methods=["POST"])
def update_status(app_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = db.session.get(Users, session["user_id"])
    if user.role != "recruiter":
        return redirect(url_for("dashboard"))

    application = db.session.get(Applications, app_id)
    if application:
        application.status = request.form["status"]
        db.session.commit()
        flash("Status updated successfully!", "success")

    return redirect(url_for("dashboard"))


# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# =========================
# CREATE TABLES
# =========================

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
