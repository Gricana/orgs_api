from app.application.dtos import OrganizationListItemOut
from app.application.ports import OrganizationRepository


class SearchOrganizationsByNameUseCase:
    def __init__(self, org_repo: OrganizationRepository):
        self._org_repo = org_repo

    async def execute(self, name: str) -> list[OrganizationListItemOut]:
        return await self._org_repo.search_organization_list_items_by_name_substring(name)

