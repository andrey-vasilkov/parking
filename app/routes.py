from flask_restx import Namespace, Api, Resource
from flask import abort, request
from config_scripts import create_path, validate_data_from_request
from scripts import (get_clients_list,
                     get_client_details,
                     create_new_client,
                     get_parkings_list,
                     create_new_parking,
                     get_parking_detail,
                     get_parking_client_list,
                     create_new_parking_client,
                     check_out_parking)
from ns_modelss import ns_register
import schema


api = Api()

NAMESPACES = {"clients": Namespace(name = "clients",
                                  path=create_path("clients"),
                                  description="Working with table clients"),
              "parkings": Namespace(name = "parkings",
                                    path=create_path("parkings"),
                                    description="Working with table parking"),
              "client_parking": Namespace(name="client_parkings",
                                           path=create_path("client_parkings"),
                                           description="Working with table client_parking")}

ns_clients = NAMESPACES["clients"]
ns_clients_models = ns_register(ns=ns_clients)
@ns_clients.route("")
class Clients(Resource):

    @ns_clients.doc(description = "Get clients list",
                    responses = {
                        200: ("list of clients", [ns_clients_models.get("client_short_details")])
                    })
    def get(self):
        clients = get_clients_list()
        response = [schema.ClientShortOut.model_validate(client).model_dump() for client in clients]
        return response

    @ns_clients.expect(ns_clients_models.get("post_create_new_client"))
    @ns_clients.doc(description = "Create a new client",
                    responses = {
                        201: ("Successfully creating a new client",
                              ns_clients_models.get("post_create_new_client_result")),
                        400: "No body"
                    })
    def post(self):
        new_client = request.get_json(silent=True)
        validated_data = validate_data_from_request(data=new_client,
                                                    schema_model=schema.ClientIn)
        b, result, code = create_new_client(new_client=validated_data)
        if b:
            response = schema.ClientDetailOut.model_validate(result).model_dump()
            return response, code
        abort(code, result)



@ns_clients.route("/<int(min=1):client_id>")
class ClientDetail(Resource):

    @ns_clients.doc(description = "Client's details",
                    responses={
                        200: ("Client's details", ns_clients_models.get("client_details")),
                        404: "No client with such id"
                    })
    def get(self, client_id:int):
        b, data, code = get_client_details(client_id=client_id)
        if b:
            response = schema.ClientDetailOut.model_validate(data).model_dump()
            return response, code
        abort(code, data)


ns_parkings = NAMESPACES["parkings"]
ns_parkings_models = ns_register(ns = ns_parkings)

@ns_parkings.route("")
class Parkings(Resource):

    @ns_parkings.doc(description = "List of parkings",
                     responses = {
                         200: ("List of parkings", ns_parkings_models.get("parking_short_details"))
                     })
    def get(self):
        parkings = get_parkings_list()
        response = [schema.ParkingShortOut.model_validate(parking).model_dump()
                    for parking in parkings]
        return response


    @ns_parkings.expect(ns_parkings_models.get("post_create_new_parking"))
    @ns_parkings.doc(description = "Create a new parking",
                     responses = {
                         201: ("Successfully creating a new parking", ns_parkings_models.get("parking_details")),
                         400: "No body"
                     })
    def post(self):
        data = request.get_json(silent=True)
        validated_data = validate_data_from_request(data=data,
                                                    schema_model=schema.ParkingIn)
        b, data, code= create_new_parking(data = validated_data)
        if b:
            response = schema.ParkingDetailOut.model_validate(data).model_dump()
            return response, code
        abort(code, data)

@ns_parkings.route("/<int(min=1):parking_id>")
class ParkingDetail(Resource):



    @ns_parkings.doc(description = "Get parking's detail by parking id",
                     responses = {
                         200: ("Detailts of parking", ns_parkings_models.get("parking_details")),
                         404: "No parking with such id"
                     })
    def get(self, parking_id:int):
        result = get_parking_detail(parking_id=parking_id)
        if result is not None:
            return schema.ParkingDetailOut.model_validate(result).model_dump()
        abort(404, f"No parking with id {parking_id}")

ns_client_parking = NAMESPACES["client_parking"]
ns_client_parking_models = ns_register(ns = ns_client_parking)

@ns_client_parking.route("")
class ClientParking(Resource):


    @ns_client_parking.doc(description = "List of parking_client",
                           responses = {
                               200: ("List of parking-client", [ns_client_parking_models.get("parking_client_details")])
                           })
    def get(self):
        result = get_parking_client_list()
        response = [schema.ParkingClientOut.model_validate(parking).model_dump(mode="json")
                    for parking in result]
        return response


    @ns_client_parking.expect(ns_client_parking_models.get("post_create_new_parking_client"))
    @ns_client_parking.doc(description= "Create a new client-parking",
                           responses = {
                               201: ("Successfully creating new client-parking",
                                     ns_client_parking_models.get("parking_client_details")),
                               404: "No such client or parking",
                               409: "Parking is closed"
                           })
    def post(self):
        data = request.get_json(silent=True)
        validated_data = validate_data_from_request(data=data,
                                                    schema_model=schema.ParkingClientIn)
        b, result, code = create_new_parking_client(data = validated_data)
        if b:
            return schema.ParkingClientOut.model_validate(result).model_dump(mode="json"), code
        abort(code, result)


    @ns_client_parking.expect(ns_client_parking_models.get("post_create_new_parking_client"))
    @ns_client_parking.doc(description= "Checkout client from parking",
                           responses = {
                               200: ("Successfully client left parking",
                                     ns_client_parking_models.get("parking_client_details")),
                               404: "Client is not on the parking",
                               409: "No credit card information"
                           })
    def delete(self):
        data = request.get_json(silent=True)
        validated_data = validate_data_from_request(data=data,
                                                    schema_model=schema.ParkingClientIn)
        b, result, code = check_out_parking(data = validated_data)
        if b:
            return schema.ParkingClientOut.model_validate(result).model_dump(mode="json"), code
        abort(code, result)


