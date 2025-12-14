from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models import User, Message

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/<username>', methods=['GET', 'POST'])
@login_required
def chat_room(username):
    friend = User.query.filter_by(nickname=username).first_or_404()

    if friend.id == current_user.id:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        body = request.form.get('message_body')
        if body:
            msg = Message(
                sender_id=current_user.id,
                receiver_id=friend.id,
                body=body
            )
            db.session.add(msg)
            db.session.commit()
            return redirect(url_for('chat.chat_room', username=username))

    messages = Message.query.filter(
        or_(
            (Message.sender_id == current_user.id) & (Message.receiver_id == friend.id),
            (Message.sender_id == friend.id) & (Message.receiver_id == current_user.id)
        )
    ).order_by(Message.timestamp.asc()).all()

    unread_msgs = Message.query.filter_by(sender_id=friend.id, receiver_id=current_user.id, is_read=False).all()
    for msg in unread_msgs:
        msg.is_read = True
    db.session.commit()

    return render_template('chat/chat_room.html', friend=friend, messages=messages)

@chat_bp.route('/')
@login_required
def inbox():
    return redirect(url_for('social.friends_list'))