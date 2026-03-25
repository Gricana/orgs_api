import datetime as dt
import uuid

from pydantic import BaseModel, ConfigDict


class BuildingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    address: str
    latitude: float
    longitude: float


class ActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    depth: int
    parent_id: uuid.UUID | None


class OrganizationPhoneOut(BaseModel):
    phone: str


class OrganizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    phones: list[str]
    activities: list[ActivityOut]


class OrganizationListItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    phones: list[str]
    activities: list[ActivityOut]


class OrganizationsWithBuildingsOut(BaseModel):
    items: list[OrganizationListItemOut]
    buildings: list[BuildingOut]


class BuildingsListOut(BaseModel):
    items: list[BuildingOut]


class OrganizationsListOut(BaseModel):
    items: list[OrganizationOut]


class OrganizationDetailOut(BaseModel):
    data: OrganizationOut


class OrganizationsGeoListOut(BaseModel):
    items: list[OrganizationListItemOut]
    buildings: list[BuildingOut]


class OrganizationsListItemsOut(BaseModel):
    items: list[OrganizationListItemOut]


class ErrorOut(BaseModel):
    code: str
    message: str
    details: dict | None = None


class ErrorResponseOut(BaseModel):
    error: ErrorOut

