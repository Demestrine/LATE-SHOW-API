# import app and models
from server.app import create_app
from .models import db, Episode, Guest, Appearance


app = create_app()  # create app instance

# use app context to interact with database
with app.app_context():
    # drop all tables and recreate for a fresh start
    db.drop_all()
    db.create_all()

    # create sample episodes
    e1 = Episode(date='1/11/99', number=1)
    e2 = Episode(date='1/12/99', number=2)

    # create sample guests
    g1 = Guest(name='Michael J. Fox', occupation='actor')
    g2 = Guest(name='Sandra Bernhard', occupation='comedian')
    g3 = Guest(name='Tracey Ullman', occupation='television actress')

    # add episodes and guests to session
    db.session.add_all([e1, e2, g1, g2, g3])
    db.session.commit()

    # create sample appearances
    a1 = Appearance(rating=4, episode=e1, guest=g1)
    a2 = Appearance(rating=5, episode=e2, guest=g3)

    db.session.add_all([a1, a2])
    db.session.commit()

    print('seeded database with sample episodes, guests and appearances')
