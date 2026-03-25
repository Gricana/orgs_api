import uuid

from sqlalchemy.engine import RowMapping

from app.application.dtos import ActivityOut, OrganizationListItemOut, OrganizationOut


def _activity_from_row(row: RowMapping) -> ActivityOut:
    return ActivityOut(
        id=row["activity_id"],
        name=row["activity_name"],
        depth=row["activity_depth"],
        parent_id=row["activity_parent_id"],
    )


def map_organization_rows_to_outs(rows: list[RowMapping]) -> list[OrganizationOut]:
    by_id: dict[uuid.UUID, dict] = {}

    for row in rows:
        org_id = row["organization_id"]
        if org_id not in by_id:
            by_id[org_id] = {
                "id": org_id,
                "name": row["organization_name"],
                "phones": set(),
                "activities": {},
            }

        phone = row.get("phone")
        if phone:
            by_id[org_id]["phones"].add(phone)

        if row.get("activity_id"):
            activity = _activity_from_row(row)
            by_id[org_id]["activities"][activity.id] = activity

    outs: list[OrganizationOut] = []
    for item in by_id.values():
        outs.append(
            OrganizationOut(
                id=item["id"],
                name=item["name"],
                phones=sorted(item["phones"]),
                activities=list(item["activities"].values()),
            )
        )
    outs.sort(key=lambda x: str(x.id))
    return outs


def map_organization_rows_to_list_items(rows: list[RowMapping]) -> list[OrganizationListItemOut]:
    by_id: dict[uuid.UUID, dict] = {}
    for row in rows:
        org_id = row["organization_id"]
        if org_id not in by_id:
            by_id[org_id] = {
                "id": org_id,
                "name": row["organization_name"],
                "phones": set(),
                "activities": {},
            }

        phone = row.get("phone")
        if phone:
            by_id[org_id]["phones"].add(phone)

        if row.get("activity_id"):
            activity = _activity_from_row(row)
            by_id[org_id]["activities"][activity.id] = activity

    items: list[OrganizationListItemOut] = []
    for item in by_id.values():
        items.append(
            OrganizationListItemOut(
                id=item["id"],
                name=item["name"],
                phones=sorted(item["phones"]),
                activities=list(item["activities"].values()),
            )
        )
    items.sort(key=lambda x: str(x.id))
    return items

