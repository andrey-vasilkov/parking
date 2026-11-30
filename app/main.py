from config_constants import DB_FOR_FLASK, DEBUG, PORT

from app import app_register_and_create_tables

application = app_register_and_create_tables(database_uri=DB_FOR_FLASK)

if __name__ == "__main__":
    application.run(debug=DEBUG,
                    port=PORT)