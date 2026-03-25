import uuid

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ports import ActivityRepository
from app.infrastructure.models import ActivityModel


class SqlAlchemyActivityRepository(ActivityRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_activity_id_by_name(self, name: str) -> uuid.UUID | None:
        q = select(ActivityModel.id).where(func.lower(ActivityModel.name) == func.lower(name.strip()))
        result = await self._session.execute(q)
        return result.scalars().first()

    async def get_descendant_activity_ids(
        self, ancestor_id: uuid.UUID, max_depth: int = 3
    ) -> list[uuid.UUID]:
        base = (
            select(ActivityModel.id.label("id"), ActivityModel.depth.label("depth"))
            .where(ActivityModel.id == ancestor_id)
        )
        descendants = base.cte(name="descendants", recursive=True)

        recursive_term = (
            select(ActivityModel.id.label("id"), ActivityModel.depth.label("depth"))
            .where(ActivityModel.parent_id == descendants.c.id)
            .where(descendants.c.depth < max_depth)
            .where(ActivityModel.depth <= max_depth)
        )
        descendants = descendants.union_all(recursive_term)

        q = select(func.distinct(descendants.c.id))
        result = await self._session.execute(q)
        return [row[0] for row in result.all()]

