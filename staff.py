from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from extensions import db
from models import Trek, Booking
from helpers import role_required

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


@staff_bp.before_request
@login_required
@role_required("staff")
def guard():
    pass


@staff_bp.route("/dashboard")
def dashboard():
    my_treks = Trek.query.filter_by(assigned_staff_id=current_user.id).order_by(Trek.start_date).all()
    total_participants = sum(t.booked_count for t in my_treks)
    return render_template("staff/dashboard.html", treks=my_treks, total_participants=total_participants)


@staff_bp.route("/treks/<int:trek_id>")
def trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id:
        abort(403)
    participants = Booking.query.filter_by(trek_id=trek.id, status="Booked").all()
    return render_template("staff/trek_detail.html", trek=trek, participants=participants)


@staff_bp.route("/treks/<int:trek_id>/update", methods=["POST"])
def update_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id:
        abort(403)

    new_status = request.form.get("status")
    if new_status in ("Open", "Closed", "Completed"):
        trek.status = new_status

    available_slots = request.form.get("available_slots")
    if available_slots is not None and available_slots != "":
        val = max(0, min(int(available_slots), trek.total_slots))
        trek.available_slots = val

    db.session.commit()
    flash(f"'{trek.name}' updated.", "success")
    return redirect(url_for("staff.trek_detail", trek_id=trek.id))


@staff_bp.route("/treks/<int:trek_id>/mark", methods=["POST"])
def mark_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id:
        abort(403)
    new_status = request.form.get("mark_status")
    if new_status in ("Open", "Completed"):
        trek.status = new_status
        if new_status == "Completed":
            for b in Booking.query.filter_by(trek_id=trek.id, status="Booked").all():
                b.status = "Completed"
        db.session.commit()
        flash(f"'{trek.name}' marked as {new_status}.", "success")
    return redirect(url_for("staff.trek_detail", trek_id=trek.id))
