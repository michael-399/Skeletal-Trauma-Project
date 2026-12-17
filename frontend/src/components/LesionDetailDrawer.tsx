import React, { useEffect, useState } from 'react';
import { searchApi, type LesionFullRecordResponse } from '../api/search';
import { resolveImageUrl, type LesionImage } from '../utils/resolveImageUrl';
import { SpecimenImage } from './SpecimenImage';

interface LesionDetailDrawerProps {
  lesionId: string;
  onClose: () => void;
}

export const LesionDetailDrawer: React.FC<LesionDetailDrawerProps> = ({
  lesionId,
  onClose,
}) => {
  const [record, setRecord] = useState<LesionFullRecordResponse | null>(null);
  const [activeIdx, setActiveIdx] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    setActiveIdx(0);

    searchApi
      .getLesionFullRecord(lesionId)
      .then((res) => {
        if (!cancelled) setRecord(res);
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Failed to load lesion record');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [lesionId]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  const images: LesionImage[] = record?.images?.length
    ? record.images
    : record?.lesion.images ?? [];
  const currentImg = images[activeIdx] ?? null;
  const currentImgUrl = currentImg
    ? currentImg.presigned_url || resolveImageUrl(currentImg)
    : null;

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal--wide" onClick={(e) => e.stopPropagation()}>
        <div className="modal__media">
          <div className="modal__preview">
            <SpecimenImage
              src={currentImgUrl}
              alt={currentImg?.figure_ref || record?.lesion.case_ref || 'Specimen'}
            />
          </div>

          {images.length > 1 && (
            <div className="modal__thumbs">
              {images.map((img, idx) => {
                const thumb = img.presigned_url || resolveImageUrl(img);
                return (
                  <button
                    key={img.id}
                    type="button"
                    onClick={() => setActiveIdx(idx)}
                    className={`modal__thumb ${idx === activeIdx ? 'modal__thumb--active' : ''}`}
                  >
                    {thumb ? (
                      <img src={thumb} alt={img.figure_ref ?? `Image ${idx + 1}`} />
                    ) : (
                      <span>N/A</span>
                    )}
                  </button>
                );
              })}
            </div>
          )}

          {currentImg && record && (
            <div className="modal__img-meta attribution-box">
              <div>
                <strong>{currentImg.figure_ref || 'Specimen Photo'}</strong>
              </div>
              <div className="catalog__meta">
                View: {currentImg.view ?? 'NR'} • Licence: {currentImg.licence ?? 'unknown'} •
                Usability: {currentImg.usable ?? 'NR'}
              </div>
              <div className="attribution-box__source">
                Source: {record.publication.citation}
              </div>
            </div>
          )}
        </div>

        <div className="modal__body">
          <div className="modal__scroll-content">
            <div className="modal__header">
              <div>
                <div className="catalog__meta">
                  {record
                    ? `Individual ${record.individual_label ?? 'NR'} • ${
                        record.site ?? 'Site NR'
                      }`
                    : 'Loading record...'}
                </div>
                <h2 className="catalog__title">
                  {record?.lesion.case_ref ?? 'Lesion Full Record'}
                </h2>
              </div>
              <button type="button" onClick={onClose} className="modal__close">
                ✕
              </button>
            </div>

            {loading && <div className="cases-state">Loading full lesion record...</div>}
            {error && <div className="modal__error">{error}</div>}

            {record && !loading && (
              <>
                <section className="detail-section">
                  <h3 className="modal__heading">Publication & Citation</h3>
                  <div className="modal__section-box detail-citation">
                    <div>
                      <strong>{record.publication.citation}</strong>
                    </div>
                    {record.publication.title && (
                      <div className="catalog__meta">{record.publication.title}</div>
                    )}
                    <div className="catalog__meta">
                      {record.publication.authors ?? 'Authors NR'}
                      {record.publication.year ? ` (${record.publication.year})` : ''}
                      {record.publication.journal ? ` — ${record.publication.journal}` : ''}
                      {record.publication.doi ? ` • DOI: ${record.publication.doi}` : ''}
                    </div>
                  </div>
                </section>

                <section className="detail-section">
                  <h3 className="modal__heading">Lesion Summary</h3>
                  <dl className="fields-grid modal__section-box">
                    <div>
                      <dt>Bone</dt>
                      <dd>{record.lesion.bone ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Side</dt>
                      <dd>{record.lesion.side ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Portion</dt>
                      <dd>{record.lesion.portion ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Timing</dt>
                      <dd>{record.lesion.timing ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Trauma Category</dt>
                      <dd>{record.lesion.trauma_category ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Trauma Subtype</dt>
                      <dd>{record.lesion.trauma_subtype ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Lesion Pattern</dt>
                      <dd>{record.lesion.lesion_pattern ?? '—'}</dd>
                    </div>
                    <div>
                      <dt>Individual</dt>
                      <dd>
                        {record.individual_label ?? '—'}
                        {record.sex ? ` (${record.sex})` : ''}
                        {record.age_text ? ` • ${record.age_text}` : ''}
                      </dd>
                    </div>
                  </dl>

                  {record.lesion.morphology_text && (
                    <div className="modal__section-box">
                      <div className="catalog__meta">
                        <strong>Morphology</strong>
                      </div>
                      <p>{record.lesion.morphology_text}</p>
                    </div>
                  )}

                  {record.lesion.interpretation_text && (
                    <div className="modal__section-box">
                      <div className="catalog__meta">
                        <strong>Interpretation</strong>
                      </div>
                      <p>{record.lesion.interpretation_text}</p>
                    </div>
                  )}
                </section>

                {(record.lesion.marks?.length ?? 0) > 0 && (
                  <section className="detail-section">
                    <h3 className="modal__heading">Marks ({record.lesion.marks!.length})</h3>
                    {record.lesion.marks!.map((m) => (
                      <div key={m.id} className="modal__section-box">
                        <div>
                          <strong>{m.label ?? 'Mark'}</strong>
                        </div>
                        <div className="catalog__meta">
                          Orientation: {m.orientation_text ?? '—'} • Cross-section:{' '}
                          {m.cross_section ?? '—'} • Floor: {m.floor_text ?? '—'}
                        </div>
                      </div>
                    ))}
                  </section>
                )}

                {(record.lesion.observations?.length ?? 0) > 0 && (
                  <section className="detail-section">
                    <h3 className="modal__heading">
                      Observations ({record.lesion.observations!.length})
                    </h3>
                    <dl className="fields-grid modal__section-box">
                      {record.lesion.observations!.map((o) => (
                        <div key={o.id}>
                          <dt>{o.feature}</dt>
                          <dd>
                            {o.status}
                            {o.certainty ? ` (${o.certainty})` : ''}
                            {o.note ? ` — ${o.note}` : ''}
                          </dd>
                        </div>
                      ))}
                    </dl>
                  </section>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};