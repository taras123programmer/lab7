from flask import *
from flask import current_app as app
from app import user_service
from app.logger import send_log
from app.models import User
import re
from flask_login import current_user, login_required, logout_user

password_pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$'

@app.route("/sign_up", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if 'email' in request.form and 'password' in request.form and 'confirm_password' in request.form and (
        'captcha' in request.form):
            email = request.form['email']
            password = request.form['password']
            confirm_password = request.form['confirm_password']
            captcha = request.form['captcha']

            if password != confirm_password:
                flash('Паролі не співпадають!', 'danger')
                return redirect("/sign_up")
            
            if not re.match(password_pattern, password):
                flash('Пароль повинен містити мінімум 8 символів, включаючи великі та малі літери, цифри та спеціальні символи.', 'danger')
                return redirect("/sign_up")
            
            if captcha != session.get("captcha_text", ""):
                flash('Неправильна CAPTCHA!', 'danger')
                return redirect("/sign_up")
            
            if user_service.register_user(email, password):
                #flash('Реєстрація успішна!', 'success')
                send_log("INFO", f"New user registered: {email}")
                return redirect("/confirm_email")
            else:
                send_log("INFO", f"Registration failed for existing user: {email}")
                flash('Такий користувач вже зареєстрований!', 'danger')
                return redirect("/sign_up")
        else:
            abort(400)

    else:
        captha_text, captcha_image = user_service.create_captcha()
        session["captcha_text"] = captha_text

        return render_template("register.html", captcha_image=captcha_image)    

@app.route("/login")
def login():
    if 'email' in request.args and 'password' in request.args:
        email = request.args['email']
        password = request.args['password']
        message, category = user_service.login_user(email, password)
        flash(message, category)
        send_log("INFO", f"Login attempt for user: {email} - {message}")
        return redirect('/')

    else:
        return render_template("login.html")
    
@app.route("/logout")
def logout():
    logout_user()
    send_log("INFO", f"User logged out: {current_user.email}")
    return redirect('/login')

@app.route("/")
def profile():
    if not current_user.is_authenticated:
        return redirect('/login')
    if not current_user.is_confirmed:
        return redirect('/confirm_email')
    
    return render_template("profile.html",user=current_user)

@app.route("/confirm_email")
def confirm_email():       
    if not current_user.is_authenticated:
        return redirect('/login')
    
    if 'token' in request.args:
        token = request.args['token']

        if user_service.confirm_email_token(current_user.id, token):
            send_log("INFO", f"Email confirmed for user: {current_user.email}")
            flash('Реєстрація пройшла успішно!', 'success')
            return redirect('/')
        else:
            send_log("WARNING", f"Invalid email confirmation token for user: {current_user.email}")
            flash('Невірний токен підтвердження!', 'danger')
            return redirect('/confirm_email')
 
    
    return render_template("confirm_email.html", email=current_user.email)

@app.route("/restore_password", methods=['GET', 'POST'])
def restore_password():
    if 'email' in request.args:
        email = request.args['email']
        user_id = user_service.send_password_restoration_email(email)
        if user_id is None:
            send_log("WARNING", f"Password restoration requested for non-existing user: {email}")
            flash('Такого користувача не існує!', 'danger')
            return redirect('/restore_password')
        return redirect(f"restore_password/confirm?user={user_id}")

    else:
        return render_template("restore_password.html")
    
@app.route("/restore_password/confirm", methods=['GET', 'POST'])
def comfirm_restore_password():       
    user_id = request.args['user']
    if 'token' in request.args:
        token = request.args['token']
        if user_service.confirm_email_token_1(user_id, token):
            return redirect('/reset_password')
        else:
            send_log("WARNING", f"Invalid password restoration token for user ID: {user_id}")
            flash('Невірний токен підтвердження!', 'danger')
            return redirect(f'/restore_password/confirm?user={user_id}')
    else:
        return render_template("confirm_restore_password.html", user_id=user_id)

@login_required
@app.route("/reset_password", methods=['GET', 'POST'])
def reset_password():
    if 'password' in request.form and 'confirm_password' in request.form:
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Паролі не співпадають!', 'danger')
            return redirect(f'/reset_password')
        
        if not re.match(password_pattern, password):
            flash('Пароль повинен містити мінімум 8 символів, включаючи великі та малі літери, цифри та спеціальні символи.', 'danger')
            return redirect(f'/reset_password')
        
        user_service.reset_password(current_user.id, password)
        flash('Пароль успішно змінено!', 'success')
        send_log("INFO", f"Password reset for user: {current_user.email}")
        return redirect('/')

    else:
        return render_template("reset_password.html")

