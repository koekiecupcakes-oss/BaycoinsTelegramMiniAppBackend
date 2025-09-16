from flask import Blueprint, request, jsonify
from src.models.user import User, db
from src.models.earning import Transaction
from datetime import datetime
import uuid

redemption_bp = Blueprint('redemption', __name__)

@redemption_bp.route('/redeem/paypal', methods=['POST'])
def redeem_paypal():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        paypal_email = data.get('paypal_email')
        
        if not user_id or not amount or not paypal_email:
            return jsonify({'error': 'User ID, amount, and PayPal email are required'}), 400
        
        if amount < 1000:
            return jsonify({'error': 'Minimum redemption amount is 1000 Baycoins'}), 400
        
        user = User.query.get_or_404(user_id)
        
        if user.balance < amount:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Deduct from user balance
        user.balance -= amount
        
        # Create redemption transaction
        transaction = Transaction(
            user_id=user_id,
            type='redemption',
            method='paypal',
            amount=-amount,  # Negative for redemptions
            status='processing',
            external_id=str(uuid.uuid4())
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'PayPal redemption request submitted successfully',
            'transaction_id': transaction.id,
            'amount': amount,
            'new_balance': user.balance,
            'status': 'processing'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@redemption_bp.route('/redeem/bitcoin', methods=['POST'])
def redeem_bitcoin():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        bitcoin_address = data.get('bitcoin_address')
        
        if not user_id or not amount or not bitcoin_address:
            return jsonify({'error': 'User ID, amount, and Bitcoin address are required'}), 400
        
        if amount < 5000:
            return jsonify({'error': 'Minimum redemption amount is 5000 Baycoins'}), 400
        
        user = User.query.get_or_404(user_id)
        
        if user.balance < amount:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Deduct from user balance
        user.balance -= amount
        
        # Create redemption transaction
        transaction = Transaction(
            user_id=user_id,
            type='redemption',
            method='bitcoin',
            amount=-amount,  # Negative for redemptions
            status='processing',
            external_id=str(uuid.uuid4())
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Bitcoin redemption request submitted successfully',
            'transaction_id': transaction.id,
            'amount': amount,
            'new_balance': user.balance,
            'status': 'processing'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@redemption_bp.route('/redeem/bank', methods=['POST'])
def redeem_bank():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        amount = data.get('amount')
        bank_details = data.get('bank_details')
        
        if not user_id or not amount or not bank_details:
            return jsonify({'error': 'User ID, amount, and bank details are required'}), 400
        
        if amount < 2000:
            return jsonify({'error': 'Minimum redemption amount is 2000 Baycoins'}), 400
        
        user = User.query.get_or_404(user_id)
        
        if user.balance < amount:
            return jsonify({'error': 'Insufficient balance'}), 400
        
        # Deduct from user balance
        user.balance -= amount
        
        # Create redemption transaction
        transaction = Transaction(
            user_id=user_id,
            type='redemption',
            method='bank_transfer',
            amount=-amount,  # Negative for redemptions
            status='processing',
            external_id=str(uuid.uuid4())
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'message': 'Bank transfer redemption request submitted successfully',
            'transaction_id': transaction.id,
            'amount': amount,
            'new_balance': user.balance,
            'status': 'processing'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@redemption_bp.route('/redemptions/<int:user_id>', methods=['GET'])
def get_redemptions(user_id):
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        redemptions = Transaction.query.filter_by(
            user_id=user_id,
            type='redemption'
        ).order_by(
            Transaction.created_at.desc()
        ).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'redemptions': [redemption.to_dict() for redemption in redemptions.items],
            'total': redemptions.total,
            'pages': redemptions.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@redemption_bp.route('/redemption/<int:transaction_id>/status', methods=['GET'])
def get_redemption_status(transaction_id):
    try:
        transaction = Transaction.query.get_or_404(transaction_id)
        
        if transaction.type != 'redemption':
            return jsonify({'error': 'Invalid transaction type'}), 400
        
        return jsonify({
            'transaction_id': transaction.id,
            'status': transaction.status,
            'amount': abs(transaction.amount),
            'method': transaction.method,
            'created_at': transaction.created_at.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

