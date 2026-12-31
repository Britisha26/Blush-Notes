from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from . import db
from .models import User

auth = Blueprint('auth', __name__)

MIN_PASSWORD = 8
# Checked when an email is unknown, so both kinds of failed login take as long.
_DUMMY_HASH = generate_password_hash('not-a-real-password')


def clean_email(value):
    return (value or '').strip().lower()


def safe_next(target):
    """Only follow redirects to a path on this site."""
    if target and target.startswith('/') and not target.startswith('//') and '\\' not in target:
        return target
    return url_for('views.home')


def password_problem(password, confirmation):
    if len(password) < MIN_PASSWORD:
        return f'Use a password of at least {MIN_PASSWORD} characters.'
    if password != confirmation:
        return "The passwords don't match."
    return None


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('views.home'))
    if request.method == 'POST':
        user = User.query.filter_by(email=clean_email(request.form.get('email'))).first()
        matches = check_password_hash(
            user.password if user else _DUMMY_HASH, request.form.get('password', '')
        )
        if user and matches:
            login_user(user, remember='remember' in request.form)
            return redirect(safe_next(request.args.get('next')))
        flash('That email and password don\'t match an account.', category='error')
    return render_template('login.html')


@auth.post('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('views.home'))


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if current_user.is_authenticated:
        return redirect(url_for('views.home'))
    if request.method == 'POST':
        email = clean_email(request.form.get('email'))
        first_name = request.form.get('first_name', '').strip()
        password = request.form.get('password', '')
        problem = password_problem(password, request.form.get('confirmation', ''))

        if '@' not in email or not 3 <= len(email) <= 150:
            flash('Enter a valid email address.', category='error')
        elif not 1 <= len(first_name) <= 60:
            flash('Enter your first name, up to 60 characters.', category='error')
        elif problem:
            flash(problem, category='error')
        else:
            user = User(email=email, first_name=first_name, password=generate_password_hash(password))
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash('That email already has an account. Log in instead.', category='error')
            else:
                login_user(user)
                flash('Your account is ready. Write your first note!', category='success')
                return redirect(url_for('views.home'))
    return render_template('sign_up.html')


@auth.get('/account')
@login_required
def account():
    return render_template('account.html')


@auth.post('/account/password')
@login_required
def change_password():
    password = request.form.get('password', '')
    problem = password_problem(password, request.form.get('confirmation', ''))
    if not check_password_hash(current_user.password, request.form.get('current', '')):
        flash('Your current password is incorrect.', category='error')
    elif problem:
        flash(problem, category='error')
    else:
        current_user.password = generate_password_hash(password)
        db.session.commit()
        flash('Password changed.', category='success')
    return redirect(url_for('auth.account'))


@auth.post('/account/delete')
@login_required
def delete_account():
    if not check_password_hash(current_user.password, request.form.get('current', '')):
        flash('Your password is incorrect, so nothing was deleted.', category='error')
        return redirect(url_for('auth.account'))
    user = db.session.get(User, current_user.id)
    logout_user()
    db.session.delete(user)
    db.session.commit()
    flash('Your account and notes were deleted.', category='success')
    return redirect(url_for('views.home'))
