from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models.enums as enum_defs
from models.schemas import Individual, Lesion, Mark


class UserCaseRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _detail_options(self):
        return [
            selectinload(Individual.lesions)
            .selectinload(Lesion.marks)
            .selectinload(Mark.measurements),
            selectinload(Individual.lesions).selectinload(Lesion.measurements),
            selectinload(Individual.lesions).selectinload(Lesion.images),
            selectinload(Individual.lesions)
            .selectinload(Lesion.marks)
            .selectinload(Mark.observations),
            selectinload(Individual.lesions).selectinload(Lesion.observations),
            selectinload(Individual.lesions).selectinload(Lesion.field_sources),
        ]

    async def add_individual(self, individual: Individual) -> Individual:
        self.db.add(individual)
        await self.db.flush()
        return individual

    async def get_user_case_by_id(self, case_id: UUID) -> Individual | None:
        stmt = (
            select(Individual)
            .where(
                Individual.id == case_id,
                Individual.publication_id.is_(None),
                ~Individual.lesions.any(Lesion.record_source == enum_defs.RecordSource.published),
            )
            .options(*self._detail_options())
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def list_user_cases(
        self,
        *,
        country: str | None = None,
        bone: enum_defs.Bone | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Individual]:
        stmt = (
            select(Individual)
            .where(
                Individual.publication_id.is_(None),
                ~Individual.lesions.any(Lesion.record_source == enum_defs.RecordSource.published),
            )
            .options(*self._detail_options())
            .order_by(Individual.id)
            .limit(limit)
            .offset(offset)
        )

        if country:
            stmt = stmt.where(Individual.country.ilike(f"%{country}%"))

        lesion_filters = [Lesion.record_source == enum_defs.RecordSource.user_case]
        if bone is not None:
            lesion_filters.append(Lesion.bone == bone)
        if timing is not None:
            lesion_filters.append(Lesion.timing == timing)
        if trauma_category is not None:
            lesion_filters.append(Lesion.trauma_category == trauma_category)

        if len(lesion_filters) > 1:
            stmt = stmt.where(Individual.lesions.any(*lesion_filters))

        res = await self.db.execute(stmt)
        return list(res.scalars().unique().all())

    async def delete_individual(self, individual: Individual) -> None:
        await self.db.delete(individual)