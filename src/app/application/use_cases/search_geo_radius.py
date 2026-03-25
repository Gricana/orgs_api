from app.application.dtos import BuildingOut, OrganizationListItemOut
from app.application.ports import BuildingRepository, OrganizationRepository


class SearchOrganizationsByGeoRadiusUseCase:
    def __init__(self, building_repo: BuildingRepository, org_repo: OrganizationRepository):
        self._building_repo = building_repo
        self._org_repo = org_repo

    async def execute(
        self, latitude: float, longitude: float, radius_m: float
    ) -> tuple[list[OrganizationListItemOut], list[BuildingOut]]:
        buildings = await self._building_repo.search_geo_radius(latitude, longitude, radius_m)
        if not buildings:
            return [], []

        building_ids = [b.id for b in buildings]
        items = await self._org_repo.list_organization_list_items_by_building_ids(building_ids)
        return items, buildings

