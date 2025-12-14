from flask import Flask
from flask_login import current_user # <--- Не забудь цей імпорт!
from app.config import Config
from app.extensions import db, login_manager, migrate
from app.models import User, Message # <--- Додай Message сюди
from datetime import datetime
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.blueprints.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.blueprints.social import social_bp
    app.register_blueprint(social_bp, url_prefix='/social')

    from app.blueprints.tamagotchi import tamagotchi_bp
    app.register_blueprint(tamagotchi_bp, url_prefix='/game')

    from app.blueprints.chat import chat_bp
    app.register_blueprint(chat_bp, url_prefix='/messages')

    from app.blueprints.main import main_bp
    app.register_blueprint(main_bp)

    @app.context_processor
    def inject_unread_count():
        if not current_user.is_authenticated:
            return dict(unread_count=0)

        count = Message.query.filter_by(receiver_id=current_user.id, is_read=False).count()
        return dict(unread_count=count)
    @app.context_processor
    def inject_datetime():
        return {'datetime': datetime}

    return app