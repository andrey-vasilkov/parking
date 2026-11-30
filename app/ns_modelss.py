from flask_restx import Namespace, fields


def ns_register(ns: Namespace) -> dict[str, Namespace]:

    models = {}

    models["client_details"] = ns.model(
        "ClientDetails",
        {
            "id": fields.Integer(example=1),
            "name": fields.String,
            "surname": fields.String,
            "credit_card": fields.String,
            "car_number": fields.String,
        },
    )
    models["post_create_new_client"] = ns.model(
        "CreateNewClientData",
        {
            "name": fields.String(required=True, example="bob"),
            "surname": fields.String(required=True, example="bobov"),
            "credit_card": fields.String(example="12345678"),
            "car_number": fields.String(example="A777BC"),
        },
    )
    models["post_create_new_client_result"] = ns.model(
        "CreateNewClientDataResult",
        {
            "id": fields.Integer(example=2),
            "name": fields.String(example="bob"),
            "surname": fields.String(example="bobov"),
            "credit_card": fields.String(example="12345678"),
            "car_number": fields.String(example="A777BC"),
        },
    )
    models["client_short_details"] = ns.model(
        "ClientShortDetails",
        {
            "id": fields.Integer(example=1),
            "name": fields.String,
            "surname": fields.String,
        },
    )
    models["parking_short_details"] = ns.model(
        "ParkingShortDetails",
        {
            "id": fields.Integer(example=1),
            "address": fields.String,
            "opened": fields.Boolean,
        },
    )

    models["parking_details"] = ns.model(
        "ParkingDetails",
        {
            "id": fields.Integer(example=1),
            "address": fields.String,
            "opened": fields.Boolean,
            "count_places": fields.Integer(example=100),
            "count_available": fields.Integer(example=50),
        },
    )

    models["post_create_new_parking"] = ns.model(
        "PostCreateNewParking",
        {
            "address": fields.String(example="Tula, ul.Lesnaya, d.78"),
            "opened": fields.Boolean(example="not required, default True"),
            "count_places": fields.Integer(example=100),
            "count_available": fields.Integer(
                example="not required, default = count_places"
            ),
        },
    )

    models["post_create_new_parking_client"] = ns.model(
        "PostCreateNewParkingClient",
        {
            "client_id": fields.Integer(example=2),
            "parking_id": fields.Integer(example=3),
        },
    )

    models["parking_client_details"] = ns.model(
        "ParkingClientDetails",
        {
            "id": fields.Integer(example=1),
            "parking_id": fields.Integer(example=4),
            "client_id": fields.Integer(example=7),
            "time_in": fields.DateTime,
            "time_out": fields.DateTime,
        },
    )

    return models
