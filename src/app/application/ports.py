from __future__ import annotations

import abc
import uuid

from app.application.dtos import BuildingOut, OrganizationListItemOut, OrganizationOut


class BuildingRepository(abc.ABC):
    @abc.abstractmethod
    async def list_buildings(self) -> list[BuildingOut]: ...

    @abc.abstractmethod
    async def get_building(self, building_id: uuid.UUID) -> BuildingOut | None: ...

    @abc.abstractmethod
    async def search_geo_radius(
        self, latitude: float, longitude: float, radius_m: float
    ) -> list[BuildingOut]: ...

    @abc.abstractmethod
    async def search_geo_rectangle(
        self, min_lat: float, min_lon: float, max_lat: float, max_lon: float
    ) -> list[BuildingOut]: ...


class ActivityRepository(abc.ABC):
    @abc.abstractmethod
    async def get_activity_id_by_name(self, name: str) -> uuid.UUID | None: ...

    @abc.abstractmethod
    async def get_descendant_activity_ids(self, ancestor_id: uuid.UUID, max_depth: int = 3) -> list[uuid.UUID]: ...


class OrganizationRepository(abc.ABC):
    @abc.abstractmethod
    async def list_organizations_by_building_id(
        self, building_id: uuid.UUID
    ) -> list[OrganizationOut]: ...

    @abc.abstractmethod
    async def get_organization_by_id(self, organization_id: uuid.UUID) -> OrganizationOut | None: ...

    @abc.abstractmethod
    async def search_organization_ids_by_activity_ids(
        self, activity_ids: list[uuid.UUID]
    ) -> list[uuid.UUID]: ...

    @abc.abstractmethod
    async def get_organization_outs_by_ids(
        self, organization_ids: list[uuid.UUID]
    ) -> list[OrganizationOut]: ...

    @abc.abstractmethod
    async def search_organization_list_items_by_name_substring(self, name: str) -> list[OrganizationListItemOut]: ...

    @abc.abstractmethod
    async def list_organization_list_items_by_building_ids(
        self, building_ids: list[uuid.UUID]
    ) -> list[OrganizationListItemOut]: ...

