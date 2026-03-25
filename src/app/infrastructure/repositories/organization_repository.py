import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dtos import ActivityOut, OrganizationListItemOut, OrganizationOut
from app.application.ports import OrganizationRepository
from app.infrastructure.models import (
    ActivityModel,
    OrganizationActivityModel,
    OrganizationModel,
    OrganizationPhoneModel,
)


class SqlAlchemyOrganizationRepository(OrganizationRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_organizations_by_building_id(
        self, building_id: uuid.UUID
    ) -> list[OrganizationOut]:
        return await self._get_outs_for_query(where_clause=OrganizationModel.building_id == building_id)

    async def get_organization_by_id(self, organization_id: uuid.UUID) -> OrganizationOut | None:
        outs = await self._get_outs_for_query(where_clause=OrganizationModel.id == organization_id)
        return outs[0] if outs else None

    async def search_organization_ids_by_activity_ids(
        self, activity_ids: list[uuid.UUID]
    ) -> list[uuid.UUID]:
        if not activity_ids:
            return []

        q = (
            select(func.distinct(OrganizationModel.id))
            .join(OrganizationActivityModel, OrganizationActivityModel.organization_id == OrganizationModel.id)
            .where(OrganizationActivityModel.activity_id.in_(activity_ids))
        )
        result = await self._session.execute(q)
        return [row[0] for row in result.all()]

    async def get_organization_outs_by_ids(
        self, organization_ids: list[uuid.UUID]
    ) -> list[OrganizationOut]:
        if not organization_ids:
            return []
        return await self._get_outs_for_query(where_clause=OrganizationModel.id.in_(organization_ids))

    async def search_organization_list_items_by_name_substring(
        self, name: str
    ) -> list[OrganizationListItemOut]:
        q = name.strip()
        if not q:
            return []

        pattern = f"%{q.lower()}%"
        where_clause = func.lower(OrganizationModel.name).like(pattern)
        return await self._get_list_items_for_query(where_clause=where_clause)

    async def list_organization_list_items_by_building_ids(
        self, building_ids: list[uuid.UUID]
    ) -> list[OrganizationListItemOut]:
        if not building_ids:
            return []
        return await self._get_list_items_for_query(where_clause=OrganizationModel.building_id.in_(building_ids))

    async def _get_outs_for_query(self, where_clause) -> list[OrganizationOut]:
        base = await self._get_org_base(where_clause=where_clause)
        if not base:
            return []
        org_ids = list(base.keys())

        phones_by_org = await self._get_phones_by_org_ids(org_ids)
        activities_by_org = await self._get_activities_by_org_ids(org_ids)

        outs: list[OrganizationOut] = []
        for org_id, org_name in base.items():
            activities = list(activities_by_org.get(org_id, {}).values())
            activities.sort(key=lambda a: (a.depth, str(a.id)))
            outs.append(
                OrganizationOut(
                    id=org_id,
                    name=org_name,
                    phones=sorted(phones_by_org.get(org_id, set())),
                    activities=activities,
                )
            )
        outs.sort(key=lambda x: str(x.id))
        return outs

    async def _get_list_items_for_query(
        self, where_clause
    ) -> list[OrganizationListItemOut]:
        base = await self._get_org_base(where_clause=where_clause)
        if not base:
            return []
        org_ids = list(base.keys())

        phones_by_org = await self._get_phones_by_org_ids(org_ids)
        activities_by_org = await self._get_activities_by_org_ids(org_ids)

        items: list[OrganizationListItemOut] = []
        for org_id, org_name in base.items():
            activities = list(activities_by_org.get(org_id, {}).values())
            activities.sort(key=lambda a: (a.depth, str(a.id)))
            items.append(
                OrganizationListItemOut(
                    id=org_id,
                    name=org_name,
                    phones=sorted(phones_by_org.get(org_id, set())),
                    activities=activities,
                )
            )
        items.sort(key=lambda x: str(x.id))
        return items

    async def _get_org_base(self, where_clause) -> dict[uuid.UUID, str]:
        q = select(OrganizationModel.id, OrganizationModel.name).where(where_clause).order_by(
            OrganizationModel.id.asc()
        )
        result = await self._session.execute(q)
        rows = result.all()
        return {row[0]: row[1] for row in rows}

    async def _get_phones_by_org_ids(self, org_ids: list[uuid.UUID]) -> dict[uuid.UUID, set[str]]:
        q = select(OrganizationPhoneModel.organization_id, OrganizationPhoneModel.phone).where(
            OrganizationPhoneModel.organization_id.in_(org_ids)
        )
        result = await self._session.execute(q)
        by: dict[uuid.UUID, set[str]] = {}
        for org_id, phone in result.all():
            by.setdefault(org_id, set()).add(phone)
        return by

    async def _get_activities_by_org_ids(
        self, org_ids: list[uuid.UUID]
    ) -> dict[uuid.UUID, dict[uuid.UUID, ActivityOut]]:
        q = (
            select(
                OrganizationActivityModel.organization_id,
                ActivityModel.id,
                ActivityModel.name,
                ActivityModel.depth,
                ActivityModel.parent_id,
            )
            .join(ActivityModel, ActivityModel.id == OrganizationActivityModel.activity_id)
            .where(OrganizationActivityModel.organization_id.in_(org_ids))
        )
        result = await self._session.execute(q)
        by: dict[uuid.UUID, dict[uuid.UUID, ActivityOut]] = {}
        for org_id, activity_id, activity_name, depth, parent_id in result.all():
            by.setdefault(org_id, {})[activity_id] = ActivityOut(
                id=activity_id,
                name=activity_name,
                depth=depth,
                parent_id=parent_id,
            )
        return by

