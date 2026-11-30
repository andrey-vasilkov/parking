from sqlalchemy.orm import mapped_column, Mapped, validates, relationship
from sqlalchemy.ext.associationproxy import association_proxy, AssociationProxy
from sqlalchemy import VARCHAR, Boolean, CheckConstraint, ForeignKey, Index, text
from datetime import  datetime, UTC
from config_scripts import SomeMethods
from typing import Any



class Client(SomeMethods):
    __tablename__ = "client"

    id: Mapped[int] = mapped_column(primary_key=True,
                                    autoincrement=True)
    name: Mapped[str] = mapped_column(VARCHAR(50),
                                      nullable=False)
    surname: Mapped[str] = mapped_column(VARCHAR(50),
                                         nullable=False)
    credit_card: Mapped[str|None] = mapped_column(VARCHAR(50))
    car_number: Mapped[str|None] = mapped_column(VARCHAR(10))
    client_parkings: Mapped[list["ClientParking"]] = relationship("ClientParking",
                                                              back_populates="client",
                                                              lazy="select",
                                                              cascade="all, delete-orphan")
    parkings: AssociationProxy[Any] = association_proxy("client_parkings","parking")

    @validates("credit_card")
    def check_credit_card(self, k, v):
        if v is None:
            return v
        if set(v) == set("0") or not v.isdigit():
            raise ValueError(f"{k} is not valid")
        return v

class Parking(SomeMethods):
    __tablename__ = "parking"
    __table_args__ = (CheckConstraint("count_places >= count_available", name = "ck_places_values"),)

    id: Mapped[int] = mapped_column(primary_key=True,
                                   autoincrement=True)
    address: Mapped[str] = mapped_column(VARCHAR(100),
                                         nullable=False)
    opened: Mapped[bool] = mapped_column(Boolean,
                                         default=True,
                                         server_default=text("1"))
    count_places: Mapped[int] = mapped_column(nullable=False)
    count_available: Mapped[int] = mapped_column(nullable=False)
    parking_clients: Mapped[list["ClientParking"]] = relationship("ClientParking",
                                                                  back_populates="parking",
                                                                  lazy="select",
                                                                  cascade="all, delete-orphan")
    clients: AssociationProxy[Any] = association_proxy("parking_clients", "client")

    @validates("count_places", "count_available")
    def check_places_is_not_negative(self, k, v):
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise ValueError(f"{k} is not valid")
        return v

class ClientParking(SomeMethods):
    __tablename__ = "client_parking"
    __table_args__ = (Index("ix_client_parking",
                            "client_id", "parking_id",
                            unique=True,
                            sqlite_where = text("time_out is Null")),)

    id: Mapped[int] = mapped_column(primary_key=True,
                                    autoincrement=True)
    client_id: Mapped[int] = mapped_column(ForeignKey(column="client.id",
                                                    ondelete="CASCADE"),
                                         nullable=False)
    parking_id: Mapped[int] = mapped_column(ForeignKey(column="parking.id",
                                                       ondelete="CASCADE"),
                                            nullable=False)
    time_in: Mapped[datetime] = mapped_column(nullable=False,
                                              default=lambda: datetime.now(tz = UTC).replace(tzinfo=None),
                                              server_default=text("CURRENT_TIMESTAMP"))
    time_out: Mapped[datetime|None] = mapped_column(nullable=True)
    client: Mapped["Client"] = relationship("Client",
                                            back_populates="client_parkings",
                                            lazy="joined",
                                            cascade="save-update")
    parking: Mapped["Parking"] = relationship("Parking",
                                              back_populates="parking_clients",
                                              lazy="joined",
                                              cascade="save-update")









