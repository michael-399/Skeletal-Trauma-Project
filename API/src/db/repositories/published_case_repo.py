from uuid import UUID

from sqlalchemy import Select, and_, cast, func, or_, select, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models.enums as enum_defs
from models.schemas import Image, Individual, Lesion, Mark, Observation, Publication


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
            .selectinload(Individual.lesions)
            .selectinload(Lesion.observations),
            selectinload(Publication.individuals)
            .selectinload(Individual.lesions)
            .selectinload(Lesion.field_sources),
        ]
    
    def _lesion_detail_options(self):
        return [
            selectinload(Lesion.images),
            selectinload(Lesion.marks).selectinload(Mark.measurements),
            selectinload(Lesion.marks).selectinload(Mark.observations),
            selectinload(Lesion.measurements),
            selectinload(Lesion.observations),
            selectinload(Lesion.field_sources),
        ]
    
    def _apply_lesion_filters(
        self,
        stmt: Select,
        *,
        q: str | None = None,
        bone: enum_defs.Bone | None = None,
        side: enum_defs.Side | None = None,
        portion: enum_defs.Portion | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        trauma_subtype: enum_defs.TraumaSubtype | None = None,
        lesion_pattern: enum_defs.LesionPattern | None = None,
        timing_feature: str | None = None,
    ) -> Select:
        conditions = [
            Lesion.record_source == enum_defs.RecordSource.published,
            Individual.publication_id.is_not(None),
        ]

        if bone is not None:
            conditions.append(Lesion.bone == bone)
        if side is not None:
            conditions.append(Lesion.side == side)
        if portion is not None:
            conditions.append(Lesion.portion == portion)
        if timing is not None:
            conditions.append(Lesion.timing == timing)
        if trauma_category is not None:
            conditions.append(Lesion.trauma_category == trauma_category)
        if trauma_subtype is not None:
            conditions.append(Lesion.trauma_subtype == trauma_subtype)
        if lesion_pattern is not None:
            conditions.append(Lesion.lesion_pattern == lesion_pattern)

        if timing_feature and timing_feature.strip():
            tf_pat = f"%{timing_feature.strip()}%"
            conditions.append(
                or_(
                    cast(Lesion.healing_stage, String).ilike(tf_pat),
                    Lesion.complications_text.ilike(tf_pat),
                    Lesion.observations.any(
                        or_(
                            cast(Observation.feature, String).ilike(tf_pat),
                            cast(Observation.status, String).ilike(tf_pat),
                            Observation.note.ilike(tf_pat),
                        )
                    ),
                )
            )

        if q and q.strip():
            tokens = [t.strip() for t in q.strip().split() if t.strip()]
            for token in tokens:
                pat = f"%{token}%"
                conditions.append(
                    or_(
                        Lesion.case_ref.ilike(pat),
                        cast(Lesion.bone, String).ilike(pat),
                        Lesion.element_text.ilike(pat),
                        cast(Lesion.side, String).ilike(pat),
                        cast(Lesion.portion, String).ilike(pat),
                        Lesion.location_text.ilike(pat),
                        cast(Lesion.lesion_pattern, String).ilike(pat),
                        Lesion.morphology_text.ilike(pat),
                        cast(Lesion.timing, String).ilike(pat),
                        Lesion.complications_text.ilike(pat),
                        cast(Lesion.trauma_category, String).ilike(pat),
                        cast(Lesion.trauma_subtype, String).ilike(pat),
                        Lesion.instrument_text.ilike(pat),
                        Lesion.dynamics_text.ilike(pat),
                        Lesion.interpretation_text.ilike(pat),
                        Individual.label.ilike(pat),
                        Individual.site.ilike(pat),
                        Publication.title.ilike(pat),
                        Publication.citation.ilike(pat),
                        Publication.authors.ilike(pat),
                        Publication.journal.ilike(pat),
                        Lesion.marks.any(
                            or_(
                                Mark.label.ilike(pat),
                                Mark.orientation_text.ilike(pat),
                                Mark.floor_text.ilike(pat),
                                Mark.description_text.ilike(pat),
                            )
                        ),
                        Lesion.observations.any(
                            or_(
                                cast(Observation.feature, String).ilike(pat),
                                Observation.note.ilike(pat),
                            )
                        ),
                    )
                )

        return stmt.where(and_(*conditions))
    
    async def list_lesions_with_context(
        self, q: str | None = None
    ) -> list[tuple[Lesion, Individual, Publication]]:
        """Published lesions with their individual and publication, for similarity scoring.

        With `q`, only lesions matching every keyword (same rules as the search) are returned.
        """
        stmt = (
            select(Lesion, Individual, Publication)
            .join(Individual, Lesion.individual_id == Individual.id)
            .join(Publication, Individual.publication_id == Publication.id)
            .options(*self._lesion_detail_options())
            .order_by(Publication.year.desc().nullslast(), Lesion.case_ref.asc())
        )
        stmt = self._apply_lesion_filters(stmt, q=q)
        return list((await self.db.execute(stmt)).all())

    async def search_lesions(
        self,
        *,
        q: str | None = None,
        bone: enum_defs.Bone | None = None,
        side: enum_defs.Side | None = None,
        portion: enum_defs.Portion | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        trauma_subtype: enum_defs.TraumaSubtype | None = None,
        lesion_pattern: enum_defs.LesionPattern | None = None,
        timing_feature: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[tuple[Lesion, Individual, Publication]], int]:
        filtered_ids = self._apply_lesion_filters(
            select(Lesion.id)
            .join(Individual, Lesion.individual_id == Individual.id)
            .join(Publication, Individual.publication_id == Publication.id),
            q=q,
            bone=bone,
            side=side,
            portion=portion,
            timing=timing,
            trauma_category=trauma_category,
            trauma_subtype=trauma_subtype,
            lesion_pattern=lesion_pattern,
            timing_feature=timing_feature,
        ).distinct()

        total = (
            await self.db.execute(
                select(func.count()).select_from(filtered_ids.subquery())
            )
        ).scalar_one()

        page_ids_stmt = (
            select(Lesion.id)
            .join(Individual, Lesion.individual_id == Individual.id)
            .join(Publication, Individual.publication_id == Publication.id)
            .where(Lesion.id.in_(filtered_ids))
            .order_by(Publication.year.desc().nullslast(), Lesion.case_ref.asc())
            .limit(limit)
            .offset(offset)
        )
        page_ids = list((await self.db.execute(page_ids_stmt)).scalars().all())
        if not page_ids:
            return [], total

        rows_stmt = (
            select(Lesion, Individual, Publication)
            .join(Individual, Lesion.individual_id == Individual.id)
            .join(Publication, Individual.publication_id == Publication.id)
            .where(Lesion.id.in_(page_ids))
            .options(*self._lesion_detail_options())
        )
        rows = (await self.db.execute(rows_stmt)).all()
        by_id = {lesion.id: (lesion, individual, pub) for lesion, individual, pub in rows}
        ordered_rows = [by_id[lesion_id] for lesion_id in page_ids if lesion_id in by_id]

        return ordered_rows, total
    
    async def get_lesion_with_context(
        self, lesion_id: UUID
    ) -> tuple[Lesion, Individual, Publication] | None:
        stmt = (
            select(Lesion, Individual, Publication)
            .join(Individual, Lesion.individual_id == Individual.id)
            .join(Publication, Individual.publication_id == Publication.id)
            .where(
                Lesion.id == lesion_id,
                Lesion.record_source == enum_defs.RecordSource.published,
                Individual.publication_id.is_not(None),
            )
            .options(*self._lesion_detail_options())
        )
        row = (await self.db.execute(stmt)).one_or_none()
        return tuple(row) if row is not None else None
    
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