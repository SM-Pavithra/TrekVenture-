from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__, url_prefix="")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard_redirect"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        role = request.form.get("role", "user")

        if role not in ("user", "staff"):
            role = "user"

        if not name or not email or not password:
            flash("Please fill in all required fields.", "danger")
            return render_template("auth/register.html")

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template("auth/register.html")

        if User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "danger")
            return render_template("auth/register.html")

        user = User(
            name=name,
            email=email,
            phone=phone,
            role=role,
            status="pending" if role == "staff" else "active",
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        if role == "staff":
            flash("Registration submitted! An admin must approve your account before you can log in.", "info")
        else:
            flash("Account created successfully. You can now log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard_redirect"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html")

        if user.status == "blacklisted":
            flash("Your account has been blacklisted. Contact the admin for assistance.", "danger")
            return render_template("auth/login.html")

        if user.role == "staff" and user.status == "pending":
            flash("Your staff account is still pending admin approval.", "warning")
            return render_template("auth/login.html")

        login_user(user)
        flash(f"Welcome back, {user.name}!", "success")
        return redirect(url_for("auth.dashboard_redirect"))

    return render_template("auth/login.html")


@auth_bp.route("/dashboard")
@login_required
def dashboard_redirect():
    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    elif current_user.role == "staff":
        return redirect(url_for("staff.dashboard"))
    else:
        return redirect(url_for("user.dashboard"))


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))
