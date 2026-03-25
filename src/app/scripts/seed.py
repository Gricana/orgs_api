import asyncio
import datetime as dt
import uuid

from sqlalchemy import func, select, text

from app.infrastructure.db.session import sessionmaker
from app.infrastructure.models import (
    ActivityModel,
    BuildingModel,
    OrganizationActivityModel,
    OrganizationModel,
    OrganizationPhoneModel,
)


def _uuid(name: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_DNS, name)


async def _seed() -> None:
    async with sessionmaker() as session:
        organizations_count_q = select(func.count()).select_from(OrganizationModel)
        organizations_count = await session.scalar(organizations_count_q)
        activities_count_q = select(func.count()).select_from(ActivityModel)
        activities_count = await session.scalar(activities_count_q)

        if (organizations_count or 0) >= 10 and (activities_count or 0) >= 8:
            return
        await session.execute(
            text(
                "TRUNCATE TABLE organization_activities, organization_phones, organizations, activities, buildings RESTART IDENTITY CASCADE;"
            )
        )
        await session.commit()

        now = dt.datetime.utcnow()
        b1 = BuildingModel(
            id=_uuid("building-1"),
            address="г. Москва, ул. Ленина 1, офис 3",
            latitude=55.755800,
            longitude=37.617300,
            created_at=now,
            updated_at=now,
        )
        b2 = BuildingModel(
            id=_uuid("building-2"),
            address="г. Москва, ул. Блюхера 32/1",
            latitude=55.759000,
            longitude=37.634000,
            created_at=now,
            updated_at=now,
        )
        b3 = BuildingModel(
            id=_uuid("building-3"),
            address="г. Москва, проспект Мира 100",
            latitude=55.780000,
            longitude=37.633500,
            created_at=now,
            updated_at=now,
        )
        b4 = BuildingModel(
            id=_uuid("building-4"),
            address="г. Москва, ул. Тверская 15",
            latitude=55.763000,
            longitude=37.582000,
            created_at=now,
            updated_at=now,
        )
        buildings = [b1, b2, b3, b4]
        session.add_all(buildings)
        await session.flush()

        act_food = ActivityModel(
            id=_uuid("activity-Еда"),
            name="Еда",
            parent_id=None,
            depth=1,
            created_at=now,
            updated_at=now,
        )
        act_auto = ActivityModel(
            id=_uuid("activity-Автомобили"),
            name="Автомобили",
            parent_id=None,
            depth=1,
            created_at=now,
            updated_at=now,
        )
        act_meat = ActivityModel(
            id=_uuid("activity-Мясная продукция"),
            name="Мясная продукция",
            parent_id=act_food.id,
            depth=2,
            created_at=now,
            updated_at=now,
        )
        act_dairy = ActivityModel(
            id=_uuid("activity-Молочная продукция"),
            name="Молочная продукция",
            parent_id=act_food.id,
            depth=2,
            created_at=now,
            updated_at=now,
        )
        act_cars_del = ActivityModel(
            id=_uuid("activity-Грузовые"),
            name="Грузовые",
            parent_id=act_auto.id,
            depth=2,
            created_at=now,
            updated_at=now,
        )
        act_cars_pass = ActivityModel(
            id=_uuid("activity-Легковые"),
            name="Легковые",
            parent_id=act_auto.id,
            depth=2,
            created_at=now,
            updated_at=now,
        )

        act_parts = ActivityModel(
            id=_uuid("activity-Запчасти"),
            name="Запчасти",
            parent_id=act_cars_pass.id,
            depth=3,
            created_at=now,
            updated_at=now,
        )
        act_accessories = ActivityModel(
            id=_uuid("activity-Аксессуары"),
            name="Аксессуары",
            parent_id=act_cars_pass.id,
            depth=3,
            created_at=now,
            updated_at=now,
        )
        act_tires = ActivityModel(
            id=_uuid("activity-Шины"),
            name="Шины",
            parent_id=act_cars_del.id,
            depth=3,
            created_at=now,
            updated_at=now,
        )

        activities = [
            act_food,
            act_auto,
            act_meat,
            act_dairy,
            act_cars_del,
            act_cars_pass,
            act_parts,
            act_accessories,
            act_tires,
        ]
        session.add_all(activities)
        await session.flush()

        def org(name: str, building_id: uuid.UUID) -> OrganizationModel:
            return OrganizationModel(
                id=_uuid(f"org-{name}"),
                name=name,
                building_id=building_id,
                created_at=now,
                updated_at=now,
            )

        orgs = [
            org("ООО Рога и Копыта", b1.id),
            org("ИП Иванов", b1.id),
            org("ООО Молоко+", b2.id),
            org("ЗАО МясоПро", b2.id),
            org("ООО Еда24", b3.id),
            org("ООО Запчасть-Сервис", b3.id),
            org("ООО АксессуарыТест", b4.id),
            org("ИП ШиныМаркет", b4.id),
            org("ООО Легковые Центр", b2.id),
            org("ООО ГрузОпт", b3.id),
        ]
        session.add_all(orgs)
        await session.flush()

        phones = {
            orgs[0].id: ["2-222-222", "8-923-666-13-13"],
            orgs[1].id: ["3-333-333"],
            orgs[2].id: ["8-923-666-13-14", "8-923-666-13-15"],
            orgs[3].id: ["2-222-223"],
            orgs[4].id: ["3-333-334", "3-333-335"],
            orgs[5].id: ["8-923-111-11-11"],
            orgs[6].id: ["8-923-222-22-22"],
            orgs[7].id: ["2-222-224", "2-222-225"],
            orgs[8].id: ["3-333-336"],
            orgs[9].id: ["8-923-333-33-33"],
        }
        for org_id, phs in phones.items():
            session.add_all([OrganizationPhoneModel(organization_id=org_id, phone=p) for p in phs])
        await session.flush()

        org_activity_map: dict[uuid.UUID, list[ActivityModel]] = {
            orgs[0].id: [act_food, act_meat],
            orgs[1].id: [act_meat],
            orgs[2].id: [act_dairy],
            orgs[3].id: [act_meat],
            orgs[4].id: [act_food, act_dairy],
            orgs[5].id: [act_parts],
            orgs[6].id: [act_accessories],
            orgs[7].id: [act_tires],
            orgs[8].id: [act_cars_pass],
            orgs[9].id: [act_cars_del],
        }

        for org_id, acts in org_activity_map.items():
            session.add_all(
                [
                    OrganizationActivityModel(organization_id=org_id, activity_id=a.id)
                    for a in acts
                ]
            )

        await session.commit()


async def run_with_retries(retries: int = 10) -> None:
    last_exc: Exception | None = None
    for _ in range(retries):
        try:
            await _seed()
            return
        except Exception as exc:
            last_exc = exc
            await asyncio.sleep(1.5)
    if last_exc:
        raise last_exc


def main() -> None:
    asyncio.run(run_with_retries())


if __name__ == "__main__":
    main()

