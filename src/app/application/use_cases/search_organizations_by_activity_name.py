import uuid

from app.application.dtos import OrganizationOut
from app.application.ports import ActivityRepository, OrganizationRepository


class SearchOrganizationsByActivityNameUseCase:
    def __init__(self, activity_repo: ActivityRepository, org_repo: OrganizationRepository):
        self._activity_repo = activity_repo
        self._org_repo = org_repo

    async def execute(self, name: str) -> list[OrganizationOut]:
        activity_id = await self._activity_repo.get_activity_id_by_name(name)
        if activity_id is None:
            return []

        descendant_ids = await self._activity_repo.get_descendant_activity_ids(activity_id, max_depth=3)
        organization_ids = await self._org_repo.search_organization_ids_by_activity_ids(descendant_ids)
        if not organization_ids:
            return []

        return await self._org_repo.get_organization_outs_by_ids(organization_ids)

