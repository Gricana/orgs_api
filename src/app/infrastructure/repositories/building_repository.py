import math
import uuid

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dtos import BuildingOut
from app.application.ports import BuildingRepository
from app.infrastructure.models import BuildingModel


class SqlAlchemyBuildingRepository(BuildingRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list_buildings(self) -> list[BuildingOut]:
        result = await self._session.execute(
            select(BuildingModel).order_by(BuildingModel.address.asc())
        )
        buildings = result.scalars().all()
        return [BuildingOut(id=b.id, address=b.address, latitude=float(b.latitude), longitude=float(b.longitude)) for b in buildings]

    async def get_building(self, building_id: uuid.UUID) -> BuildingOut | None:
        result = await self._session.execute(
            select(BuildingModel).where(BuildingModel.id == building_id)
        )
        building = result.scalars().first()
        if building is None:
            return None
        return BuildingOut(
            id=building.id,
            address=building.address,
            latitude=float(building.latitude),
            longitude=float(building.longitude),
        )

    async def search_geo_rectangle(
        self, min_lat: float, min_lon: float, max_lat: float, max_lon: float
    ) -> list[BuildingOut]:
        result = await self._session.execute(
            select(BuildingModel).where(
                and_(
                    BuildingModel.latitude >= min_lat,
                    BuildingModel.latitude <= max_lat,
                    BuildingModel.longitude >= min_lon,
                    BuildingModel.longitude <= max_lon,
                )
            )
            .order_by(BuildingModel.address.asc())
        )
        buildings = result.scalars().all()
        return [
            BuildingOut(
                id=b.id,
                address=b.address,
                latitude=float(b.latitude),
                longitude=float(b.longitude),
            )
            for b in buildings
        ]

    async def search_geo_radius(
        self, latitude: float, longitude: float, radius_m: float
    ) -> list[BuildingOut]:
        delta_lat = radius_m / 111_320.0
        lat_rad = math.radians(latitude)
        cos_lat = max(1e-12, math.cos(lat_rad))
        delta_lon = radius_m / (111_320.0 * cos_lat)

        min_lat = latitude - delta_lat
        max_lat = latitude + delta_lat
        min_lon = longitude - delta_lon
        max_lon = longitude + delta_lon

        lat1 = func.radians(latitude)
        lon1 = func.radians(longitude)
        lat2 = func.radians(BuildingModel.latitude)
        lon2 = func.radians(BuildingModel.longitude)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = func.pow(func.sin(dlat / 2.0), 2) + func.cos(lat1) * func.cos(lat2) * func.pow(
            func.sin(dlon / 2.0), 2
        )
        c = 2.0 * func.asin(func.sqrt(a))
        distance_m = 6_371_000.0 * c

        result = await self._session.execute(
            select(BuildingModel).where(
                and_(
                    BuildingModel.latitude >= min_lat,
                    BuildingModel.latitude <= max_lat,
                    BuildingModel.longitude >= min_lon,
                    BuildingModel.longitude <= max_lon,
                    distance_m <= radius_m,
                )
            )
            .order_by(BuildingModel.address.asc())
        )

        buildings = result.scalars().all()
        return [
            BuildingOut(
                id=b.id,
                address=b.address,
                latitude=float(b.latitude),
                longitude=float(b.longitude),
            )
            for b in buildings
        ]

