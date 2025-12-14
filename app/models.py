from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db

inventory = db.Table('inventory',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id')),
    db.Column('item_id', db.Integer, db.ForeignKey('shop_items.id'))
)

user_achievements = db.Table('user_achievements',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id')),
    db.Column('achievement_id', db.Integer, db.ForeignKey('achievements.id')),
    db.Column('unlocked_at', db.DateTime, default=datetime.utcnow)
)

class Friendship(db.Model):
    __tablename__ = 'friendships'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    friend_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    avatar_url = db.Column(db.String(255), default='default_pixel.png')
    coins = db.Column(db.Integer, default=100) 
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tamagotchi = db.relationship('Tamagotchi', backref='owner', uselist=False, cascade="all, delete-orphan")
    achievements = db.relationship('Achievement', secondary=user_achievements, backref='users')
    last_daily_bonus = db.Column(db.DateTime) 
    items = db.relationship('ShopItem', secondary=inventory, backref='owners')

    messages_sent = db.relationship('Message', foreign_keys='Message.sender_id', backref='author', lazy='dynamic')
    messages_received = db.relationship('Message', foreign_keys='Message.receiver_id', backref='recipient', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    current_theme = db.Column(db.String(50), default='theme-classic')

class Tamagotchi(db.Model):
    __tablename__ = 'tamagotchis'

    last_energy_update = db.Column(db.DateTime, default=datetime.utcnow)

    is_sick = db.Column(db.Boolean, default=False)
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    name = db.Column(db.String(50), default='PixelPet')

    level = db.Column(db.Integer, default=1)
    exp = db.Column(db.Integer, default=0)
    hunger = db.Column(db.Integer, default=80)
    cleanliness = db.Column(db.Integer, default=80)
    happiness = db.Column(db.Integer, default=80)
    current_skin_id = db.Column(db.Integer, default=0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)

    energy = db.Column(db.Integer, default=10) 
    last_energy_update = db.Column(db.DateTime, default=datetime.utcnow)

class ShopItem(db.Model):
    __tablename__ = 'shop_items'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Integer, nullable=False)
    item_type = db.Column(db.String(50)) 
    image_code = db.Column(db.String(100))

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    body = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
class Achievement(db.Model):
    __tablename__ = 'achievements'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    icon_code = db.Column(db.String(50))

    reward_coins = db.Column(db.Integer, default=50)