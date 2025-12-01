# import models and database
from server.models import Episode, Guest, Appearance, db


# test creating models and their relationships
def test_models_and_relationships(app):
    e = Episode(date='1/1/20', number=1)
    g = Guest(name='Test Guest', occupation='tester')
    db.session.add_all([e, g])
    db.session.commit()  # save to database

    a = Appearance(rating=3, episode=e, guest=g)
    db.session.add(a)
    db.session.commit()

    # check if relationships work
    assert e.appearances[0] == a  # episode -> appearance
    assert g.appearances[0] == a  # guest -> appearance

# test rating validation
def test_rating_validation(app):
    e = Episode(date='1/1/20', number=1)
    g = Guest(name='Valid Guest', occupation='tester')
    db.session.add_all([e, g])
    db.session.commit()

    import pytest
    # rating must be between 1 and 5
    with pytest.raises(AssertionError):
        bad = Appearance(rating=6, episode=e, guest=g)
        db.session.add(bad)
        db.session.commit()

# test cascade delete: deleting episode should delete appearances
def test_cascade_delete(app):
    e = Episode(date='2/2/22', number=22)
    g = Guest(name='Cascade Guest', occupation='tester')
    a = Appearance(rating=2, episode=e, guest=g)
    db.session.add_all([e, g, a])
    db.session.commit()

    db.session.delete(e)  # delete episode
    db.session.commit()

    # appearance should also be deleted
    assert Appearance.query.filter_by(id=a.id).first() is None
