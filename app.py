from flask import Flask, render_template
from flask_login import login_required, current_user

from config import Config
from extensions import db, login_manager
from models import User, Trek


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from auth import auth_bp
    from admin import admin_bp
    from staff import staff_bp
    from user import user_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(user_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/")
    def index():
        featured_treks = Trek.query.filter_by(status="Open").limit(3).all()
        return render_template("index.html", featured_treks=featured_treks)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    with app.app_context():
        db.create_all()
        seed_admin()

    return app


def seed_admin():
    """Admin must pre-exist; create a default one on first run if none exists."""
    if not User.query.filter_by(role="admin").first():
        admin = User(
            name="System Admin",
            email="admin@trekventure.com",
            phone="9999999999",
            role="admin",
            status="active",
        )
        admin.set_password("Admin@123")
        db.session.add(admin)
        db.session.commit()
        print(">>> Default admin created: admin@trekventure.com / Admin@123")


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
