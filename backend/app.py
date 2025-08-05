from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os

from models import db, User


# --- Flask App Setup ---
app = Flask(__name__)
CORS(app)

# --- Configuration ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # Max file size 5MB

# --- Initialize DB ---
db.init_app(app)

with app.app_context():
    db.create_all()

# --- Routes ---

@app.route('/signup', methods=['POST'])
def signup():
    data = request.form
    file = request.files.get('profile_pic')

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400

    profile_filename = None
    if file:
        filename = secure_filename(file.filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        profile_filename = filename

    new_user = User(
        role=data['role'],
        username=data['username'],
        email=data['email'],
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        address_line1=data.get('address_line1', ''),
        city=data.get('city', ''),
        state=data.get('state', ''),
        pincode=data.get('pincode', ''),
        profile_pic=profile_filename or ''
    )
    new_user.set_password(data['password'])

    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': 'Signup successful'}), 200

@app.route('/login', methods=['POST'])
def login():
    if not request.is_json:
        return jsonify({'message': 'Request must be in JSON format'}), 415

    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role')

    user = User.query.filter_by(username=username, role=role).first()

    if user and user.check_password(password):
        return jsonify({
            'message': 'Login successful',
            'role': user.role,
            'username': user.username
        }), 200
    else:
        return jsonify({'message': 'Login failed'}), 401

@app.route('/dashboard/<role>/<username>', methods=['GET'])
def dashboard(role, username):
    user = User.query.filter_by(username=username, role=role).first()

    if user:
        return jsonify({
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'role': user.role,
            'address_line1': user.address_line1,
            'city': user.city,
            'state': user.state,
            'pincode': user.pincode,
            'profile_pic': user.profile_pic
        }), 200
    else:
        return jsonify({'message': 'User not found'}), 404

# --- Run Server ---
if __name__ == '__main__':
    app.run(debug=True)
