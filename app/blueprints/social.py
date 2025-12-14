from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, Friendship

social_bp = Blueprint('social', __name__)

@social_bp.route('/friends', methods=['GET', 'POST'])
@login_required
def friends_list():
    all_connections = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) | (Friendship.friend_id == current_user.id))
    ).all()

    connected_ids = set()
    for f in all_connections:
        connected_ids.add(f.user_id)
        connected_ids.add(f.friend_id)

    search_results = []
    if request.method == 'POST':
        query = request.form.get('search_query')
        if query:
            search_results = User.query.filter(
                User.nickname.ilike(f'%{query}%'), 
                User.id != current_user.id
            ).all()

    incoming_requests = db.session.query(User, Friendship.id).join(Friendship, Friendship.user_id == User.id)\
        .filter(Friendship.friend_id == current_user.id, Friendship.status == 'pending').all()

    friends_1 = db.session.query(User).join(Friendship, Friendship.friend_id == User.id)\
        .filter(Friendship.user_id == current_user.id, Friendship.status == 'accepted')

    friends_2 = db.session.query(User).join(Friendship, Friendship.user_id == User.id)\
        .filter(Friendship.friend_id == current_user.id, Friendship.status == 'accepted')

    my_friends = friends_1.union(friends_2).all()

    return render_template('social/friends_list.html', 
                           friends=my_friends, 
                           requests=incoming_requests, 
                           search_results=search_results,
                           connected_ids=connected_ids)

@social_bp.route('/add/<int:user_id>')
@login_required
def add_friend(user_id):
    existing = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == user_id)) |
        ((Friendship.user_id == user_id) & (Friendship.friend_id == current_user.id))
    ).first()

    if not existing:
        new_friendship = Friendship(user_id=current_user.id, friend_id=user_id, status='pending')
        db.session.add(new_friendship)
        db.session.commit()
        flash('Request sent!', 'success')

    return redirect(url_for('social.friends_list'))

@social_bp.route('/accept/<int:friendship_id>')
@login_required
def accept_request(friendship_id):
    friendship = Friendship.query.get_or_404(friendship_id)
    if friendship.friend_id != current_user.id:
        return redirect(url_for('social.friends_list'))

    friendship.status = 'accepted'
    db.session.commit()
    flash('Friend added!', 'success')
    return redirect(url_for('social.friends_list'))

@social_bp.route('/reject/<int:friendship_id>')
@login_required
def reject_request(friendship_id):
    friendship = Friendship.query.get_or_404(friendship_id)
    if friendship.friend_id == current_user.id:
        db.session.delete(friendship)
        db.session.commit()
        flash('Request denied.', 'info')
    return redirect(url_for('social.friends_list'))

@social_bp.route('/remove/<int:friend_id>')
@login_required
def remove_friend(friend_id):
    friendship = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == friend_id)) |
        ((Friendship.user_id == friend_id) & (Friendship.friend_id == current_user.id))
    ).first_or_404()

    db.session.delete(friendship)
    db.session.commit()
    flash('Friend removed.', 'info')

    return redirect(url_for('social.friends_list'))