from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    balance = db.Column(db.Integer, default=0)  # Baycoin balance
    total_earned = db.Column(db.Integer, default=0)  # Total Baycoins earned
    level = db.Column(db.String(20), default='Bronze')  # Bronze, Silver, Gold, Platinum
    referral_code = db.Column(db.String(20), unique=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def generate_referral_code(self):
        import random
        import string
        self.referral_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=9))
    
    def get_level(self):
        if self.total_earned >= 50000:
            return 'Platinum'
        elif self.total_earned >= 20000:
            return 'Gold'
        elif self.total_earned >= 5000:
            return 'Silver'
        else:
            return 'Bronze'
    
    def update_level(self):
        self.level = self.get_level()

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'balance': self.balance,
            'total_earned': self.total_earned,
            'level': self.level,
            'referral_code': self.referral_code,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
