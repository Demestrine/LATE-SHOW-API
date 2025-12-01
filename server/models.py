# import necessary modules for database
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates

db = SQLAlchemy()  # initialize SQLAlchemy

# Episode model
class Episode(db.Model):
    __tablename__ = 'episodes'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)  # episode date
    number = db.Column(db.Integer, nullable=False)  # episode number

    # relationship: an episode has many appearances
    appearances = db.relationship('Appearance', back_populates='episode', cascade='all, delete-orphan')

    # convert model to dictionary for JSON responses
    def to_dict(self, all_relationships=False):
        data = {'id': self.id, 'date': self.date, 'number': self.number}
        if all_relationships:
            data['appearances'] = [a.to_dict() for a in self.appearances]  # include appearances
        return data

# Guest model
class Guest(db.Model):
    __tablename__ = 'guests'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)

    # relationship: a guest has many appearances
    appearances = db.relationship('Appearance', back_populates='guest', cascade='all, delete-orphan')

    def to_dict(self, all_relationships=False):
        data = {'id': self.id, 'name': self.name, 'occupation': self.occupation}
        if all_relationships:
            data['appearances'] = [a.to_dict() for a in self.appearances]
        return data

# Appearance model (join table)
class Appearance(db.Model):
    __tablename__ = 'appearances'

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)

    episode_id = db.Column(db.Integer, db.ForeignKey('episodes.id'), nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey('guests.id'), nullable=False)

    # define relationships to Episode and Guest
    episode = db.relationship('Episode', back_populates='appearances')
    guest = db.relationship('Guest', back_populates='appearances')

    # validate rating is 1-5
    @validates('rating')
    def validate_rating(self, key, value):
        if value is None:
            raise AssertionError('rating must be set')
        if not isinstance(value, int):
            raise AssertionError('rating must be an integer')
        if not 1 <= value <= 5:
            raise AssertionError('rating must be between 1 and 5')
        return value

    # convert model to dictionary for JSON responses
    def to_dict(self, all_relationships=False):
        data = {'id': self.id, 'rating': self.rating, 'episode_id': self.episode_id, 'guest_id': self.guest_id}
        if all_relationships:
            data['episode'] = {'id': self.episode.id, 'date': self.episode.date, 'number': self.episode.number}
            data['guest'] = {'id': self.guest.id, 'name': self.guest.name, 'occupation': self.guest.occupation}
        return data
