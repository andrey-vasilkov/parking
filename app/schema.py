from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ClientBase(BaseModel):
    name:str = Field(description="Client's name",
                     examples=["bob", "sam"],
                     min_length=1,
                     max_length=50)
    surname:str = Field(description="Client's surname",
                        examples=["smith", "jones"],
                        min_length=1,
                        max_length=50)

class ClientIn(ClientBase):
    credit_card:str|None = Field(description="Client's credit card",
                                 examples=["123456789"],
                                 min_length=1,
                                 max_length=50,
                                 default=None)
    car_number:str|None = Field(description="Client's car number",
                                 examples=["A777AA"],
                                 min_length=1,
                                 max_length=10,
                                default=None)
class ClientShortOut(ClientBase):
    id:int=Field(description="Client's id from table clients",
                 ge=1,
                 examples=[1,5,25])
    model_config = ConfigDict(from_attributes=True)


class ClientDetailOut(ClientIn):
    id:int=Field(description="Client's id from table clients",
                 ge=1,
                 examples=[1,5,25])

    model_config = ConfigDict(from_attributes=True)


class ParkingBase(BaseModel):
    address:str=Field(description = "Parking's address",
                      examples=["Saransk, ul.lenina, d.1"],
                      min_length=1,
                      max_length=100)
    opened:bool=Field(description="Parking's status",
                      examples=[True, False],
                      default=True)

class ParkingIn(ParkingBase):

    count_places:int = Field(description = "Total places on the parking",
                             examples=[100, 321],
                             ge=1)
    count_available:int|None = Field(description = "Total available places on the parking",
                                     examples=[10, 21],
                                     ge=0,
                                     default=None)

    @model_validator(mode = 'after')
    def check_places(self):
        if self.count_available is None:
            self.count_available = self.count_places
            return self
        if self.count_available > self.count_places:
            raise ValueError(f"Count available can't be more than total places")
        return self

class ParkingShortOut(ParkingBase):
    id: int = Field(description="Parking's id from table parking",
                    examples=[1,7],
                    ge=1)

    model_config = ConfigDict(from_attributes=True)


class ParkingDetailOut(ParkingIn):
    id: int = Field(description="Parking's id from table parking",
                    examples=[1,7],
                    ge=1)

    count_available:int = Field(description = "Total available places on the parking",
                                     examples=[10, 21],
                                     ge=0)

    model_config = ConfigDict(from_attributes=True)

class ParkingClientIn(BaseModel):
    client_id: int = Field(description="Client's id",
                             examples=[2,6],
                             ge=1)
    parking_id: int = Field(description="Parking's id",
                             examples=[2,6],
                             ge=1)

class ParkingClientOut(ParkingClientIn):
    id: int = Field(description="id from table client_parking",
                    examples=[1,7],
                    ge=1)
    time_in: datetime = Field(description='Start time of parking')
    time_out:datetime|None = Field(description="End time of parking."
                                               "If none client is still on the parking",
                                   default=None)

    model_config = ConfigDict(from_attributes=True)
