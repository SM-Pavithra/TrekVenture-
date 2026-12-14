from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from extensions import db
from models import User, Trek, Booking
from helpers import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
@login_required
@role_required("admin")
def guard():
    pass


@admin_bp.route("/dashboard")
def dashboard():
    stats = {
        "total_treks": Trek.query.count(),
        "total_users": User.query.filter_by(role="user").count(),
        "total_staff": User.query.filter_by(role="staff").count(),
        "pending_staff": User.query.filter_by(role="staff", status="pending").count(),
        "total_bookings": Booking.query.count(),
        "open_treks": Trek.query.filter_by(status="Open").count(),
    }
    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(6).all()
    return render_template("admin/dashboard.html", stats=stats, recent_bookings=recent_bookings)


# ---------- Treks ----------

@admin_bp.route("/treks")
def treks():
    all_treks = Trek.query.order_by(Trek.created_at.desc()).all()
    staff_list = User.query.filter_by(role="staff", status="approved").all()
    return render_template("admin/treks.html", treks=all_treks, staff_list=staff_list)


@admin_bp.route("/treks/add", methods=["POST"])
def add_trek():
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    difficulty = request.form.get("difficulty", "Moderate")
    duration = int(request.form.get("duration", 1) or 1)
    total_slots = int(request.form.get("total_slots", 10) or 10)
    description = request.form.get("description", "").strip()
    image_url = request.form.get("image_url", "").strip()
    start_date = request.form.get("start_date") or None
    end_date = request.form.get("end_date") or None

    if not name or not location:
        flash("Trek name and location are required.", "danger")
        return redirect(url_for("admin.treks"))

    trek = Trek(
        name=name,
        location=location,
        difficulty=difficulty,
        duration=duration,
        total_slots=total_slots,
        available_slots=total_slots,
        description=description,
        image_url=image_url or "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=900&q=80",
        status="Pending",
        start_date=datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else datetime.today().date(),
        end_date=datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else datetime.today().date(),
    )
    db.session.add(trek)
    db.session.commit()
    flash(f"Trek '{trek.name}' created.", "success")
    return redirect(url_for("admin.treks"))


@admin_bp.route("/treks/<int:trek_id>/edit", methods=["POST"])
def edit_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    trek.name = request.form.get("name", trek.name).strip()
    trek.location = request.form.get("location", trek.location).strip()
    trek.difficulty = request.form.get("difficulty", trek.difficulty)
    trek.duration = int(request.form.get("duration", trek.duration) or trek.duration)
    trek.description = request.form.get("description", trek.description).strip()
    image_url = request.form.get("image_url", "").strip()
    if image_url:
        trek.image_url = image_url

    new_total = int(request.form.get("total_slots", trek.total_slots) or trek.total_slots)
    diff = new_total - trek.total_slots
    trek.total_slots = new_total
    trek.available_slots = max(0, trek.available_slots + diff)

    db.session.commit()
    flash(f"Trek '{trek.name}' updated.", "success")
    return redirect(url_for("admin.treks"))


@admin_bp.route("/treks/<int:trek_id>/approve", methods=["POST"])
def approve_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    trek.status = "Approved"
    db.session.commit()
    flash(f"Trek '{trek.name}' approved.", "success")
    return redirect(url_for("admin.treks"))


@admin_bp.route("/treks/<int:trek_id>/delete", methods=["POST"])
def delete_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    db.session.delete(trek)
    db.session.commit()
    flash("Trek removed.", "info")
    return redirect(url_for("admin.treks"))


@admin_bp.route("/treks/<int:trek_id>/assign", methods=["POST"])
def assign_staff(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    staff_id = request.form.get("staff_id")
    trek.assigned_staff_id = int(staff_id) if staff_id else None
    if trek.status == "Pending" and trek.assigned_staff_id:
        trek.status = "Approved"
    db.session.commit()
    flash(f"Staff assignment updated for '{trek.name}'.", "success")
    return redirect(url_for("admin.treks"))


# ---------- Staff ----------

@admin_bp.route("/staff")
def staff():
    all_staff = User.query.filter_by(role="staff").order_by(User.created_at.desc()).all()
    return render_template("admin/staff.html", staff_list=all_staff)


@admin_bp.route("/staff/<int:staff_id>/approve", methods=["POST"])
def approve_staff(staff_id):
    staff_member = User.query.get_or_404(staff_id)
    staff_member.status = "approved"
    db.session.commit()
    flash(f"{staff_member.name} approved as trek staff.", "success")
    return redirect(url_for("admin.staff"))


@admin_bp.route("/staff/<int:staff_id>/blacklist", methods=["POST"])
def blacklist_staff(staff_id):
    staff_member = User.query.get_or_404(staff_id)
    staff_member.status = "blacklisted"
    db.session.commit()
    flash(f"{staff_member.name} has been blacklisted.", "warning")
    return redirect(url_for("admin.staff"))


@admin_bp.route("/staff/<int:staff_id>/reinstate", methods=["POST"])
def reinstate_staff(staff_id):
    staff_member = User.query.get_or_404(staff_id)
    staff_member.status = "approved"
    db.session.commit()
    flash(f"{staff_member.name} has been reinstated.", "success")
    return redirect(url_for("admin.staff"))


# ---------- Users ----------

@admin_bp.route("/users")
def users():
    all_users = User.query.filter_by(role="user").order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


@admin_bp.route("/users/<int:user_id>/blacklist", methods=["POST"])
def blacklist_user(user_id):
    u = User.query.get_or_404(user_id)
    u.status = "blacklisted"
    db.session.commit()
    flash(f"{u.name} has been blacklisted.", "warning")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/reinstate", methods=["POST"])
def reinstate_user(user_id):
    u = User.query.get_or_404(user_id)
    u.status = "active"
    db.session.commit()
    flash(f"{u.name} has been reinstated.", "success")
    return redirect(url_for("admin.users"))


# ---------- Bookings ----------

@admin_bp.route("/bookings")
def bookings():
    all_bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template("admin/bookings.html", bookings=all_bookings)


# ---------- Search ----------

@admin_bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    trek_results, staff_results, user_results = [], [], []
    if q:
        like = f"%{q}%"
        trek_results = Trek.query.filter(Trek.name.ilike(like) | Trek.location.ilike(like)).all()
        staff_results = User.query.filter(User.role == "staff", User.name.ilike(like)).all()
        user_results = User.query.filter(User.role == "user", User.name.ilike(like)).all()
    return render_template(
        "admin/search.html", q=q, trek_results=trek_results,
        staff_results=staff_results, user_results=user_results
    )
