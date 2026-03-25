import uuid

from app.application.dtos import OrganizationOut
from app.application.ports import OrganizationRepository


class ListOrganizationsByBuildingUseCase:
    def __init__(self, org_repo: OrganizationRepository):
        self._org_repo = org_repo

    async def execute(self, building_id: uuid.UUID) -> list[OrganizationOut]:
        return await self._org_repo.list_organizations_by_building_id(building_id)

