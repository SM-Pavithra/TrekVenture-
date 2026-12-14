from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from extensions import db
from models import Trek, Booking
from helpers import role_required

user_bp = Blueprint("user", __name__, url_prefix="/user")


@user_bp.before_request
@login_required
@role_required("user")
def guard():
    pass


@user_bp.route("/dashboard")
def dashboard():
    open_treks = Trek.query.filter_by(status="Open").order_by(Trek.start_date).limit(4).all()
    my_bookings = (
        Booking.query.filter_by(user_id=current_user.id, status="Booked")
        .order_by(Booking.booking_date.desc()).all()
    )
    return render_template("user/dashboard.html", open_treks=open_treks, my_bookings=my_bookings)


@user_bp.route("/treks")
def browse_treks():
    query = Trek.query.filter_by(status="Open")

    location = request.args.get("location", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    keyword = request.args.get("q", "").strip()

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if keyword:
        query = query.filter(Trek.name.ilike(f"%{keyword}%"))

    treks = query.order_by(Trek.start_date).all()
    return render_template(
        "user/treks.html", treks=treks, location=location, difficulty=difficulty, keyword=keyword
    )


@user_bp.route("/treks/<int:trek_id>")
def trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    already_booked = Booking.query.filter_by(
        user_id=current_user.id, trek_id=trek.id, status="Booked"
    ).first() is not None
    return render_template("user/trek_detail.html", trek=trek, already_booked=already_booked)


@user_bp.route("/treks/<int:trek_id>/book", methods=["POST"])
def book_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)

    if trek.status != "Open":
        flash("This trek is not currently open for booking.", "danger")
        return redirect(url_for("user.trek_detail", trek_id=trek.id))

    if trek.available_slots <= 0:
        flash("Sorry, this trek is fully booked.", "danger")
        return redirect(url_for("user.trek_detail", trek_id=trek.id))

    existing = Booking.query.filter_by(user_id=current_user.id, trek_id=trek.id, status="Booked").first()
    if existing:
        flash("You've already booked this trek.", "info")
        return redirect(url_for("user.trek_detail", trek_id=trek.id))

    booking = Booking(user_id=current_user.id, trek_id=trek.id, status="Booked")
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    flash(f"Trek '{trek.name}' booked successfully!", "success")
    return redirect(url_for("user.history"))


@user_bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        flash("You cannot modify this booking.", "danger")
        return redirect(url_for("user.history"))

    if booking.status == "Booked":
        booking.status = "Cancelled"
        booking.trek.available_slots = min(booking.trek.available_slots + 1, booking.trek.total_slots)
        db.session.commit()
        flash("Booking cancelled.", "info")
    return redirect(url_for("user.history"))


@user_bp.route("/history")
def history():
    bookings = (
        Booking.query.filter_by(user_id=current_user.id)
        .order_by(Booking.booking_date.desc()).all()
    )
    return render_template("user/history.html", bookings=bookings)


@user_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", current_user.name).strip()
        current_user.phone = request.form.get("phone", current_user.phone).strip()
        new_password = request.form.get("password", "").strip()
        if new_password:
            current_user.set_password(new_password)
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("user.profile"))
    return render_template("user/profile.html")
