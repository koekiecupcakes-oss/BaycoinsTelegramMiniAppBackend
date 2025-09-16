from flask import Blueprint, request, jsonify
from src.models.user import User, db
from src.models.earning import Referral

referral_bp = Blueprint('referral', __name__)

@referral_bp.route('/referrals/<int:user_id>', methods=['GET'])
def get_referrals(user_id):
    try:
        user = User.query.get_or_404(user_id)
        
        # Get all users referred by this user
        referrals = db.session.query(Referral, User).join(
            User, Referral.referred_id == User.id
        ).filter(Referral.referrer_id == user_id).all()
        
        referral_data = []
        total_commission = 0
        
        for referral, referred_user in referrals:
            commission_earned = int(referred_user.total_earned * referral.commission_rate)
            total_commission += commission_earned
            
            referral_data.append({
                'id': referral.id,
                'username': referred_user.username,
                'total_earned': referred_user.total_earned,
                'commission_earned': commission_earned,
                'commission_rate': referral.commission_rate,
                'joined_date': referral.created_at.isoformat()
            })
        
        return jsonify({
            'referral_code': user.referral_code,
            'total_referrals': len(referral_data),
            'total_commission': total_commission,
            'referrals': referral_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@referral_bp.route('/referral/validate/<referral_code>', methods=['GET'])
def validate_referral_code(referral_code):
    try:
        user = User.query.filter_by(referral_code=referral_code).first()
        
        if not user:
            return jsonify({'valid': False, 'message': 'Invalid referral code'}), 404
        
        return jsonify({
            'valid': True,
            'referrer': {
                'username': user.username,
                'level': user.level
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@referral_bp.route('/referral/stats/<int:user_id>', methods=['GET'])
def get_referral_stats(user_id):
    try:
        user = User.query.get_or_404(user_id)
        
        # Count total referrals
        total_referrals = Referral.query.filter_by(referrer_id=user_id).count()
        
        # Calculate total commission earned
        referrals = db.session.query(Referral, User).join(
            User, Referral.referred_id == User.id
        ).filter(Referral.referrer_id == user_id).all()
        
        total_commission = sum(
            int(referred_user.total_earned * referral.commission_rate)
            for referral, referred_user in referrals
        )
        
        # Get recent referrals (last 5)
        recent_referrals = db.session.query(Referral, User).join(
            User, Referral.referred_id == User.id
        ).filter(Referral.referrer_id == user_id).order_by(
            Referral.created_at.desc()
        ).limit(5).all()
        
        recent_data = [
            {
                'username': referred_user.username,
                'joined_date': referral.created_at.isoformat(),
                'total_earned': referred_user.total_earned,
                'commission_earned': int(referred_user.total_earned * referral.commission_rate)
            }
            for referral, referred_user in recent_referrals
        ]
        
        return jsonify({
            'referral_code': user.referral_code,
            'total_referrals': total_referrals,
            'total_commission': total_commission,
            'commission_rate': 0.20,  # 20%
            'recent_referrals': recent_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

