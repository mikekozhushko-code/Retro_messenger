import os
from PIL import Image 
from flask import current_app

def save_pixelated_avatar(form_picture, nickname):
    """
    1. Зберігає оригінал.
    2. Стискає його до 32x32 (щоб вбити якість).
    3. Розтягує назад до 256x256 (без згладжування).
    Результат: Піксельне фото.
    """
    f_name = f"avatar_{nickname}.png"
    picture_path = os.path.join(current_app.root_path, 'static/images/avatars', f_name)

    i = Image.open(form_picture)

    small_img = i.resize((32, 32), Image.NEAREST)

    pixelated_img = small_img.resize((256, 256), Image.NEAREST)

    os.makedirs(os.path.dirname(picture_path), exist_ok=True)
    pixelated_img.save(picture_path)

    return f_name