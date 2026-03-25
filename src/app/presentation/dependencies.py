from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ports import ActivityRepository, BuildingRepository, OrganizationRepository
from app.infrastructure.db.session import get_db_session
from app.infrastructure.repositories.activity_repository import SqlAlchemyActivityRepository
from app.infrastructure.repositories.building_repository import SqlAlchemyBuildingRepository
from app.infrastructure.repositories.organization_repository import SqlAlchemyOrganizationRepository

async def provide_building_repo(session: AsyncSession = Depends(get_db_session)) -> BuildingRepository:
    return SqlAlchemyBuildingRepository(session)


async def provide_activity_repo(session: AsyncSession = Depends(get_db_session)) -> ActivityRepository:
    return SqlAlchemyActivityRepository(session)


async def provide_organization_repo(session: AsyncSession = Depends(get_db_session)) -> OrganizationRepository:
    return SqlAlchemyOrganizationRepository(session)

