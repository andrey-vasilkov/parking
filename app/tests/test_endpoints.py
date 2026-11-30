import pytest
from datetime import datetime, UTC, timedelta
from sqlalchemy import select, func
from config_scripts import create_path
from tests.data_for_test import (test_client2,
                                 test_parking2,
                                 wrong_credit_card,
                                 client_defaults,
                                 routes)
import models



#tests for status code in responses
@pytest.mark.parametrize("url", routes)
def test_all_get_return_status_code_200(client, url):
    code = client.get(url).status_code
    assert code ==200

#tests for route cl
# ients
@pytest.mark.route_clients
def test_clients_list(client,db):
    clients_in_db = db.session.scalars(select(models.Client)).all()
    response = client.get(create_path("clients"))
    assert response.status_code ==200
    clients_from_request = response.get_json()
    assert clients_from_request is not None
    assert len(clients_in_db) == len(clients_from_request)
    clients_from_request_tuple = [(c["id"],
                                   c["name"],
                                   c["surname"]) for c in clients_from_request]
    clients_in_db_tuple = [(c.id,
                            c.name,
                            c.surname) for c in clients_in_db]
    assert sorted(clients_from_request_tuple) == sorted(clients_in_db_tuple)

@pytest.mark.route_clients
def test_create_new_client(client,db):
    old_ids = db.session.scalars(select(models.Client.id)).all()
    assert old_ids
    response = client.post(create_path("clients"),
                           json = test_client2)
    assert response.status_code == 201
    new_client = response.get_json(silent=True)
    assert new_client is not None
    new_client_id = new_client.get("id")
    assert new_client_id is not None
    assert new_client_id not in old_ids
    q = select(models.Client).where(models.Client.id == new_client_id)
    new_client_in_db = db.session.scalars(q).one_or_none()
    assert new_client_in_db is not None
    new_client_in_db_dict = new_client_in_db.to_json()
    for key in new_client:
        assert new_client[key] == new_client_in_db_dict[key]
    for key in test_client2:
        assert test_client2[key] == new_client_in_db_dict[key]

@pytest.mark.route_clients
def test_create_client_with_wrong_data(client):
    test_client3 = test_client2.copy()
    test_client3["credit_card"] = wrong_credit_card
    response = client.post(create_path("clients"),
                           json = test_client3)
    assert response.status_code == 400
    assert "credit_card is not valid" in response.text

@pytest.mark.route_clients
def test_create_client_without_name(client):
    test_client3 = test_client2.copy()
    test_client3.pop("name", None)
    response = client.post(create_path("clients"),
                           json = test_client3)
    assert response.status_code == 400
    assert "missing" in response.text and "name" in response.text

@pytest.mark.route_clients
def test_create_client_without_surname(client):
    test_client3 = test_client2.copy()
    test_client3.pop("surname", None)
    response = client.post(create_path("clients"),
                           json = test_client3)
    assert response.status_code == 400
    assert "missing" in response.text and "surname" in response.text

@pytest.mark.route_clients
def test_create_client_without_optional_fields(client, db):
    test_client3 = test_client2.copy()
    optional_fields = ["credit_card", "car_number"]
    for f in optional_fields:
        test_client3.pop(f, None)
    response = client.post(create_path("clients"),
                           json = test_client3)
    assert response.status_code == 201
    created_client = response.get_json(silent=True)
    assert created_client is not None
    client_id = created_client.get("id")
    assert client_id is not None
    created_client_in_db = db.session.get(models.Client, client_id)
    assert created_client_in_db is not None
    created_client_in_db_dict = created_client_in_db.to_json()
    for f in optional_fields:
        assert created_client[f] == client_defaults[f] == created_client_in_db_dict[f]

@pytest.mark.route_clients
def test_create_client_with_extra_field(client, db):
    test_client3 = test_client2.copy()
    extra_field = "extra_field"
    test_client3[extra_field] = "jnbuhvtyfk"
    response = client.post(create_path("clients"),
                           json = test_client3)
    assert response.status_code == 201
    created_client = response.get_json(silent=True)
    assert created_client is not None
    assert extra_field not in created_client
    client_id = created_client.get("id")
    assert client_id is not None
    q = select(models.Client).where(models.Client.id == client_id)
    created_client_in_db = db.session.scalars(q).one_or_none()
    assert created_client_in_db is not None
    created_client_in_db_dict = created_client_in_db.to_json()
    assert extra_field not in created_client_in_db_dict

#tests for route clients/client_id

@pytest.mark.route_clients
def test_get_client_by_id(client, db):
    test_id = db.session.scalars(select(models.Client.id)).first()
    assert test_id is not None
    client_from_db = db.session.get(models.Client, test_id)
    assert client_from_db is not None
    client_from_db_dict = client_from_db.to_json()
    response = client.get(create_path(f"clients/{test_id}"))
    assert response.status_code == 200
    client_from_response = response.get_json(silent=True)
    assert client_from_response is not None
    for key in client_from_db_dict:
        assert client_from_db_dict[key] == client_from_response[key]

@pytest.mark.route_clients
def test_client_by_id_not_in_db(client,db):
    q = select(func.max(models.Client.id))
    last_id_in_db = db.session.scalar(q)
    assert last_id_in_db is not None
    id_not_in_db = last_id_in_db + 1
    response = client.get(create_path(f"clients/{id_not_in_db}"))
    assert response.status_code == 404
    assert  f"no client with id {id_not_in_db}".lower() in response.text.lower()

@pytest.mark.route_clients
def test_client_by_wrong_id(client):
    wrong_id = 0
    response = client.get(create_path(f"clients/{wrong_id}"))
    assert response.status_code == 404
    assert "not found".lower() in response.text.lower()

# tests for route parkings

@pytest.mark.route_parkings
def test_parking_list(client,db):
    q = select(models.Parking)
    parkings_from_db = db.session.scalars(q).all()
    assert parkings_from_db
    response = client.get(create_path("parkings"))
    assert response.status_code == 200
    parkings_from_request = response.get_json(silent=True)
    assert parkings_from_request is not None
    parkings_from_db_tuple = [(p.id,
                               p.address,
                               p.opened) for p in parkings_from_db]
    parkings_from_request_tuple = [(p["id"],
                                    p["address"],
                                    p["opened"]) for p in parkings_from_request]
    assert sorted(parkings_from_db_tuple) == sorted(parkings_from_request_tuple)
    assert set(len(p) for p in parkings_from_request) == set(len(p) for p in parkings_from_request_tuple)

@pytest.mark.route_parkings
def test_create_new_parking(client,db):
    old_ids = db.session.scalars(select(models.Parking.id)).all()
    assert old_ids
    response = client.post(create_path("parkings"),
                           json = test_parking2)
    assert response.status_code == 201
    created_parking_from_response = response.get_json(silent=True)
    assert created_parking_from_response is not None
    created_parking_id = created_parking_from_response.get("id")
    assert created_parking_id is not None
    assert created_parking_id not in old_ids
    created_parking_from_db = db.session.get(models.Parking, created_parking_id)
    assert created_parking_from_db is not None
    created_parking_from_db_dict = created_parking_from_db.to_json()
    for k in test_parking2:
        assert test_parking2[k] == created_parking_from_db_dict[k]
    for k in created_parking_from_response:
        assert created_parking_from_response[k] == created_parking_from_db_dict[k]

@pytest.mark.route_parkings
def test_create_parking_without_address(client):
    missing_field = "address"
    test_parking3 = test_parking2.copy()
    test_parking3.pop(missing_field,None)
    assert missing_field not in test_parking3
    response = client.post(create_path("parkings"),
                           json=test_parking3)
    assert response.status_code == 400
    assert "missing" in response.text and missing_field in response.text


@pytest.mark.route_parkings
def test_create_parking_without_count_places(client):
    missing_field = "count_places"
    test_parking3 = test_parking2.copy()
    test_parking3.pop(missing_field,None)
    assert missing_field not in test_parking3
    response = client.post(create_path("parkings"),
                           json=test_parking3)
    assert response.status_code == 400
    assert "missing" in response.text and missing_field in response.text

@pytest.mark.route_parkings
def test_default_opened(client, db):
    default = True
    checking_field = "opened"
    test_parking3 = test_parking2.copy()
    test_parking3.pop(checking_field, None)
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 201
    created_parking_from_response = response.get_json(silent=True)
    assert created_parking_from_response is not None
    parking_id = created_parking_from_response.get("id")
    assert parking_id is not None
    parking_status = created_parking_from_response.get(checking_field)
    assert parking_status is not None and parking_status == default
    created_parking_in_db = db.session.get(models.Parking, parking_id)
    assert created_parking_in_db is not None
    assert created_parking_in_db.opened is not None and created_parking_in_db.opened == default

@pytest.mark.route_parkings
def test_default_places_available(client,db):
    checking_field = "count_available"
    default = "count_places"
    test_parking3 = test_parking2.copy()
    test_parking3.pop(checking_field, None)
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 201
    created_parking_from_response = response.get_json(silent=True)
    assert created_parking_from_response is not None
    parking_id = created_parking_from_response.get("id")
    assert parking_id is not None
    available_places = created_parking_from_response.get(checking_field)
    total_places = created_parking_from_response.get(default)
    assert available_places is not None and available_places == total_places
    created_parking_in_db = db.session.get(models.Parking, parking_id)
    assert created_parking_in_db is not None
    assert created_parking_in_db.count_available == created_parking_in_db.count_places

@pytest.mark.route_parkings
def test_wrong_count_places(client):
    wrong_count_places = 0
    checking_field = "count_places"
    test_parking3 = test_parking2.copy()
    test_parking3[checking_field] = wrong_count_places
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 400
    assert checking_field in response.text

@pytest.mark.route_parkings
def test_wrong_count_available(client):
    wrong_count_available = -1
    checking_field = "count_available"
    test_parking3 = test_parking2.copy()
    test_parking3[checking_field] = wrong_count_available
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 400
    assert checking_field in response.text

@pytest.mark.route_parkings
def test_if_available_more_total_places(client):
    test_parking3 = test_parking2.copy()
    test_parking3["count_available"] = test_parking3["count_places"] + 1
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 400
    assert "Count available can't be more than total places" in response.text

@pytest.mark.route_parkings
def test_create_parking_with_extra_field(client, db):
    test_parking3 = test_parking2.copy()
    extra_field = "extra_field"
    test_parking3[extra_field] = "jnbuhvtyfk"
    response = client.post(create_path("parkings"),
                           json = test_parking3)
    assert response.status_code == 201
    created_parking = response.get_json(silent=True)
    assert created_parking is not None
    assert extra_field not in created_parking
    parking_id = created_parking.get("id")
    assert parking_id is not None
    q = select(models.Parking).where(models.Parking.id == parking_id)
    created_parking_in_db = db.session.scalars(q).one_or_none()
    assert created_parking_in_db is not None
    created_parking_in_db_dict = created_parking_in_db.to_json()
    assert extra_field not in created_parking_in_db_dict

# tests for route parkings/parking_id

@pytest.mark.route_parkings
def test_get_parking_by_id(db, client):
    test_parking = db.session.scalars(select(models.Parking)).first()
    assert test_parking is not None
    response = client.get(create_path(f"parkings/{test_parking.id}"))
    assert response.status_code == 200
    parking_from_response = response.get_json(silent=True)
    assert parking_from_response is not None
    test_parking_dict = test_parking.to_json()
    for key in test_parking_dict:
        assert test_parking_dict[key] == parking_from_response[key]

@pytest.mark.route_parkings
def test_get_parking_by_id_not_in_db(db, client):
    q = select(func.max(models.Parking.id))
    max_id = db.session.scalar(q)
    assert max_id is not None
    test_id = max_id + 1
    response = client.get(create_path(f"parkings/{test_id}"))
    assert response.status_code == 404
    assert f"No parking with id {test_id}" in response.text

@pytest.mark.route_parkings
def test_get_parking_by_wrong_id(client):
    wrong_id = 0
    response = client.get(create_path(f"parkings/{wrong_id}"))
    assert response.status_code == 404
    assert "not found".lower() in response.text.lower()

# tests for routes client_parking

@pytest.mark.route_client_parking
def test_client_parking_list(client,db):
    q = select(models.ClientParking)
    cp_from_db = db.session.scalars(q).all()
    assert cp_from_db
    response = client.get(create_path("client_parkings"))
    assert response.status_code == 200
    cp_from_request = response.get_json(silent=True)
    assert cp_from_request is not None
    cp_from_db_tuple = [(cp.id,
                         cp.parking_id,
                         cp.client_id,
                         cp.time_in.isoformat(),
                         cp.time_out.isoformat() if cp.time_out is not None else "0") for cp in cp_from_db]
    cp_from_request_tuple = [(cp["id"],
                              cp["parking_id"],
                              cp["client_id"],
                              cp["time_in"],
                              cp["time_out"] if cp["time_out"] is not None else "0") for cp in cp_from_request]
    assert sorted(cp_from_db_tuple) == sorted(cp_from_request_tuple)
    assert set(len(p) for p in cp_from_request) == set(len(p) for p in cp_from_request_tuple)

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_in_open_free_parking(client,db):
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking is not None
    before_available = parking.count_available
    assert before_available > 0 and parking.opened
    data ={'client_id': client_id,
            "parking_id": parking.id}
    response = client.post(create_path("client_parkings"),
                           json = data)
    assert response.status_code == 201
    new_pc_from_response = response.get_json(silent=True)
    assert new_pc_from_response is not None
    new_pc_from_db = db.session.get(models.ClientParking, new_pc_from_response["id"])
    assert new_pc_from_db is not None
    assert new_pc_from_response["time_in"] is not None
    assert new_pc_from_response["time_in"] == new_pc_from_db.time_in.isoformat()
    assert new_pc_from_response["time_out"] is None
    assert new_pc_from_db.time_out is None
    q = select(models.Parking.count_available).where(models.Parking.id == parking.id)
    after_available = db.session.scalar(q)
    assert before_available - after_available == 1


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_closed_parking(client, db):
    before_ids_count = db.session.scalar(select(func.count(models.ClientParking.id)))
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking is not None
    before_available = parking.count_available
    parking.opened = False
    db.session.commit()
    data = {'client_id': client_id,
            "parking_id": parking.id}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 409
    assert f"Parking with id {parking.id} is closed" in response.text
    q = select(models.Parking.count_available).where(models.Parking.id == parking.id)
    after_available = db.session.scalar(q)
    assert before_available == after_available
    after_ids_count = db.session.scalar(select(func.count(models.ClientParking.id)))
    assert before_ids_count == after_ids_count


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_busy_parking(client, db):
    before_ids_count = db.session.scalar(select(func.count(models.ClientParking.id)))
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking is not None
    parking.count_available = 0
    db.session.commit()
    data = {'client_id': client_id,
            "parking_id": parking.id}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 409
    assert f"No available places on parking with id {parking.id}" in response.text
    q = select(models.Parking.count_available).where(models.Parking.id == parking.id)
    after_available = db.session.scalar(q)
    assert after_available == 0
    after_ids_count = db.session.scalar(select(func.count(models.ClientParking.id)))
    assert before_ids_count == after_ids_count

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_no_client_id_in_db(db, client):
    q = select(func.max(models.Client.id))
    last_id = db.session.scalar(q)
    assert last_id is not None
    wrong_id = last_id + 1
    q1 = select(models.Parking.id)
    parking_id = db.session.scalars(q1).first()
    data = {'client_id': wrong_id,
            "parking_id": parking_id}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 404
    assert f"No client with id {wrong_id}" in response.text

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_no_parking_id_in_db(db, client):
    q = select(func.max(models.Parking.id))
    last_id = db.session.scalar(q)
    assert last_id is not None
    wrong_id = last_id + 1
    q1 = select(models.Client.id)
    client_id = db.session.scalars(q1).first()
    data = {'client_id': client_id,
            "parking_id": wrong_id}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 404
    assert f"No parking with id {wrong_id}" in response.text

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_without_client_id(client, db):
    q = select(models.Parking.id)
    parking_id = db.session.scalars(q).first()
    response = client.post(create_path("client_parkings"),
                           json = {"parking_id":parking_id})
    assert response.status_code == 400
    assert "missing" in response.text and "client_id" in response.text

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_without_parking_id(client, db):
    q = select(models.Client.id)
    client_id = db.session.scalars(q).first()
    response = client.post(create_path("client_parkings"),
                           json = {"client_id":client_id})
    assert response.status_code == 400
    assert "missing" in response.text and "parking_id" in response.text

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_with_time_in(client, db):
    delta = timedelta(hours=2)
    test_time_in = datetime.now(tz=UTC).replace(tzinfo=None) - delta
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking is not None
    data = {'client_id': client_id,
            "parking_id": parking.id,
            "time_in":test_time_in.isoformat()}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 201
    cp_from_response = response.get_json(silent=True)
    assert cp_from_response is not None
    q = select(models.ClientParking.time_in).where(models.ClientParking.id == cp_from_response["id"])
    time_in_from_db = db.session.scalar(q)
    diff_time = time_in_from_db - test_time_in
    assert abs(diff_time -  delta) < timedelta(seconds=1)
    time_in_from_response = datetime.fromisoformat(cp_from_response["time_in"])
    diff_time_1 = time_in_from_response - test_time_in
    assert abs(diff_time_1 - delta) < timedelta(seconds=1)

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkin_with_time_out(client, db):
    test_time_out = datetime.now(tz=UTC).replace(tzinfo=None)
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking is not None
    data = {'client_id': client_id,
            "parking_id": parking.id,
            "time_out":test_time_out.isoformat()}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 201
    cp_from_response = response.get_json(silent=True)
    assert cp_from_response is not None
    q = select(models.ClientParking.time_out).where(models.ClientParking.id == cp_from_response["id"])
    time_out_from_db = db.session.scalar(q)
    assert time_out_from_db is None
    assert cp_from_response["time_out"] is None

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_repeat_checkin_with_time_out_none(client, db):
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking = db.session.scalars(select(models.Parking)).first()
    assert parking.id is not None
    available_before_request = parking.count_available
    count_id_before_request = db.session.scalar(select(func.count(models.ClientParking.id)))
    data = {'client_id': client_id,
            "parking_id": parking.id}
    response = client.post(create_path("client_parkings"),
                           json=data)
    assert response.status_code == 201
    cp_from_response = response.get_json(silent=True)
    assert cp_from_response is not None
    q = select(models.ClientParking.time_out).where(models.ClientParking.id == cp_from_response["id"])
    time_out_from_db = db.session.scalar(q)
    assert time_out_from_db is None
    assert cp_from_response["time_out"] is None
    available_after_response = parking.count_available
    assert available_before_request - available_after_response == 1
    count_id_after_response = db.session.scalar(select(func.count(models.ClientParking.id)))
    assert count_id_after_response - count_id_before_request == 1
    response_repeat = client.post(create_path("client_parkings"),
                           json=data)
    assert response_repeat.status_code == 409
    assert f"Client with id {client_id} is still on parking with id {parking.id}" in response_repeat.text
    available_after_response1 = parking.count_available
    assert available_after_response1 - available_after_response == 0
    count_id_after_response1 = db.session.scalar(select(func.count(models.ClientParking.id)))
    assert count_id_after_response1 - count_id_after_response == 0


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_successful_checkout(client,db):
    cl = db.session.scalars(select(models.Client)).first()
    assert cl is not None
    parking_id = db.session.scalars(select(models.Parking.id)).first()
    assert parking_id is not None
    data = {"client_id":cl.id,
            "parking_id":parking_id}
    response = client.post(create_path("client_parkings"),
                           json = data)
    assert response.status_code == 201
    created_cp = response.get_json(silent=True)
    assert created_cp is not None
    assert created_cp["time_out"] is None
    cp_from_db_before_checkout = db.session.get(models.ClientParking, created_cp["id"])
    assert cp_from_db_before_checkout is not None
    assert cp_from_db_before_checkout.time_out is None
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_before_checkout = db.session.scalar(q)
    test_time_out = datetime.now(tz=UTC).replace(tzinfo=None)
    assert available_before_checkout is not None
    response_1 = client.delete(create_path("client_parkings"),
                               json = data)
    assert response_1.status_code == 200
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_after_checkout = db.session.scalar(q)
    assert available_after_checkout - available_before_checkout == 1
    deleted_cp = response_1.get_json(silent = True)
    assert deleted_cp is not None
    assert created_cp['id'] == deleted_cp["id"]
    assert created_cp['time_in'] == deleted_cp["time_in"]
    assert deleted_cp["time_out"] is not None
    checkout_time = datetime.fromisoformat(deleted_cp["time_out"])
    assert abs(checkout_time - test_time_out) < timedelta(seconds=1)
    q = select(models.ClientParking).where(models.ClientParking.id == created_cp["id"])
    cp_from_db_after_checkout = db.session.scalar(q)
    assert cp_from_db_after_checkout is not None
    assert cp_from_db_after_checkout.id == created_cp["id"]
    assert cp_from_db_after_checkout.time_in.isoformat() == created_cp["time_in"]
    assert cp_from_db_after_checkout.time_out == checkout_time

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkout_without_client_id(client, db):
    q = select(models.Parking.id)
    parking_id = db.session.scalars(q).first()
    response = client.delete(create_path("client_parkings"),
                           json = {"parking_id":parking_id})
    assert response.status_code == 400
    assert "missing" in response.text and "client_id" in response.text

@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkout_without_parking_id(client, db):
    q = select(models.Client.id)
    client_id = db.session.scalars(q).first()
    response = client.delete(create_path("client_parkings"),
                           json = {"client_id":client_id})
    assert response.status_code == 400
    assert "missing" in response.text and "parking_id" in response.text


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkout_if_client_not_in_parking(client, db):
    q = select(models.ClientParking)
    pc = db.session.scalars(q).first()
    assert pc is not None
    assert pc.time_out is not None
    data = {"client_id": pc.client_id,
            "parking_id": pc.parking_id}
    response = client.delete(create_path("client_parkings"),
                             json = data)
    assert response.status_code == 404
    assert f"Client with id {pc.client_id} is not on parking with id {pc.parking_id}" in response.text


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_if_time_out_less_than_time_in(client, db):
    time_in = datetime.now(tz = UTC).replace(tzinfo = None) + timedelta(hours=1)
    client_id = db.session.scalars(select(models.Client.id)).first()
    assert client_id is not None
    parking_id = db.session.scalars(select(models.Parking.id)).first()
    assert parking_id is not None
    data = {"client_id": client_id,
            "parking_id": parking_id}
    response = client.post(create_path("client_parkings"),
                             json = data)
    assert response.status_code == 201
    created_pc = response.get_json(silent=True)
    assert created_pc is not None
    created_pc_in_db = db.session.get(models.ClientParking, created_pc["id"] )
    assert created_pc_in_db is not None
    created_pc_in_db.time_in = time_in
    db.session.commit()
    q = select(models.ClientParking.time_in).where(models.ClientParking.id == created_pc["id"])
    created_pc_in_db_new_time_in = db.session.scalar(q)
    assert created_pc_in_db_new_time_in == time_in
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_before = db.session.scalar(q)
    assert available_before is not None
    response_checkout = client.delete(create_path("client_parkings"),
                              json = data)
    assert response_checkout.status_code == 409
    assert "Time out can't be less than time in" in response_checkout.text
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_after = db.session.scalar(q)
    assert available_after == available_before
    q = select(models.ClientParking.time_out).where(models.ClientParking.id == created_pc["id"])
    time_out = db.session.scalar(q)
    assert time_out is None


@pytest.mark.route_client_parking
@pytest.mark.parking
def test_checkout_if_credit_card_is_none(client, db):
    client_in_db = db.session.scalars(select(models.Client)).first()
    assert client_in_db is not None
    parking_id = db.session.scalars(select(models.Parking.id)).first()
    assert parking_id is not None
    data = {"client_id": client_in_db.id,
            "parking_id": parking_id}
    response = client.post(create_path("client_parkings"),
                             json = data)
    assert response.status_code == 201
    created_pc = response.get_json(silent=True)
    assert created_pc is not None
    client_in_db.credit_card = None
    db.session.commit()
    q = select(models.Client.credit_card).where(models.Client.id == client_in_db.id)
    credit_card = db.session.scalar(q)
    assert credit_card is None
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_before = db.session.scalar(q)
    assert available_before is not None
    response = client.delete(create_path("client_parkings"),
                             json = data)
    assert response.status_code == 409
    assert f"Client with id {client_in_db.id} doesn't fill out field credit card" in response.text
    q = select(models.Parking.count_available).where(models.Parking.id == parking_id)
    available_after = db.session.scalar(q)
    assert available_after == available_before
    q = select(models.ClientParking.time_out).where(models.ClientParking.id == created_pc["id"])
    time_out = db.session.scalar(q)
    assert time_out is None








