import random
from datetime import UTC, datetime, timedelta

import factory
from config_scripts import db
from faker import Faker
from models import Client, ClientParking, Parking
from sqlalchemy import func, select

fake = Faker(locale="ru-RU")


LETTERS = "ABCEHKMNOPTXY"
CITY = 'Москва'
COUNT_PLACES = (100, 155, 241, 53, 123, 92, 200)
COUNT_CLIENTS = 20
COUNT_PARKINGS = 10
COUNT_CP = round(COUNT_PARKINGS * 0.8)
CLIENTS_IDS = list(range(1, COUNT_CLIENTS+1))
random.shuffle(CLIENTS_IDS)
PARKINGS_IDS = list(range(1, COUNT_PARKINGS+1))
random.shuffle(PARKINGS_IDS)

class ClientFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = Client
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "commit"

    name = factory.Faker("first_name", locale = "ru-RU")
    surname = factory.Faker("last_name", locale = "ru-RU")
    credit_card = factory.Maybe(decider=factory.Faker("boolean",
                                              chance_of_getting_true = 70),
                                yes_declaration = factory.Faker("numerify", text = "%"+"#"*15),
                                no_declaration = None)
    car_number = factory.Maybe(decider=factory.Faker("boolean",
                                                     chance_of_getting_true=80),
                               yes_declaration=factory.Faker("bothify", text = "?###??##", letters = LETTERS))

    class Params:
        no_name = factory.Trait(name = None)
        no_surname = factory.Trait(surname = None)
        bad_credit_card = factory.Trait(credit_card = factory.Maybe(factory.Faker("boolean",
                                                                    chance_of_getting_true = 70),
                                                      yes_declaration=factory.Faker("bothify",
                                                                                    text ="?#"*8,
                                                                                    letters = LETTERS ),
                                                      no_declaration="0"*16))



class ParkingFactory(factory.alchemy.SQLAlchemyModelFactory):

    class Meta:
        model = Parking
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "commit"

    address = factory.LazyFunction(lambda: f"г.{CITY}, {fake.street_address()}")
    opened = factory.Faker("boolean", chance_of_getting_true = 70)
    count_places = factory.LazyFunction(lambda: random.choice(COUNT_PLACES))
    count_available = factory.LazyAttribute(lambda x: round(x.count_places/2))

    class Params:
        no_address = factory.Trait(address = None)
        no_count_places = factory.Trait(count_places=None)
        bad_count_places = factory.Trait(count_places = 0)
        bad_count_available = factory.Trait(
            count_available = factory.LazyAttribute(
                lambda x: x.count_places + 1
            ))

class ClientParkingFactory(factory.alchemy.SQLAlchemyModelFactory):
    class Meta:
        model = ClientParking
        sqlalchemy_session = None
        sqlalchemy_session_persistence = "commit"

    client_id = factory.Sequence(lambda n: CLIENTS_IDS[n])
    parking_id = factory.Sequence(lambda n: PARKINGS_IDS[n])
    time_in = factory.LazyFunction(
        lambda: datetime.now(tz=UTC).replace(tzinfo=None)-timedelta(hours = random.choice(range(3,10))))
    time_out = factory.Maybe(
        factory.Faker("boolean",
                      chance_of_getting_true = 50),
        yes_declaration =factory.LazyAttribute(lambda x:
                                               x.time_in + timedelta(minutes=random.choice(range(30,120)))),
        no_declaration = None)

    class Params:
        no_time_out = factory.Trait(time_out = None)



def add_fake_data(min_value:int = 5,
                  count_clients:int=COUNT_CLIENTS,
                  count_parkings:int = COUNT_PARKINGS,
                  count_cp:int = COUNT_CP):
    q = select(func.count(Client.id))
    clients_in_db = db.session.scalar(q) or 0
    clients_added, parkings_added = False, False
    if clients_in_db < min_value:
        ClientFactory._meta.sqlalchemy_session = db.session # type: ignore[attr-defined]
        ClientFactory.create_batch(count_clients)
        clients_added = True
    q = select(func.count(Parking.id))
    parkings_in_db = db.session.scalar(q) or 0
    if parkings_in_db < min_value:
        ParkingFactory._meta.sqlalchemy_session = db.session # type: ignore[attr-defined]
        ParkingFactory.create_batch(count_parkings)
        parkings_added = True
    if all([clients_added,parkings_added]):
        ClientParkingFactory._meta.sqlalchemy_session = db.session # type: ignore[attr-defined]
        ClientParkingFactory.create_batch(count_cp)



