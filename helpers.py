from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(*roles):
    """Restrict a view to one or more roles, e.g. @role_required('admin')."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                abort(403)
            if current_user.role == "staff" and current_user.status != "approved":
                flash("Your staff account is awaiting admin approval.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.status == "blacklisted":
                flash("Your account has been blacklisted. Contact the admin.", "danger")
                return redirect(url_for("auth.login"))
            return view_func(*args, **kwargs)
        return wrapped
    return decorator
