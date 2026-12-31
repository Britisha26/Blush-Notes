from datetime import datetime, timezone

from flask_login import UserMixin

from . import db

COLOURS = ('blush', 'butter', 'mint', 'sky', 'lilac')
MAX_TITLE = 120
MAX_BODY = 10_000


def now():
    return datetime.now(timezone.utc)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(150), nullable=False)
    notes = db.relationship('Note', back_populates='user', cascade='all, delete-orphan')


class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(MAX_TITLE), nullable=False, default='')
    data = db.Column(db.Text, nullable=False)
    colour = db.Column(db.String(20), nullable=False, default='blush')
    pinned = db.Column(db.Boolean, nullable=False, default=False)
    archived = db.Column(db.Boolean, nullable=False, default=False)
    created = db.Column(db.DateTime, nullable=False, default=now)
    updated = db.Column(db.DateTime, nullable=False, default=now)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    user = db.relationship('User', back_populates='notes')
