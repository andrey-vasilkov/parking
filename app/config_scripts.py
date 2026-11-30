from datetime import date, datetime
from typing import Any

from config_constants import BASE_URL
from flask import abort
from flask_restx import Api, Namespace
from flask_sqlalchemy import SQLAlchemy
from pydantic import BaseModel, ValidationError

db = SQLAlchemy()

class SomeMethods(db.Model): # type: ignore[name-defined]
    __abstract__ = True

    def to_json(self) -> dict[str, Any]:
        result = {}
        for c in self.__table__.columns:
            value = getattr(self, c.name)
            if isinstance(value, (date, datetime)):
                value = value.isoformat()
            result[c.name] = value
        return result

def create_path(resource:str,
                base_url:str|None = None) -> str:
    if base_url is None:
        base_url = BASE_URL.strip()
    if not base_url.startswith("/"):
        base_url = f"/{base_url}"
    if not base_url.endswith("/"):
        base_url = f"{base_url}/"
    resource = resource.strip().strip("/")
    return base_url+resource

def register_api(api:Api,
                 ns_dict:dict[str, Namespace]) -> None:
    for ns in ns_dict.values():
     api.add_namespace(ns=ns)

def validate_data_from_request(data:dict[str, Any]|None,
                               schema_model:type[BaseModel]) -> dict[str, Any]:
    if data is None:
        abort(400, "No body")
    try:
        validated = schema_model.model_validate(data)
        return validated.model_dump(exclude_none=True)
    except ValidationError as err:
        abort(400, str(err.errors()))

