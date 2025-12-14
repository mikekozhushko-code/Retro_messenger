from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import User
import re 

auth_bp = Blueprint('auth', __name__)

def check_password_strength(password):
    if len(password) < 6:
        return "Пароль надто короткий (мінімум 6 символів)"
    if not re.search(r"[a-z]", password):
        return "Потрібна хоча б одна маленька літера"
    if not re.search(r"[A-Z]", password):
        return "Потрібна хоча б одна ВЕЛИКА літера"
    if not re.search(r"[0-9]", password):
        return "Потрібна хоча б одна цифра"
    return None

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        nickname = request.form.get('nickname')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('ERROR: Паролі не співпадають!', 'error')
            return redirect(url_for('auth.register'))

        password_error = check_password_strength(password)
        if password_error:
            flash(f'ERROR: {password_error}', 'error')
            return redirect(url_for('auth.register'))

        user_exists = User.query.filter((User.email == email) | (User.nickname == nickname)).first()
        if user_exists:
            flash('ERROR: Такий нікнейм або пошта вже зайняті!', 'error')
            return redirect(url_for('auth.register'))

        new_user = User(
            first_name=first_name,
            last_name=last_name,
            nickname=nickname,
            email=email
        )
        new_user.set_password(password) 

        db.session.add(new_user)
        db.session.commit()

        flash('SUCCESS: PLAYER 1 READY! Тепер увійдіть.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('ERROR: Game Over. Невірний логін або пароль.', 'error')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('See you next game!', 'info')
    return redirect(url_for('auth.login'))