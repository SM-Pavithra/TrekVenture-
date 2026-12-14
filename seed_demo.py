"""
Optional: populate the database with demo data so the app looks alive
during a demo. Run with:  python seed_demo.py
"""
from datetime import date, timedelta
from app import create_app
from extensions import db
from models import User, Trek, Booking

app = create_app()

DEMO_TREKS = [
    dict(name="Everest Base Camp Trek", location="Nepal", difficulty="Hard", duration=14,
         total_slots=12,
         description="Trek through Sherpa villages to the foot of the world's tallest peak.",
         image_url="https://images.unsplash.com/photo-1516934024742-b461fba47600?auto=format&fit=crop&w=900&q=80"),
    dict(name="Valley of Flowers", location="Uttarakhand, India", difficulty="Moderate", duration=6,
         total_slots=20,
         description="A UNESCO World Heritage trail through meadows of alpine flowers.",
         image_url="https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=900&q=80"),
    dict(name="Kalsubai Sunrise Trek", location="Maharashtra, India", difficulty="Easy", duration=1,
         total_slots=30,
         description="A one-day trek to Maharashtra's highest peak, perfect for beginners.",
         image_url="https://images.unsplash.com/photo-1470770903676-69b98201ea1c?auto=format&fit=crop&w=900&q=80"),
    dict(name="Annapurna Circuit", location="Nepal", difficulty="Hard", duration=18,
         total_slots=10,
         description="One of the world's classic long-distance treks through diverse landscapes.",
         image_url="https://images.unsplash.com/photo-1500534623283-312aade485b7?auto=format&fit=crop&w=900&q=80"),
    dict(name="Coorg Forest Trail", location="Karnataka, India", difficulty="Moderate", duration=3,
         total_slots=18,
         description="Wander through coffee plantations and misty forest trails in Coorg.",
         image_url="https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=900&q=80"),
]

with app.app_context():
    db.create_all()

    if not User.query.filter_by(role="admin").first():
        admin = User(name="System Admin", email="admin@trekventure.com", role="admin", status="active")
        admin.set_password("Admin@123")
        db.session.add(admin)

    if not User.query.filter_by(email="guide.raj@trekventure.com").first():
        staff1 = User(name="Raj Malhotra", email="guide.raj@trekventure.com", phone="9812345678",
                      role="staff", status="approved")
        staff1.set_password("Staff@123")
        db.session.add(staff1)

    if not User.query.filter_by(email="guide.meera@trekventure.com").first():
        staff2 = User(name="Meera Nair", email="guide.meera@trekventure.com", phone="9823456789",
                      role="staff", status="pending")
        staff2.set_password("Staff@123")
        db.session.add(staff2)

    if not User.query.filter_by(email="trekker.arjun@example.com").first():
        user1 = User(name="Arjun Sharma", email="trekker.arjun@example.com", phone="9900112233",
                     role="user", status="active")
        user1.set_password("User@123")
        db.session.add(user1)

    db.session.commit()

    guide = User.query.filter_by(email="guide.raj@trekventure.com").first()

    for t in DEMO_TREKS:
        if not Trek.query.filter_by(name=t["name"]).first():
            trek = Trek(
                name=t["name"], location=t["location"], difficulty=t["difficulty"],
                duration=t["duration"], total_slots=t["total_slots"], available_slots=t["total_slots"],
                description=t["description"], image_url=t["image_url"],
                assigned_staff_id=guide.id if guide else None,
                status="Open",
                start_date=date.today() + timedelta(days=20),
                end_date=date.today() + timedelta(days=20 + t["duration"]),
            )
            db.session.add(trek)

    db.session.commit()
    print("Demo data seeded successfully.")
    print("Admin login:   admin@trekventure.com / Admin@123")
    print("Staff login:   guide.raj@trekventure.com / Staff@123 (approved)")
    print("Staff login:   guide.meera@trekventure.com / Staff@123 (pending approval)")
    print("Trekker login: trekker.arjun@example.com / User@123")
