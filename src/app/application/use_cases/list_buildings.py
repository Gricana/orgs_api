from app.application.ports import BuildingRepository
from app.application.dtos import BuildingOut


class ListBuildingsUseCase:
    def __init__(self, building_repo: BuildingRepository):
        self._building_repo = building_repo

    async def execute(self) -> list[BuildingOut]:
        return await self._building_repo.list_buildings()

