import os

from flask import Flask, flash, redirect, render_template, url_for
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect

from .config import load_secret_key

db = SQLAlchemy()
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Log in to see your notes.'
login_manager.login_message_category = 'error'


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.environ.get('DATABASE_URL', 'sqlite:///database.db'),
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.environ.get('HTTPS_ONLY') == '1',
        REMEMBER_COOKIE_SAMESITE='Lax',
        REMEMBER_COOKIE_HTTPONLY=True,
        REMEMBER_COOKIE_SECURE=os.environ.get('HTTPS_ONLY') == '1',
        MAX_CONTENT_LENGTH=256 * 1024,
    )
    app.config.update(config or {})
    if not app.config.get('SECRET_KEY'):
        app.config['SECRET_KEY'] = load_secret_key(app.instance_path)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    from .auth import auth
    from .models import User
    from .views import views

    app.register_blueprint(views)
    app.register_blueprint(auth)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template('404.html'), 404

    @app.errorhandler(CSRFError)
    def expired_form(_error):
        flash('That form expired. Please try again.', category='error')
        return redirect(url_for('views.home'))

    with app.app_context():
        db.create_all()

    return app
