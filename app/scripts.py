from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from config_scripts import db
from models import Client, ClientParking, Parking


def get_clients_list() -> Sequence[Client]:
    q = select(Client)
    result = db.session.scalars(q).all()
    return result


def get_client_details(client_id: int) -> tuple[bool, Client | str, int]:
    q = select(Client).where(Client.id == client_id)
    client = db.session.scalars(q).one_or_none()
    if client is not None:
        return True, client, 200
    else:
        return False, f"no client with id {client_id}", 404


def create_new_client(new_client: dict[str, Any]) -> tuple[bool, Client | str, int]:
    try:
        client = Client(**new_client)
        db.session.add(client)
        db.session.commit()
        return True, client, 201
    except IntegrityError as err:
        db.session.rollback()
        return False, str(err.orig), 400
    except ValueError as err:
        db.session.rollback()
        return False, str(err), 400


def get_parkings_list() -> Sequence[Parking]:
    q = select(Parking)
    return db.session.scalars(q).all()


def create_new_parking(data: dict[str, Any]) -> tuple[bool, Parking | str, int]:
    count_available = data.get("count_available")
    if count_available is None:
        data["count_available"] = data["count_places"]
    if count_available > data["count_places"]:
        return False, "Count available can't be more than total places", 400
    new_parking = Parking(**data)
    db.session.add(new_parking)
    db.session.commit()
    return True, new_parking, 201


def get_parking_detail(parking_id: int) -> Parking | None:
    q = select(Parking).where(Parking.id == parking_id)
    result = db.session.scalars(q).one_or_none()
    return result


def get_parking_client_list():
    q = select(ClientParking)
    result = db.session.scalars(q).all()
    return result


def create_new_parking_client(
    data: dict[str, Any],
) -> tuple[bool, ClientParking | str, int]:
    client_id = data.get("client_id")
    client = db.session.get(Client, client_id)
    if client is None:
        return False, f"No client with id {client_id}", 404
    parking_id = data.get("parking_id")
    q = select(Parking).where(Parking.id == parking_id)
    result = db.session.scalars(q).one_or_none()
    if result is None:
        return False, f"No parking with id {parking_id}", 404
    available_places = result.count_available
    if not result.opened:
        return False, f"Parking with id {parking_id} is closed", 409
    if available_places == 0:
        return False, f"No available places on parking with id {parking_id}", 409
    new_client_parking = ClientParking(**data)
    db.session.add(new_client_parking)
    result.count_available = available_places - 1
    try:
        db.session.commit()
        return True, new_client_parking, 201
    except IntegrityError as err:
        db.session.rollback()
        error = str(err.orig)
        if "UNIQUE constraint failed" in error:
            error = (
                f"Client with id {client_id} is still on parking with id {parking_id}"
            )
        return False, error, 409


def check_out_parking(data: dict[str, Any]) -> tuple[bool, ClientParking | str, int]:
    client_id = data.get("client_id")
    parking_id = data.get("parking_id")
    q = (
        select(ClientParking)
        .where(ClientParking.parking_id == parking_id)
        .where(ClientParking.client_id == client_id)
        .where(ClientParking.time_out.is_(None))
    )
    result = db.session.scalars(q).one_or_none()
    if result is None:
        return (
            False,
            f"Client with id {client_id} is not on parking with id {parking_id}",
            404,
        )
    if result.client.credit_card is None:
        return (
            False,
            f"Client with id {client_id} doesn't fill out field credit card",
            409,
        )
    time_out = datetime.now(tz=UTC).replace(tzinfo=None)
    if time_out < result.time_in:
        return False, "Time out can't be less than time in", 409
    result.time_out = time_out
    result.parking.count_available += 1
    try:
        db.session.commit()
        return True, result, 200
    except IntegrityError as err:
        db.session.rollback()
        return False, str(err.orig), 409
