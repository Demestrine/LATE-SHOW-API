from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_restful import Api
from server.models import db, Episode, Guest, Appearance


# create app factory
def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate = Migrate(app, db)
    api = Api(app)

    # index route
    @app.route('/')
    def index():
        return jsonify({'message': 'Late Show API running'})

    # get all episodes
    @app.route('/episodes', methods=['GET'])
    def get_episodes():
        episodes = Episode.query.all()
        return jsonify([ep.to_dict() for ep in episodes])

    # post new appearance
    @app.route('/appearances', methods=['POST'])
    def create_appearance():
        data = request.get_json()
        rating = data.get('rating')
        episode_id = data.get('episode_id')
        guest_id = data.get('guest_id')

        # simple validation
        if not all([rating, episode_id, guest_id]):
            return jsonify({'errors': ['missing fields']}), 400
        if not (1 <= rating <= 5):
            return jsonify({'errors': ['rating must be 1-5']}), 400

        episode = db.session.get(Episode, episode_id)  # use Session.get to avoid warnings
        guest = db.session.get(Guest, guest_id)

        if not episode or not guest:
            return jsonify({'errors': ['episode or guest not found']}), 404

        new_appearance = Appearance(rating=rating, episode=episode, guest=guest)
        db.session.add(new_appearance)
        db.session.commit()

        # return fully serializable dict
        return jsonify({
            'id': new_appearance.id,
            'rating': new_appearance.rating,
            'episode_id': episode.id,
            'guest_id': guest.id,
            'episode': episode.to_dict(),
            'guest': guest.to_dict()
        }), 201

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(port=5555)

