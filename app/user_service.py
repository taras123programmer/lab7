import base64
from datetime import datetime
from flask import abort, request
from app.models import AuthToken, FailLogin, LoginHistory, User
from . import db, login_manager, bcrypt
import flask_login
from captcha.image import ImageCaptcha
import random
import logging
from app.logger import send_log

@login_manager.user_loader
def user_loader(user_id):
    return User.query.filter_by(id=user_id).first()

def register_user(email, password):
    if User.query.filter_by(email=email).first() != None:
        return False
    
    password = bcrypt.generate_password_hash(password)
    new_user = User(email=email, password=password, is_confirmed=False)
    db.session.add(new_user)
    db.session.commit()

    confirm_email(new_user)
    flask_login.login_user(new_user)

    return True

def send_email_confirmation(email, token):
    import smtplib
    from email.mime.text import MIMEText

    sender_email = "test@example.com"
    receiver_email = email

    msg = MIMEText(f"Please confirm your email")
    msg["Subject"] = f"Please confirm your email by this code: {token}"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    # #Використовуємо локальний SMTP сервер для тестування
    # with smtplib.SMTP("localhost", 1025) as server:
    #     server.sendmail(sender_email, receiver_email, msg.as_string())


def confirm_email(user):
    new_token = AuthToken(user_id=user.id, type=1, token=''.join( str(random.randrange(0, 9)) for i in range(5)))
    db.session.add(new_token)
    db.session.commit()

    send_email_confirmation(email=user.email, token=new_token.token)

    return new_token.token

def confirm_email_token(user_id, token):
    auth_token = AuthToken.query.filter_by(user_id=user_id, type=1).first()
    if not auth_token:
        return abort(400)

    if auth_token.token == token:
        user = User.query.filter_by(id=user_id).first()
        user.is_confirmed = True
        db.session.delete(auth_token)
        db.session.commit()
        return True
    else:
        return False


def login_user(email, password):
    user = User.query.filter_by(email=email).first()
    if not user:
        return 'Такого користувача не існує!', 'danger'
    
    failLogin = FailLogin.query.filter_by(user_id=user.id).first()
    if failLogin:
        if failLogin.attempts >= 3 and failLogin.last_time.timestamp() + 5*60 > datetime.now().timestamp():
            db.session.commit()
            return 'Заблоковано через надто багато невдалих спроб входу. Спробуйте пізніше.', 'danger'
        db.session.commit()
    
    ip = request.remote_addr    
    if bcrypt.check_password_hash(user.password, password):
        flask_login.login_user(user)
        db.session.add(LoginHistory(user_id=user.id, login_time=datetime.now(), status=True, ip_adress=ip))
        if failLogin:
            db.session.delete(failLogin)
        db.session.commit()
        return 'Вхід успішний!', 'success'
    
    else:
        db.session.add(LoginHistory(user_id=user.id, login_time=datetime.now(), status=False, ip_adress=ip))
        if not failLogin:
            failLogin = FailLogin(user_id=user.id, last_time=datetime.now(), attempts=1)
            db.session.add(failLogin)
        else:
            failLogin.attempts += 1
            failLogin.last_time = datetime.now()
        db.session.commit()

        return 'Неправильний логін або пароль!', 'danger'


def create_captcha():
    random_text = ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=5))
    image = ImageCaptcha(width=280, height=90)
    data = image.generate(random_text).read()
    b64 = base64.b64encode(data).decode("utf-8")

    return random_text, b64


def send_password_restoration_email(email):
    user = User.query.filter_by(email=email).first()
    if not user:
        return None

    new_token = AuthToken(user_id=user.id, type=2, token=''.join( str(random.randrange(0, 9)) for i in range(10)))
    db.session.add(new_token)
    db.session.commit()

    send_email_confirmation(email, new_token.token)

    return user.id


def confirm_email_token_1(user_id, token):
    auth_token = AuthToken.query.filter_by(user_id=user_id, type=2).first()
    if not auth_token:      
        return abort(400)

    if auth_token.token == token:
        db.session.delete(auth_token)
        db.session.commit()
        flask_login.login_user(User.query.filter_by(id=user_id).first())
        return True
    else:
        return False
    
def reset_password(user_id, new_password):
    user = User.query.filter_by(id=user_id).first()
    if not user:
        return False

    hashed_password = bcrypt.generate_password_hash(new_password)
    user.password = hashed_password
    db.session.commit()
    return True
