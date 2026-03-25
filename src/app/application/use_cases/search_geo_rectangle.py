from app.application.dtos import BuildingOut, OrganizationListItemOut
from app.application.ports import BuildingRepository, OrganizationRepository


class SearchOrganizationsByGeoRectangleUseCase:
    def __init__(self, building_repo: BuildingRepository, org_repo: OrganizationRepository):
        self._building_repo = building_repo
        self._org_repo = org_repo

    async def execute(
        self, min_lat: float, min_lon: float, max_lat: float, max_lon: float
    ) -> tuple[list[OrganizationListItemOut], list[BuildingOut]]:
        buildings = await self._building_repo.search_geo_rectangle(min_lat, min_lon, max_lat, max_lon)
        if not buildings:
            return [], []

        building_ids = [b.id for b in buildings]
        items = await self._org_repo.list_organization_list_items_by_building_ids(building_ids)
        return items, buildings

