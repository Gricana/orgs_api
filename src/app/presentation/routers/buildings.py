import uuid

from fastapi import APIRouter, Depends, Path

from app.application.dtos import BuildingsListOut, ErrorResponseOut, OrganizationsListOut
from app.application.use_cases.list_buildings import ListBuildingsUseCase
from app.application.use_cases.list_organizations_by_building import (
    ListOrganizationsByBuildingUseCase,
)
from app.presentation.auth import require_api_key
from app.presentation.dependencies import (
    provide_building_repo,
    provide_organization_repo,
)


router = APIRouter(prefix="", tags=["buildings"])


@router.get(
    "/buildings",
    response_model=BuildingsListOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def list_buildings(
    building_repo=Depends(provide_building_repo),
    _: None = Depends(require_api_key),
):
    """Возвращает список всех зданий в справочнике."""
    use_case = ListBuildingsUseCase(building_repo)
    items = await use_case.execute()
    return BuildingsListOut(items=items)


@router.get(
    "/buildings/{building_id}/organizations",
    response_model=OrganizationsListOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def list_organizations_by_building(
    building_id: uuid.UUID = Path(..., description="UUID здания."),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Возвращает список организаций, привязанных к указанному зданию."""
    use_case = ListOrganizationsByBuildingUseCase(org_repo)
    items = await use_case.execute(building_id)
    return OrganizationsListOut(items=items)

