from flask import Blueprint, request, jsonify
from src.models.user import User, db
from src.models.earning import Earning, Transaction, Game, Referral
from datetime import datetime, timedelta
import random

earning_bp = Blueprint('earning', __name__)

@earning_bp.route('/earn/video', methods=['POST'])
def watch_video():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        user = User.query.get_or_404(user_id)
        
        # Random reward between 10-50 Baycoins
        reward = random.randint(10, 50)
        
        # Create earning record
        earning = Earning(
            user_id=user_id,
            type='video',
            amount=reward,
            description='Watched rewarded video',
            status='completed'
        )
        
        # Update user balance
        user.balance += reward
        user.total_earned += reward
        user.update_level()
        
        # Create transaction record
        transaction = Transaction(
            user_id=user_id,
            type='earning',
            amount=reward,
            status='completed'
        )
        
        # Handle referral commission
        referral = Referral.query.filter_by(referred_id=user_id).first()
        if referral:
            commission = int(reward * referral.commission_rate)
            referrer = User.query.get(referral.referrer_id)
            if referrer:
                referrer.balance += commission
                referrer.total_earned += commission
                referrer.update_level()
                
                # Create commission earning
                commission_earning = Earning(
                    user_id=referrer.id,
                    type='referral',
                    amount=commission,
                    description=f'Referral commission from {user.username}',
                    status='completed'
                )
                db.session.add(commission_earning)
                
                referral.total_earned += commission
        
        db.session.add(earning)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Video reward earned successfully',
            'reward': reward,
            'new_balance': user.balance
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/earn/ptc', methods=['POST'])
def complete_ptc():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        task_id = data.get('task_id')
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        user = User.query.get_or_404(user_id)
        
        # Random reward between 5-25 Baycoins
        reward = random.randint(5, 25)
        
        # Create earning record
        earning = Earning(
            user_id=user_id,
            type='ptc',
            amount=reward,
            description=f'Completed PTC task #{task_id}',
            status='completed'
        )
        
        # Update user balance
        user.balance += reward
        user.total_earned += reward
        user.update_level()
        
        # Create transaction record
        transaction = Transaction(
            user_id=user_id,
            type='earning',
            amount=reward,
            status='completed'
        )
        
        db.session.add(earning)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'PTC task completed successfully',
            'reward': reward,
            'new_balance': user.balance
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/earn/game', methods=['POST'])
def complete_game():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        game_id = data.get('game_id')
        score = data.get('score', 0)
        
        if not user_id or not game_id:
            return jsonify({'error': 'User ID and Game ID are required'}), 400
        
        user = User.query.get_or_404(user_id)
        game = Game.query.get_or_404(game_id)
        
        # Calculate reward based on game and score
        base_reward = random.randint(game.reward_min, game.reward_max)
        
        # Bonus for high scores
        if score >= 1000:
            base_reward = int(base_reward * 1.5)
        
        # Create earning record
        earning = Earning(
            user_id=user_id,
            type='game',
            amount=base_reward,
            description=f'Played {game.title} - Score: {score}',
            status='completed'
        )
        
        # Update user balance
        user.balance += base_reward
        user.total_earned += base_reward
        user.update_level()
        
        # Create transaction record
        transaction = Transaction(
            user_id=user_id,
            type='earning',
            amount=base_reward,
            status='completed'
        )
        
        db.session.add(earning)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Game completed successfully',
            'reward': base_reward,
            'new_balance': user.balance
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/earn/survey', methods=['POST'])
def complete_survey():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        survey_id = data.get('survey_id')
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        user = User.query.get_or_404(user_id)
        
        # Random reward between 100-500 Baycoins
        reward = random.randint(100, 500)
        
        # Create earning record
        earning = Earning(
            user_id=user_id,
            type='survey',
            amount=reward,
            description=f'Completed survey #{survey_id}',
            status='completed'
        )
        
        # Update user balance
        user.balance += reward
        user.total_earned += reward
        user.update_level()
        
        # Create transaction record
        transaction = Transaction(
            user_id=user_id,
            type='earning',
            amount=reward,
            status='completed'
        )
        
        db.session.add(earning)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Survey completed successfully',
            'reward': reward,
            'new_balance': user.balance
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/earn/daily-bonus', methods=['POST'])
def claim_daily_bonus():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        user = User.query.get_or_404(user_id)
        
        # Check if user already claimed today
        today = datetime.utcnow().date()
        existing_bonus = Earning.query.filter_by(
            user_id=user_id,
            type='daily_bonus'
        ).filter(
            Earning.created_at >= today
        ).first()
        
        if existing_bonus:
            return jsonify({'error': 'Daily bonus already claimed today'}), 400
        
        # Calculate streak and reward
        yesterday = today - timedelta(days=1)
        yesterday_bonus = Earning.query.filter_by(
            user_id=user_id,
            type='daily_bonus'
        ).filter(
            Earning.created_at >= yesterday,
            Earning.created_at < today
        ).first()
        
        base_reward = 100
        streak_bonus = 0
        
        if yesterday_bonus:
            # Continue streak
            streak_bonus = 50
        
        total_reward = base_reward + streak_bonus
        
        # Create earning record
        earning = Earning(
            user_id=user_id,
            type='daily_bonus',
            amount=total_reward,
            description=f'Daily bonus claimed',
            status='completed'
        )
        
        # Update user balance
        user.balance += total_reward
        user.total_earned += total_reward
        user.update_level()
        
        # Create transaction record
        transaction = Transaction(
            user_id=user_id,
            type='earning',
            amount=total_reward,
            status='completed'
        )
        
        db.session.add(earning)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Daily bonus claimed successfully',
            'reward': total_reward,
            'streak_bonus': streak_bonus,
            'new_balance': user.balance
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/earnings/<int:user_id>', methods=['GET'])
def get_earnings(user_id):
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        earnings = Earning.query.filter_by(user_id=user_id).order_by(
            Earning.created_at.desc()
        ).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'earnings': [earning.to_dict() for earning in earnings.items],
            'total': earnings.total,
            'pages': earnings.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@earning_bp.route('/transactions/<int:user_id>', methods=['GET'])
def get_transactions(user_id):
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        transactions = Transaction.query.filter_by(user_id=user_id).order_by(
            Transaction.created_at.desc()
        ).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'transactions': [transaction.to_dict() for transaction in transactions.items],
            'total': transactions.total,
            'pages': transactions.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

