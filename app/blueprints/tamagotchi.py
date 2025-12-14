from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Tamagotchi, ShopItem, Achievement
from datetime import datetime
import random 
tamagotchi_bp = Blueprint('tamagotchi', __name__)

@tamagotchi_bp.route('/')
@login_required
def my_pet():
    pet = current_user.tamagotchi

    if not pet:
        pet = Tamagotchi(user_id=current_user.id)
        db.session.add(pet)
        db.session.commit()

    time_diff = (datetime.utcnow() - pet.last_updated).total_seconds() / 60
    stats_drop = int(time_diff / 10) 

    if stats_drop > 0:
        pet.hunger = max(0, pet.hunger - stats_drop)
        pet.cleanliness = max(0, pet.cleanliness - stats_drop)
        pet.happiness = max(0, pet.happiness - stats_drop)
        pet.last_updated = datetime.utcnow()
    if stats_drop > 0:
        pet.last_updated = datetime.utcnow()

        if (pet.hunger < 20 or pet.cleanliness < 20 or pet.happiness < 20) and not pet.is_sick:
            if random.random() < 0.2:
                pet.is_sick = True
                flash('OH NO! YOUR PET GOT SICK! 🤢 NEED MEDICINE!', 'error')
    if pet.last_energy_update is None:
        pet.last_energy_update = datetime.utcnow()
        pet.energy = 10
        db.session.commit()

    energy_diff_minutes = (datetime.utcnow() - pet.last_energy_update).total_seconds() / 60
    energy_gain = int(energy_diff_minutes / 5) 

    if energy_gain > 0 and pet.energy < 10:
        pet.energy = min(10, pet.energy + energy_gain)
        pet.last_energy_update = datetime.utcnow() 

    db.session.commit()

    current_skin = "DEFAULT"
    if pet.current_skin_id != 0:
        skin_item = ShopItem.query.get(pet.current_skin_id)
        if skin_item:
            current_skin = skin_item.image_code

    return render_template('main/tamagotchi.html', pet=pet, current_skin=current_skin)

@tamagotchi_bp.route('/action/<action_type>')
@login_required
def pet_action(action_type):
    pet = current_user.tamagotchi
    if not pet: return redirect(url_for('tamagotchi.my_pet'))

    if action_type == 'cure':
        if pet.is_sick:
            if pet.energy >= 2: 
                pet.is_sick = False
                pet.energy -= 2
                pet.hunger = max(pet.hunger, 30)
                pet.cleanliness = max(pet.cleanliness, 30)
                pet.happiness = max(pet.happiness, 30)
                flash('PET CURED! FEELS BETTER NOW! [-2 ENERGY]', 'success')
            else:
                flash('NOT ENOUGH ENERGY TO CURE! (NEED 2)', 'error')
        else:
            flash('PET IS HEALTHY! NO MEDICINE NEEDED.', 'info')
        return redirect(url_for('tamagotchi.my_pet'))

    if pet.is_sick:
        flash('PET IS SICK! 🤢 CANNOT DO THIS. CURE FIRST!', 'error')
        return redirect(url_for('tamagotchi.my_pet'))

    if pet.energy <= 0:
        flash('NO ENERGY! WAIT 5 MIN 💤', 'error')
        return redirect(url_for('tamagotchi.my_pet'))

    msg = ""
    if action_type == 'feed':
        if pet.hunger >= 100:
            flash('PET IS FULL!', 'info')
            return redirect(url_for('tamagotchi.my_pet'))
        pet.hunger = min(100, pet.hunger + 20)
        msg = "YUMMY! (+20 HUNGER)"

    elif action_type == 'clean':
        if pet.cleanliness >= 100:
            flash('PET IS CLEAN!', 'info')
            return redirect(url_for('tamagotchi.my_pet'))
        pet.cleanliness = min(100, pet.cleanliness + 30)
        msg = "FRESH! (+30 CLEAN)"

    elif action_type == 'pet':
        if pet.happiness >= 100:
            flash('PET IS HAPPY!', 'info')
            return redirect(url_for('tamagotchi.my_pet'))
        pet.happiness = min(100, pet.happiness + 15)
        msg = "LOVE! (+15 HAPPY)"

    if msg:
        pet.energy -= 1
        pet.exp += 10
        flash(f'{msg} [-1 ENERGY]', 'success')

    if pet.exp >= 100:
        pet.level += 1
        pet.exp -= 100
        current_user.coins += 50 
        pet.energy = 10 
        flash(f'LEVEL UP! ENERGY RESTORED!', 'success')

        check_level_achievements(current_user, pet.level)

    pet.last_updated = datetime.utcnow()
    db.session.commit()

    return redirect(url_for('tamagotchi.my_pet'))

@tamagotchi_bp.route('/shop')
@login_required
def shop():
    items = ShopItem.query.all()
    if not items:
        seed_shop()
        items = ShopItem.query.all()

    return render_template('main/shop.html', items=items)

@tamagotchi_bp.route('/buy/<int:item_id>')
@login_required
def buy_item(item_id):
    item = ShopItem.query.get_or_404(item_id)

    if item in current_user.items:
        flash('ALREADY OWNED!', 'info')
        return redirect(url_for('tamagotchi.shop'))

    if current_user.coins >= item.price:
        current_user.coins -= item.price
        current_user.items.append(item)
        db.session.commit()
        flash(f'BOUGHT {item.name}!', 'success')
    else:
        flash('NOT ENOUGH COINS!', 'error')

    return redirect(url_for('tamagotchi.shop'))

@tamagotchi_bp.route('/equip/<int:item_id>')
@login_required
def equip_item(item_id):
    item = ShopItem.query.get_or_404(item_id)

    if item in current_user.items:
        current_user.tamagotchi.current_skin_id = item.id
        db.session.commit()
        flash(f'EQUIPPED: {item.name}', 'success')
    else:
        flash('YOU DONT OWN THIS!', 'error')

    return redirect(url_for('tamagotchi.shop'))

@tamagotchi_bp.route('/unequip')
@login_required
def unequip():
    current_user.tamagotchi.current_skin_id = 0
    db.session.commit()
    flash('EQUIPPED: DEFAULT', 'success')
    return redirect(url_for('tamagotchi.shop'))

def seed_shop():
    i1 = ShopItem(name="COOL SHADES", description="Stylish glasses", price=100, item_type="skin", image_code="( ⌐■_■ )")
    i2 = ShopItem(name="ROBOT MODE", description="Beep Boop", price=250, item_type="skin", image_code="[ 0_0 ]")
    i3 = ShopItem(name="CAT EARS", description="Meow?", price=500, item_type="skin", image_code="( ^..^ )")
    i4 = ShopItem(name="GHOST", description="Spooky...", price=666, item_type="skin", image_code="( x_x )")

    db.session.add_all([i1, i2, i3, i4])
    db.session.commit()

def check_level_achievements(user, level):
    if level >= 2:
        unlock(user, "BEGINNER")
    if level >= 5:
        unlock(user, "BEST FRIEND")

def unlock(user, title):
    ach = Achievement.query.filter_by(title=title).first()
    if ach and ach not in user.achievements:
        user.achievements.append(ach)
        user.coins += ach.reward_coins
        db.session.commit()
        flash(f'ACHIEVEMENT UNLOCKED: {title} (+{ach.reward_coins} COINS)', 'success')