from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models.enums as enum_defs
from models.schemas import Individual, Lesion, Mark, Publication, Image


class PublishedCaseRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _detail_options(self):
        return [
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions)
            .selectinload(Lesion.marks)
            .selectinload(Mark.measurements),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions)
            .selectinload(Lesion.measurements),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions)
            .selectinload(Lesion.images),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions)
            .selectinload(Lesion.marks)
            .selectinload(Mark.observations),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions).selectinload(Lesion.observations),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions).selectinload(Lesion.field_sources),
        ]

    async def get_by_doi(self, doi: str) -> Publication | None:
        stmt = select(Publication).where(Publication.doi == doi)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def add_publication(self, publication: Publication) -> Publication:
        self.db.add(publication)
        await self.db.flush()
        return publication

    async def get_published_case_by_id(self, publication_id: UUID) -> Publication | None:
        stmt = (
            select(Publication)
            .where(Publication.id == publication_id)
            .options(*self._detail_options())
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def list_published_cases(
        self,
        *,
        year: int | None = None,
        bone: enum_defs.Bone | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        lesion_pattern: enum_defs.LesionPattern | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Publication]:
        stmt = (
            select(Publication)
            .options(*self._detail_options())
            .order_by(Publication.id)
            .limit(limit)
            .offset(offset)
        )

        if year is not None:
            stmt = stmt.where(Publication.year == year)

        lesion_filters = [Lesion.record_source == enum_defs.RecordSource.published]
        if bone is not None:
            lesion_filters.append(Lesion.bone == bone)
        if timing is not None:
            lesion_filters.append(Lesion.timing == timing)
        if trauma_category is not None:
            lesion_filters.append(Lesion.trauma_category == trauma_category)
        if lesion_pattern is not None:
            lesion_filters.append(Lesion.lesion_pattern == lesion_pattern)

        if len(lesion_filters) > 1:
            stmt = stmt.where(
                Publication.individuals.any(Individual.lesions.any(*lesion_filters))
            )

        res = await self.db.execute(stmt)
        return list(res.scalars().unique().all())

    async def delete_publication(self, publication: Publication) -> None:
        await self.db.delete(publication)