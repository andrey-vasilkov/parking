from flask import Flask
from config_scripts import register_api, db
from routes import api, NAMESPACES
from factories import add_fake_data



def app_register(database_uri:str) -> Flask:

    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    api.init_app(app)
    register_api(api=api,
                 ns_dict=NAMESPACES)

    return app

def create_tables_if_not_exist_and_add_fake(app:Flask,
                                            add_fake:bool) -> None:
    with app.app_context():
        db.create_all()
        if add_fake:
            add_fake_data()

def app_register_and_create_tables(database_uri:str,
                                   add_fake:bool=True) -> Flask:
    app = app_register(database_uri=database_uri)
    create_tables_if_not_exist_and_add_fake(app=app,
                                            add_fake=add_fake)
    return app