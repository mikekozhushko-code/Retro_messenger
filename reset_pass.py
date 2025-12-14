from app import create_app
from app.extensions import db
from app.models import User


app = create_app()

def reset_password():
    with app.app_context():
        print("--- 🛠️ PASSWORD RESET TOOL 🛠️ ---")
        email = input("Введіть EMAIL користувача: ")
        
        user = User.query.filter_by(email=email).first()
        
        if user:
            print(f"Користувача знайдено: {user.nickname}")
            new_pass = input("Введіть НОВИЙ пароль: ")
            
            user.set_password(new_pass) 
            db.session.commit()
            
            print(f"✅ УСПІХ! Пароль для {user.nickname} змінено.")
        else:
            print("❌ ПОМИЛКА: Користувача з таким email не знайдено.")

if __name__ == "__main__":
    reset_password()