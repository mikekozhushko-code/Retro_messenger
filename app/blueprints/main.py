from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Achievement, User, user_achievements
from app.utils import save_pixelated_avatar 
from datetime import datetime, timedelta 
from app.models import User, Tamagotchi, Message, ShopItem, Friendship
import os

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('main/dashboard.html')

@main_bp.route('/achievements')
@login_required
def achievements():

    all_achievements = Achievement.query.all()
    return render_template('main/achievements.html', achievements=all_achievements)



@main_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        
       
        new_theme = request.form.get('change_theme')
        if new_theme:
         
            current_user.current_theme = new_theme
            db.session.commit()
            flash(f'THEME CHANGED TO {new_theme.upper()}!', 'success')
            return redirect(url_for('main.settings')) 

        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename != '':
                try:
   
                    filename = save_pixelated_avatar(file, current_user.nickname)
                    current_user.avatar_url = filename
                    flash('AVATAR UPDATED & PIXELATED!', 'success')
                except Exception as e:
                    flash(f'Error uploading image: {e}', 'error')


        new_nick = request.form.get('nickname')
        new_email = request.form.get('email')
        
        if new_nick and new_nick != current_user.nickname:
            current_user.nickname = new_nick
            flash('NICKNAME CHANGED!', 'success')
            
        if new_email and new_email != current_user.email:
            current_user.email = new_email
            flash('EMAIL CHANGED!', 'success')


        new_pass = request.form.get('password')
        if new_pass:
            current_user.set_password(new_pass)
            flash('PASSWORD UPDATED!', 'success')

        db.session.commit()
        return redirect(url_for('main.settings'))

    return render_template('main/settings.html')


@main_bp.route('/daily_bonus')
@login_required
def daily_bonus():
    now = datetime.utcnow()

    if current_user.last_daily_bonus is None or \
       (now - current_user.last_daily_bonus) > timedelta(days=1):
        
        reward = 150
        current_user.coins += reward
        current_user.last_daily_bonus = now
        db.session.commit()
        flash(f'DAILY BONUS COLLECTED! +{reward} COINS! 💰', 'success')
    else:
   
        next_bonus_time = current_user.last_daily_bonus + timedelta(days=1)
        hours_left = int((next_bonus_time - now).total_seconds() / 3600)
        flash(f'Come back tomorrow! Wait {hours_left} hours.', 'info')
        
    return redirect(url_for('main.dashboard'))

ADMIN_EMAIL = 'bandinth@gmail.com'

@main_bp.route('/admin/db')
@login_required
def admin_db():
    if current_user.email != ADMIN_EMAIL:
        return render_template('base.html', content="ACCESS DENIED. GOD MODE REQUIRED."), 403

    users = User.query.all()
    pets = Tamagotchi.query.all()
    messages = Message.query.all()
    items = ShopItem.query.all()
    
    return render_template('main/admin_debug.html', 
                           users=users, pets=pets, messages=messages, items=items)

@main_bp.route('/admin/reset/<int:user_id>')
@login_required
def admin_reset_password(user_id):
  
    if current_user.email != ADMIN_EMAIL:
        return "DENIED", 403
        
    user = User.query.get_or_404(user_id)
    user.set_password('123456') 
    db.session.commit()
    
    flash(f'Password for {user.nickname} reset to "123456"', 'success')
    return redirect(url_for('main.admin_db'))