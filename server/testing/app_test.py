from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

# initialize the db outside of the app so it can be used in tests
db = SQLAlchemy()

# define your models
class Episode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(50))
    number = db.Column(db.Integer)
    appearances = db.relationship('Appearance', backref='episode', cascade='all, delete-orphan')

class Guest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    occupation = db.Column(db.String(100))
    appearances = db.relationship('Appearance', backref='guest', cascade='all, delete-orphan')

class Appearance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer)
    episode_id = db.Column(db.Integer, db.ForeignKey('episode.id'))
    guest_id = db.Column(db.Integer, db.ForeignKey('guest.id'))

# create the app using a factory pattern
def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///late_show.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)  # bind db to this app

    # get all episodes
    @app.route('/episodes', methods=['GET'])
    def get_episodes():
        episodes = Episode.query.all()
        result = []
        for e in episodes:
            result.append({
                'id': e.id,
                'date': e.date,
                'number': e.number,
                'appearances': [
                    {'rating': a.rating, 'guest': {'name': a.guest.name, 'occupation': a.guest.occupation}}
                    for a in e.appearances
                ]
            })
        return jsonify(result), 200

    # get one episode
    @app.route('/episodes/<int:episode_id>', methods=['GET'])
    def get_episode(episode_id):
        e = Episode.query.get(episode_id)
        if not e:
            return {"message": "episode not found"}, 404
        return jsonify({
            'id': e.id,
            'date': e.date,
            'number': e.number,
            'appearances': [
                {'rating': a.rating, 'guest': {'name': a.guest.name, 'occupation': a.guest.occupation}}
                for a in e.appearances
            ]
        }), 200

    # delete an episode
    @app.route('/episodes/<int:episode_id>', methods=['DELETE'])
    def delete_episode(episode_id):
        e = Episode.query.get(episode_id)
        if not e:
            return {"message": "episode not found"}, 404
        db.session.delete(e)
        db.session.commit()
        return {}, 204

    # create a new appearance
    @app.route('/appearances', methods=['POST'])
    def create_appearance():
        data = request.get_json()
        episode_id = data['episode_id']
        guest_id = data['guest_id']
        rating = data['rating']

        episode = Episode.query.get(episode_id)
        guest = Guest.query.get(guest_id)

        if not episode or not guest:
            return {"message": "episode or guest not found"}, 404

        new_appearance = Appearance(rating=rating, episode_id=episode.id, guest_id=guest.id)
        db.session.add(new_appearance)
        db.session.commit()

        body = {
            'rating': new_appearance.rating,
            'guest': {
                'name': guest.name,
                'occupation': guest.occupation
            }
        }
        return body, 201

    return app

# only run the app directly if this file is executed
if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)



