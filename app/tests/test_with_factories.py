import pytest
import factory
from sqlalchemy import select, func
from config_scripts import create_path
import factories as f
import models
from tests.data_for_test import (params_for_client_factory,
                                 client_defaults,
                                 params_for_parking_factory)



@pytest.mark.factories
def test_factory_create_new_client(db, client):
    old_ids = db.session.scalars(select(models.Client.id)).all()
    assert old_ids
    test_client = factory.build(dict,
                               FACTORY_CLASS = f.ClientFactory)
    response = client.post(create_path("clients"),
                          json = test_client)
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
    for key in test_client:
        assert test_client[key] == new_client_in_db_dict[key]

@pytest.mark.parametrize("bad_param , err_msg", params_for_client_factory)
@pytest.mark.factories
def test_factory_create_client_with_bad_params(client, bad_param, err_msg):
    test_client = factory.build(dict,
                                FACTORY_CLASS = f.ClientFactory,
                                **bad_param)
    response = client.post(create_path("clients"),
                           json = test_client)
    assert response.status_code == 400
    assert err_msg in response.text


@pytest.mark.factories
def test_factory_create_client_without_optional_fields(client, db):
    test_client = factory.build(dict,
                                FACTORY_CLASS=f.ClientFactory)
    optional_fields = ["credit_card", "car_number"]
    for field in optional_fields:
        test_client.pop(field, None)
    response = client.post(create_path("clients"),
                           json = test_client)
    assert response.status_code == 201
    created_client = response.get_json(silent=True)
    assert created_client is not None
    client_id = created_client.get("id")
    assert client_id is not None
    created_client_in_db = db.session.get(models.Client, client_id)
    assert created_client_in_db is not None
    created_client_in_db_dict = created_client_in_db.to_json()
    for field in optional_fields:
        assert created_client[field] == client_defaults[field] == created_client_in_db_dict[field]


@pytest.mark.factories
def test_factory_create_client_with_extra_field(client, db):
    test_client = factory.build(dict,
                                FACTORY_CLASS=f.ClientFactory)
    extra_field = "extra_field"
    test_client[extra_field] = "jnbuhvtyfk"
    response = client.post(create_path("clients"),
                           json = test_client)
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


@pytest.mark.factories
def test_create_new_parking(client,db):
    old_ids = db.session.scalars(select(models.Parking.id)).all()
    assert old_ids
    test_parking = factory.build(dict,
                                FACTORY_CLASS=f.ParkingFactory)
    response = client.post(create_path("parkings"),
                           json = test_parking)
    assert response.status_code == 201
    created_parking_from_response = response.get_json(silent=True)
    assert created_parking_from_response is not None
    created_parking_id = created_parking_from_response.get("id")
    assert created_parking_id is not None
    assert created_parking_id not in old_ids
    created_parking_from_db = db.session.get(models.Parking, created_parking_id)
    assert created_parking_from_db is not None
    created_parking_from_db_dict = created_parking_from_db.to_json()
    for k in test_parking:
        assert test_parking[k] == created_parking_from_db_dict[k]
    for k in created_parking_from_response:
        assert created_parking_from_response[k] == created_parking_from_db_dict[k]

@pytest.mark.parametrize("field", [ "address", "count_places"])
@pytest.mark.factories
def test_factory_create_parking_without_needed_field(client, field):
    missing_field = field
    test_parking = factory.build(dict,
                                FACTORY_CLASS=f.ParkingFactory)
    test_parking.pop(missing_field,None)
    assert missing_field not in test_parking
    response = client.post(create_path("parkings"),
                           json=test_parking)
    assert response.status_code == 400
    assert "missing" in response.text and missing_field in response.text



@pytest.mark.factories
def test_factory_without_default_param(client, db):
    default = True
    checking_field = "opened"
    test_parking = factory.build(dict,
                                 FACTORY_CLASS=f.ParkingFactory)
    test_parking.pop(checking_field, None)
    response = client.post(create_path("parkings"),
                           json=test_parking)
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

@pytest.mark.factories
def test_factory_default_param(client,db):
    checking_field = "count_available"
    default = "count_places"
    test_parking = factory.build(dict,
                                 FACTORY_CLASS=f.ParkingFactory)
    test_parking.pop(checking_field, None)
    response = client.post(create_path("parkings"),
                           json = test_parking)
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


@pytest.mark.parametrize("bad_param, field", params_for_parking_factory)
@pytest.mark.factories
def test_factory_wrong_param(client, bad_param, field):
    checking_field = field
    test_parking = factory.build(dict,
                                 FACTORY_CLASS=f.ParkingFactory,
                                 **bad_param)
    response = client.post(create_path("parkings"),
                           json = test_parking)
    assert response.status_code == 400
    assert checking_field in response.text


@pytest.mark.factories
def test_factory_create_parking_with_extra_field(client, db):
    test_parking = factory.build(dict,
                                 FACTORY_CLASS=f.ParkingFactory)
    extra_field = "extra_field"
    test_parking[extra_field] = "jnbuhvtyfk"
    response = client.post(create_path("parkings"),
                           json = test_parking)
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

