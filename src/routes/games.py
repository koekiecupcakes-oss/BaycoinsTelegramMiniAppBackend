from flask import Blueprint, request, jsonify
from src.models.earning import Game, db

games_bp = Blueprint('games', __name__)

@games_bp.route('/games', methods=['GET'])
def get_games():
    try:
        category = request.args.get('category')
        
        query = Game.query.filter_by(is_active=True)
        
        if category and category.lower() != 'all':
            query = query.filter_by(category=category.lower())
        
        games = query.order_by(Game.rating.desc()).all()
        
        return jsonify({
            'games': [game.to_dict() for game in games]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@games_bp.route('/games/<int:game_id>', methods=['GET'])
def get_game(game_id):
    try:
        game = Game.query.get_or_404(game_id)
        return jsonify({'game': game.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@games_bp.route('/games/seed', methods=['POST'])
def seed_games():
    """Seed the database with sample games"""
    try:
        # Check if games already exist
        if Game.query.first():
            return jsonify({'message': 'Games already seeded'}), 200
        
        sample_games = [
            {
                'title': 'Neon Runner',
                'description': 'Fast-paced endless runner with neon aesthetics',
                'category': 'arcade',
                'difficulty': 'easy',
                'reward_min': 40,
                'reward_max': 60,
                'play_time_min': 2,
                'play_time_max': 5,
                'rating': 4.8
            },
            {
                'title': 'Crypto Puzzle',
                'description': 'Match crypto symbols to earn rewards',
                'category': 'puzzle',
                'difficulty': 'medium',
                'reward_min': 60,
                'reward_max': 90,
                'play_time_min': 5,
                'play_time_max': 10,
                'rating': 4.6
            },
            {
                'title': 'Space Defender',
                'description': 'Defend your base from alien invaders',
                'category': 'strategy',
                'difficulty': 'hard',
                'reward_min': 80,
                'reward_max': 120,
                'play_time_min': 10,
                'play_time_max': 15,
                'rating': 4.9
            },
            {
                'title': 'Memory Matrix',
                'description': 'Test your memory with glowing patterns',
                'category': 'puzzle',
                'difficulty': 'medium',
                'reward_min': 50,
                'reward_max': 70,
                'play_time_min': 3,
                'play_time_max': 7,
                'rating': 4.5
            },
            {
                'title': 'Coin Collector',
                'description': 'Collect as many coins as possible',
                'category': 'arcade',
                'difficulty': 'easy',
                'reward_min': 30,
                'reward_max': 50,
                'play_time_min': 2,
                'play_time_max': 4,
                'rating': 4.3
            }
        ]
        
        for game_data in sample_games:
            game = Game(**game_data)
            db.session.add(game)
        
        db.session.commit()
        
        return jsonify({'message': 'Games seeded successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@games_bp.route('/games/leaderboard', methods=['GET'])
def get_leaderboard():
    """Get top players for games"""
    try:
        # This is a mock leaderboard - in a real app, you'd track game scores
        mock_leaderboard = [
            {'rank': 1, 'username': 'CyberGamer', 'score': 15420},
            {'rank': 2, 'username': 'NeonMaster', 'score': 12890},
            {'rank': 3, 'username': 'PixelHunter', 'score': 11750},
            {'rank': 4, 'username': 'ArcadeKing', 'score': 10200},
            {'rank': 5, 'username': 'SpeedRunner', 'score': 9850}
        ]
        
        return jsonify({'leaderboard': mock_leaderboard}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

