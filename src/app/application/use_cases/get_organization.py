import uuid

from app.application.dtos import OrganizationOut
from app.application.ports import OrganizationRepository
from app.domain.errors import not_found


class GetOrganizationUseCase:
    def __init__(self, org_repo: OrganizationRepository):
        self._org_repo = org_repo

    async def execute(self, organization_id: uuid.UUID) -> OrganizationOut:
        org = await self._org_repo.get_organization_by_id(organization_id)
        if org is None:
            raise not_found(f"Organization {organization_id} not found")
        return org

