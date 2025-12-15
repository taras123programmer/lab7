from flask_login import UserMixin
from app import db

class User(db.Model, UserMixin):
    __tablename__ = "User"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    password = db.Column(db.String(255), nullable=True)
    is_confirmed = db.Column(db.Boolean, default=False)
    google_id = db.Column(db.String(150), nullable=True)
    oauth = db.Column(db.Boolean, default=False)


class AuthToken(db.Model):
    __tablename__ = "AuthToken"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)
    token = db.Column(db.String(255), nullable=False, unique=True)
    type = db.Column(db.Integer, nullable=True)  # e.g., 'email_confirmation', 'password_reset'
    expire = db.Column(db.DateTime, nullable=True)

class FailLogin(db.Model):
    __tablename__ = "FailLogin"

    user_id = db.Column(db.Integer, db.ForeignKey('User.id'), primary_key=True, nullable=False) 
    last_time = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, nullable=False)

class LoginHistory(db.Model):
    __tablename__ = "LoginHistory"

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)
    login_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Boolean, nullable=False)  # True for success, False for failure
    ip_adress = db.Column(db.String(45), nullable=True)
