import uuid

from fastapi import APIRouter, Depends, Query, Path

from app.application.dtos import (
    OrganizationDetailOut,
    ErrorResponseOut,
    OrganizationsGeoListOut,
    OrganizationsListItemsOut,
    OrganizationsListOut,
)
from app.application.requests import (
    GeoRectangleSearchRequest,
    GeoRadiusSearchRequest,
)
from app.application.use_cases.get_organization import GetOrganizationUseCase
from app.application.use_cases.search_geo_rectangle import SearchOrganizationsByGeoRectangleUseCase
from app.application.use_cases.search_geo_radius import SearchOrganizationsByGeoRadiusUseCase
from app.application.use_cases.search_organizations_by_activity_name import (
    SearchOrganizationsByActivityNameUseCase,
)
from app.application.use_cases.search_organizations_by_name import SearchOrganizationsByNameUseCase
from app.presentation.auth import require_api_key
from app.presentation.dependencies import (
    provide_activity_repo,
    provide_building_repo,
    provide_organization_repo,
)


router = APIRouter(prefix="", tags=["organizations"])


@router.get(
    "/organizations/{organization_id}",
    response_model=OrganizationDetailOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        404: {"model": ErrorResponseOut, "description": "Организация не найдена."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def get_organization(
    organization_id: uuid.UUID = Path(..., description="UUID организации."),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Возвращает информацию об организации по идентификатору."""
    use_case = GetOrganizationUseCase(org_repo)
    data = await use_case.execute(organization_id)
    return OrganizationDetailOut(data=data)


@router.get(
    "/activities/{activity_name}/organizations",
    response_model=OrganizationsListOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def search_by_activity_name(
    activity_name: str = Path(
        ...,
        min_length=1,
        description="Название деятельности (case-insensitive).",
    ),
    activity_repo=Depends(provide_activity_repo),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Ищет организации, относящиеся к указанной деятельности и её дочерним узлам (descendants)."""
    use_case = SearchOrganizationsByActivityNameUseCase(activity_repo, org_repo)
    items = await use_case.execute(activity_name)
    return OrganizationsListOut(items=items)


@router.get(
    "/organizations",
    response_model=OrganizationsListItemsOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def search_by_name(
    name: str = Query(
        ...,
        min_length=1,
        description="Подстрока для поиска в названии организации (case-insensitive).",
    ),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Ищет организации по подстроке в названии."""
    use_case = SearchOrganizationsByNameUseCase(org_repo)
    items = await use_case.execute(name)
    return OrganizationsListItemsOut(items=items)


@router.post(
    "/organizations/geo/radius",
    response_model=OrganizationsGeoListOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def search_geo_radius(
    body: GeoRadiusSearchRequest,
    building_repo=Depends(provide_building_repo),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Геопоиск организаций: здания находятся в радиусе `radius_m` по Haversine."""
    use_case = SearchOrganizationsByGeoRadiusUseCase(building_repo, org_repo)
    items, buildings = await use_case.execute(body.latitude, body.longitude, body.radius_m)
    return OrganizationsGeoListOut(items=items, buildings=buildings)


@router.post(
    "/organizations/geo/rectangle",
    response_model=OrganizationsGeoListOut,
    responses={
        400: {"model": ErrorResponseOut, "description": "Некорректные параметры запроса."},
        401: {"model": ErrorResponseOut, "description": "Неверный или отсутствует `X-API-Key`."},
        500: {"model": ErrorResponseOut, "description": "Внутренняя ошибка сервера."},
    },
)
async def search_geo_rectangle(
    body: GeoRectangleSearchRequest,
    building_repo=Depends(provide_building_repo),
    org_repo=Depends(provide_organization_repo),
    _: None = Depends(require_api_key),
):
    """Геопоиск организаций: здания попадают в заданный прямоугольник по широте/долготе."""
    use_case = SearchOrganizationsByGeoRectangleUseCase(building_repo, org_repo)
    items, buildings = await use_case.execute(body.min_lat, body.min_lon, body.max_lat, body.max_lon)
    return OrganizationsGeoListOut(items=items, buildings=buildings)

