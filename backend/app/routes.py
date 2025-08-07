# backend/app/routes.py

from flask import Blueprint, jsonify, request
from .models import User, UserRole
from . import db
from flask_jwt_extended import create_access_token

# Create separate blueprints for different parts of the API
main_bp = Blueprint('main_bp', __name__)
auth_bp = Blueprint('auth_bp', __name__, url_prefix='/auth')

@main_bp.route('/health')
def health_check():
    """
    Health check endpoint to confirm the API is running.
    """
    return jsonify({"status": "ok", "message": "API is running"}), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    username = data.get('username')
    password = data.get('password')
    role = data.get('role')
    first_name = data.get('first_name')
    last_name = data.get('last_name')

    if not all([username, password, role, first_name, last_name]):
        return jsonify({"error": "Missing required fields"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 409

    try:
        user_role = UserRole(role)
    except ValueError:
        return jsonify({"error": "Invalid role"}), 400

    new_user = User(
        username=username,
        role=user_role,
        first_name=first_name,
        last_name=last_name
    )
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User created successfully"}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        access_token = create_access_token(identity={'username': user.username, 'role': user.role.value})
        return jsonify(access_token=access_token), 200

    return jsonify({"error": "Invalid username or password"}), 401
