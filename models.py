from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(db.Model, UserMixin):
    """Single table for Admin, Trek Staff, and Trekkers, distinguished by `role`."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)

    # 'admin' | 'staff' | 'user'
    role = db.Column(db.String(20), nullable=False, default="user")

    # For staff: pending -> approved / blacklisted. For users: active / blacklisted.
    status = db.Column(db.String(20), nullable=False, default="active")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Treks this staff member has been assigned (only meaningful for role == 'staff')
    assigned_treks = db.relationship(
        "Trek", backref="assigned_staff", lazy=True, foreign_keys="Trek.assigned_staff_id"
    )
    bookings = db.relationship("Booking", backref="trekker", lazy=True, cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_pending_staff(self):
        return self.role == "staff" and self.status == "pending"

    @property
    def is_blacklisted(self):
        return self.status == "blacklisted"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False, default="Moderate")  # Easy/Moderate/Hard
    duration = db.Column(db.Integer, nullable=False, default=1)  # in days
    description = db.Column(db.Text, default="")
    image_url = db.Column(db.String(500), default="")

    total_slots = db.Column(db.Integer, nullable=False, default=10)
    available_slots = db.Column(db.Integer, nullable=False, default=10)

    assigned_staff_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    # Pending -> Approved -> Open -> Closed -> Completed
    status = db.Column(db.String(20), nullable=False, default="Pending")

    start_date = db.Column(db.Date, nullable=False, default=date.today)
    end_date = db.Column(db.Date, nullable=False, default=date.today)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship("Booking", backref="trek", lazy=True, cascade="all, delete-orphan")

    @property
    def booked_count(self):
        return self.total_slots - self.available_slots

    def __repr__(self):
        return f"<Trek {self.name}>"


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Booked / Cancelled / Completed
    status = db.Column(db.String(20), nullable=False, default="Booked")

    def __repr__(self):
        return f"<Booking user={self.user_id} trek={self.trek_id}>"
