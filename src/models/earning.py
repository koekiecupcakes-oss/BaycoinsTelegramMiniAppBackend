from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from src.models.user import db

class Earning(db.Model):
    __tablename__ = 'earnings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'video', 'game', 'survey', 'referral', 'ptc'
    amount = db.Column(db.Integer, nullable=False)  # Amount in Baycoins
    description = db.Column(db.String(200))
    status = db.Column(db.String(20), default='completed')  # 'completed', 'pending', 'failed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('earnings', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'amount': self.amount,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'earning', 'redemption'
    method = db.Column(db.String(50))  # 'paypal', 'bitcoin', 'bank_transfer'
    amount = db.Column(db.Integer, nullable=False)  # Amount in Baycoins (negative for redemptions)
    status = db.Column(db.String(20), default='completed')  # 'completed', 'pending', 'processing', 'failed'
    external_id = db.Column(db.String(100))  # External transaction ID
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref=db.backref('transactions', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'method': self.method,
            'amount': self.amount,
            'status': self.status,
            'external_id': self.external_id,
            'created_at': self.created_at.isoformat()
        }

class Game(db.Model):
    __tablename__ = 'games'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    category = db.Column(db.String(50), nullable=False)  # 'arcade', 'puzzle', 'strategy'
    difficulty = db.Column(db.String(20), nullable=False)  # 'easy', 'medium', 'hard'
    reward_min = db.Column(db.Integer, nullable=False)
    reward_max = db.Column(db.Integer, nullable=False)
    play_time_min = db.Column(db.Integer)  # in minutes
    play_time_max = db.Column(db.Integer)  # in minutes
    rating = db.Column(db.Float, default=0.0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'difficulty': self.difficulty,
            'reward_min': self.reward_min,
            'reward_max': self.reward_max,
            'play_time_min': self.play_time_min,
            'play_time_max': self.play_time_max,
            'rating': self.rating,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class Referral(db.Model):
    __tablename__ = 'referrals'
    
    id = db.Column(db.Integer, primary_key=True)
    referrer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    referred_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    commission_rate = db.Column(db.Float, default=0.20)  # 20% commission
    total_earned = db.Column(db.Integer, default=0)  # Total Baycoins earned from this referral
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    referrer = db.relationship('User', foreign_keys=[referrer_id], backref='referrals_made')
    referred = db.relationship('User', foreign_keys=[referred_id], backref='referred_by')
    
    def to_dict(self):
        return {
            'id': self.id,
            'referrer_id': self.referrer_id,
            'referred_id': self.referred_id,
            'commission_rate': self.commission_rate,
            'total_earned': self.total_earned,
            'created_at': self.created_at.isoformat()
        }

