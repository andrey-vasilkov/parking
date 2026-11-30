from datetime import UTC, datetime, timedelta

from config_scripts import create_path

routes = [create_path("clients"),
          create_path("clients/1"),
          create_path("parkings"),
          create_path("parkings/1"),
          create_path("client_parkings")]

test_client={"name": "ijbhub",
             "surname": "jbohhbiu",
             "credit_card": "123456789",
             "car_number": "iub567ubh"}
test_client2={"name": "ijbhub2",
             "surname": "jbohhbiu2",
             "credit_card": "1234567892",
             "car_number": "iub567ubh2"}

client_defaults = {"credit_card":None,
                   "car_number": None}

test_parking = {"address": "onuyy7u,77.90,ef",
                "opened": True,
                "count_places":150,
                "count_available":75}
test_parking2 = {"address": "onuyy7u,77.90,ef2",
                "opened": True,
                "count_places":1502,
                "count_available":752}

test_time_out = datetime.now(tz=UTC).replace(tzinfo=None)
test_client_parking = {"time_in": test_time_out - timedelta(hours=2),
                       "time_out": test_time_out}

test_database_uri = "sqlite://"

wrong_credit_card = "1234A56"


params_for_client_factory = [({"no_name":True}, "name"),
                             ({"no_surname": True}, "surname"),
                             ({"bad_credit_card":True},"credit_card is not valid")]

params_for_parking_factory = [({"bad_count_places": True}, "count_places"),
                             ({"bad_count_available":True},  "count_available")]