import pytest
from app import  app_register_and_create_tables
from config_scripts import db as real_db
from models import Client, Parking, ClientParking
from tests.data_for_test import (test_client,
                                 test_parking,
                                 test_time_out,
                                 test_client_parking,
                                 test_database_uri)


@pytest.fixture()
def app():
    app = app_register_and_create_tables(database_uri = test_database_uri,
                                         add_fake = False)
    with app.app_context():
        t_client = Client(**test_client)
        real_db.session.add(t_client)
        parking = Parking(**test_parking)
        real_db.session.add(parking)
        real_db.session.commit()
        real_db.session.add(ClientParking(client_id = t_client.id,
                                     parking_id = parking.id,
                                     **test_client_parking))
        real_db.session.commit()
        yield app
        real_db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def db(app):
    with app.app_context():
        yield real_db

@pytest.fixture()
def clean_db(app, db):
    db.drop_all()
    db.create_all()
    return db


