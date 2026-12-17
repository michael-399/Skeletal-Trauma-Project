import React, { useState, useMemo, useEffect } from 'react';
import type {
  PublicationResponse,
  Individual,
  Lesion,
} from '../types/publication';
import { publicationsApi } from '../api/publications';
import { resolveImageUrl, type LesionImage } from '../utils/resolveImageUrl';
import { SpecimenImage } from './SpecimenImage';

interface CatalogEntry {
  lesion: Lesion;
  individual: Individual;
}

interface PublicationCatalogProps {
  data: PublicationResponse;
  onBack?: () => void;
  onRefresh?: () => Promise<void> | void;
}

export const PublicationCatalog: React.FC<PublicationCatalogProps> = ({
  data,
  onBack,
  onRefresh,
}) => {
  const [selected, setSelected] = useState<CatalogEntry | null>(null);
  const [activeImgIndex, setActiveImgIndex] = useState(0);
  const [query, setQuery] = useState('');
  const [timingFilter, setTimingFilter] = useState('all');

  const [editingLesion, setEditingLesion] = useState(false);
  const [lesionDraft, setLesionDraft] = useState<Partial<Lesion>>({});
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const entries = useMemo<CatalogEntry[]>(() => {
    return data.individuals.flatMap((ind) =>
      ind.lesions.map((lesion) => ({ individual: ind, lesion }))
    );
  }, [data]);

  useEffect(() => {
    if (!selected) return;
    const updated = entries.find((e) => e.lesion.id === selected.lesion.id);
    if (updated) setSelected(updated);
  }, [entries, selected?.lesion.id]);

  const closeModal = () => {
    setEditingLesion(false);
    setLesionDraft({});
    setActionError(null);
    setSelected(null);
  };

  useEffect(() => {
    if (!selected) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') closeModal();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [selected]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return entries.filter(({ individual, lesion }) => {
      const matchesTiming = timingFilter === 'all' || lesion.timing === timingFilter;
      const matchesQuery =
        !q ||
        [
          lesion.bone,
          lesion.case_ref,
          individual.label,
          lesion.trauma_category,
          lesion.lesion_pattern,
        ].some((value) => (value ?? '').toLowerCase().includes(q));
      return matchesTiming && matchesQuery;
    });
  }, [entries, query, timingFilter]);

  const openEntry = (entry: CatalogEntry) => {
    setActiveImgIndex(0);
    setEditingLesion(false);
    setLesionDraft({});
    setActionError(null);
    setSelected(entry);
  };

  const startEditLesion = (lesion: Lesion) => {
    setActionError(null);
    setLesionDraft({
      bone: lesion.bone,
      side: lesion.side,
      portion: lesion.portion,
      timing: lesion.timing,
      lesion_pattern: lesion.lesion_pattern,
      trauma_category: lesion.trauma_category,
      trauma_subtype: lesion.trauma_subtype,
      morphology_text: lesion.morphology_text,
      interpretation_text: lesion.interpretation_text,
    });
    setEditingLesion(true);
  };

  const handleSaveLesion = async (lesionId: string) => {
    setBusy(true);
    setActionError(null);
    try {
      await publicationsApi.updateLesion(lesionId, lesionDraft);
      setEditingLesion(false);
      await onRefresh?.();
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'Failed to update lesion');
    } finally {
      setBusy(false);
    }
  };

  const handleDeleteLesion = async (lesionId: string) => {
    setBusy(true);
    setActionError(null);
    try {
      await publicationsApi.deleteLesion(lesionId);
      closeModal();
      await onRefresh?.();
    } catch (err) {
      setActionError(err instanceof Error ? err.message : 'Failed to delete lesion');
    } finally {
      setBusy(false);
    }
  };

  const selectedImages: LesionImage[] = selected?.lesion.images ?? [];
  const currentImage = selectedImages[activeImgIndex] ?? null;
  const currentImageUrl = currentImage ? resolveImageUrl(currentImage) : null;

  return (
    <div className="catalog">
      {onBack && (
        <nav className="crumb-bar" aria-label="Breadcrumb">
          <button type="button" onClick={onBack} className="crumb-bar__link">
            ← My cases
          </button>
          <span className="crumb-bar__sep">/</span>
          <span className="crumb-bar__current">
            {data.title ?? data.citation}
            {data.year ? ` (${data.year})` : ''}
          </span>
        </nav>
      )}

      {/* Single Unified iCloud Header */}
      <div className="icloud-bar">
        <div className="icloud-bar__left">
          <div className="icloud-bar__title-row">
            <h1 className="icloud-bar__title">{data.title ?? data.citation}</h1>
            {data.year && <span className="icloud-pill">{data.year}</span>}
          </div>
          <p className="icloud-bar__sub">
            {data.authors ?? 'Authors not reported'} • {data.individuals.length}{' '}
            individuals • {filtered.length} of {entries.length} lesions
          </p>
        </div>

        <div className="icloud-bar__right">
          <input
            type="search"
            placeholder="Search..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="catalog__input"
          />

          <select
            aria-label="Filter by timing"
            value={timingFilter}
            onChange={(e) => setTimingFilter(e.target.value)}
            className="catalog__select"
          >
            <option value="all">All timings</option>
            <option value="antemortem">Antemortem</option>
            <option value="perimortem">Perimortem</option>
            <option value="postmortem">Postmortem</option>
          </select>

          {onRefresh && (
            <button type="button" className="btn" onClick={() => void onRefresh()}>
              Refresh
            </button>
          )}
        </div>
      </div>

      {/* iCloud Tile Grid */}
      <div className="catalog__grid">
        {filtered.map((entry) => {
          const { individual, lesion } = entry;
          const refCode = (lesion.case_ref ?? '').split('—')[0].trim();
          const coverUrl =
            lesion.images
              .map(resolveImageUrl)
              .find((u): u is string => Boolean(u)) ?? null;

          return (
            <button
              key={lesion.id}
              type="button"
              onClick={() => openEntry(entry)}
              className="tile"
            >
              <div className="tile__box">
                {coverUrl ? (
                  <SpecimenImage
                    src={coverUrl}
                    alt={`${lesion.bone ?? 'Specimen'} (${individual.label})`}
                    className="tile__img"
                  />
                ) : (
                  <div className="tile__fallback">
                    <span className="tile__ref">{refCode}</span>
                    <span className="tile__bone">{lesion.bone ?? 'Bone NR'}</span>
                    <span className="tile__ind">{individual.label}</span>
                  </div>
                )}

                <span
                  className={`tile__dot tile__dot--${lesion.timing ?? 'nr'}`}
                  title={lesion.timing ?? 'NR'}
                />

                {lesion.images.length > 1 && (
                  <span className="tile__count">{lesion.images.length}</span>
                )}
              </div>

              <span className="tile__label">
                {lesion.bone ?? 'Bone NR'} • {individual.label}
              </span>
              <span className="tile__sub">
                {refCode} • {lesion.timing ?? 'NR'}
              </span>
            </button>
          );
        })}
      </div>

      {/* Modal Inspector */}
      {selected && (
        <div className="modal-backdrop" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal__media">
              <div className="modal__preview">
                <SpecimenImage
                  src={currentImageUrl}
                  alt={currentImage?.figure_ref || selected.lesion.case_ref || 'Specimen'}
                />
              </div>

              {selectedImages.length > 1 && (
                <div className="modal__thumbs">
                  {selectedImages.map((img, idx) => {
                    const thumb = resolveImageUrl(img);
                    return (
                      <button
                        key={img.id}
                        type="button"
                        onClick={() => setActiveImgIndex(idx)}
                        className={`modal__thumb ${
                          idx === activeImgIndex ? 'modal__thumb--active' : ''
                        }`}
                      >
                        {thumb ? (
                          <img src={thumb} alt={img.figure_ref ?? 'Thumbnail'} />
                        ) : (
                          <span>N/A</span>
                        )}
                      </button>
                    );
                  })}
                </div>
              )}

              {currentImage && (
                <div className="modal__img-meta">
                  <div>
                    <strong>{currentImage.figure_ref || 'Specimen Image'}</strong>
                  </div>
                  <div className="catalog__meta">
                    {currentImage.view} • {currentImage.licence} • {currentImage.usable}
                  </div>
                  <div className="catalog__meta">
                    {currentImage.bucket}/{currentImage.object_key}
                  </div>
                </div>
              )}
            </div>

            <div className="modal__body">
              <div className="modal__scroll-content">
                <div className="modal__header">
                  <div>
                    <div className="catalog__meta">
                      Ind. {selected.individual.label} • ID: {selected.lesion.id}
                    </div>
                    <h2 className="catalog__title">{selected.lesion.case_ref}</h2>
                    <p className="catalog__meta">{selected.lesion.interpretation_text}</p>
                  </div>
                  <button type="button" onClick={closeModal} className="modal__close">
                    ✕
                  </button>
                </div>

                {actionError && <div className="modal__error">{actionError}</div>}

                {editingLesion && (
                  <div className="edit-form">
                    <div className="edit-form__row">
                      <label>
                        Bone
                        <input
                          type="text"
                          value={lesionDraft.bone ?? ''}
                          onChange={(e) =>
                            setLesionDraft((d) => ({ ...d, bone: e.target.value }))
                          }
                        />
                      </label>
                      <label>
                        Side
                        <input
                          type="text"
                          value={lesionDraft.side ?? ''}
                          onChange={(e) =>
                            setLesionDraft((d) => ({ ...d, side: e.target.value }))
                          }
                        />
                      </label>
                      <label>
                        Timing
                        <select
                          value={lesionDraft.timing ?? 'antemortem'}
                          onChange={(e) =>
                            setLesionDraft((d) => ({ ...d, timing: e.target.value }))
                          }
                        >
                          <option value="antemortem">antemortem</option>
                          <option value="perimortem">perimortem</option>
                          <option value="postmortem">postmortem</option>
                          <option value="NR">NR</option>
                        </select>
                      </label>
                    </div>

                    <div className="edit-form__row">
                      <label>
                        Trauma category
                        <input
                          type="text"
                          value={lesionDraft.trauma_category ?? ''}
                          onChange={(e) =>
                            setLesionDraft((d) => ({
                              ...d,
                              trauma_category: e.target.value,
                            }))
                          }
                        />
                      </label>
                      <label>
                        Lesion pattern
                        <input
                          type="text"
                          value={lesionDraft.lesion_pattern ?? ''}
                          onChange={(e) =>
                            setLesionDraft((d) => ({
                              ...d,
                              lesion_pattern: e.target.value,
                            }))
                          }
                        />
                      </label>
                    </div>

                    <label>
                      Interpretation
                      <textarea
                        rows={3}
                        value={lesionDraft.interpretation_text ?? ''}
                        onChange={(e) =>
                          setLesionDraft((d) => ({
                            ...d,
                            interpretation_text: e.target.value,
                          }))
                        }
                      />
                    </label>
                  </div>
                )}

                <div>
                  <h3 className="modal__heading">Individual</h3>
                  <dl className="fields-grid modal__section-box">
                    {Object.entries(selected.individual)
                      .filter(([k]) => k !== 'lesions')
                      .map(([k, v]) => (
                        <div key={k}>
                          <dt>{k}</dt>
                          <dd>{v === null ? 'null' : String(v)}</dd>
                        </div>
                      ))}
                  </dl>
                </div>

                <div>
                  <h3 className="modal__heading">Lesion Fields</h3>
                  <dl className="fields-grid modal__section-box">
                    {Object.entries(selected.lesion)
                      .filter(
                        ([k]) =>
                          ![
                            'id',
                            'individual_id',
                            'marks',
                            'measurements',
                            'observations',
                            'field_sources',
                            'images',
                          ].includes(k)
                      )
                      .map(([k, v]) => (
                        <div key={k}>
                          <dt>{k}</dt>
                          <dd>
                            {v === null
                              ? 'null'
                              : Array.isArray(v)
                              ? v.join(', ')
                              : String(v)}
                          </dd>
                        </div>
                      ))}
                  </dl>
                </div>

                <div className="edit-form__row">
                  <div>
                    <h3 className="modal__heading">
                      Marks ({selected.lesion.marks.length})
                    </h3>
                    <div className="catalog">
                      {selected.lesion.marks.map((mark) => (
                        <div key={mark.id} className="modal__section-box">
                          <div>
                            <strong>{mark.label}</strong>
                          </div>
                          <div className="catalog__meta">
                            Orientation: {mark.orientation_text ?? '—'} • Cross-section:{' '}
                            {mark.cross_section ?? '—'}
                          </div>
                          <div className="catalog__meta">
                            Floor: {mark.floor_text ?? '—'}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h3 className="modal__heading">
                      Measurements ({selected.lesion.measurements.length})
                    </h3>
                    <div className="modal__section-box">
                      {selected.lesion.measurements.map((m) => (
                        <div key={m.id} className="catalog__toolbar">
                          <span>
                            {m.quantity}
                            {m.note ? ` (${m.note})` : ''}
                          </span>
                          <strong>
                            {m.status === 'reported' && m.value !== null
                              ? `${m.value} ${m.unit}`
                              : `NR (${m.unit})`}
                          </strong>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="modal__heading">
                    Observations ({selected.lesion.observations.length})
                  </h3>
                  <dl className="fields-grid modal__section-box">
                    {selected.lesion.observations.map((o) => (
                      <div key={o.id}>
                        <dt>{o.feature}</dt>
                        <dd>
                          {o.status}
                          {o.certainty && o.certainty !== 'certain'
                            ? ` (${o.certainty})`
                            : ''}
                          {o.note && <div className="catalog__meta">{o.note}</div>}
                        </dd>
                      </div>
                    ))}
                  </dl>
                </div>

                <details>
                  <summary className="modal__heading">
                    Field sources ({selected.lesion.field_sources.length})
                  </summary>
                  <dl className="fields-grid modal__section-box">
                    {selected.lesion.field_sources.map((s) => (
                      <div key={s.id}>
                        <dt>{s.field}</dt>
                        <dd>
                          {s.basis ?? 'NR'}
                          {s.basis_text && (
                            <div className="catalog__meta">{s.basis_text}</div>
                          )}
                        </dd>
                      </div>
                    ))}
                  </dl>
                </details>
              </div>

              <div className="modal__footer">
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => handleDeleteLesion(selected.lesion.id)}
                  className="btn btn--danger"
                >
                  {busy ? 'Working...' : 'Delete lesion'}
                </button>

                <div className="modal__footer-actions">
                  {editingLesion ? (
                    <>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => {
                          setEditingLesion(false);
                          setActionError(null);
                        }}
                        className="btn"
                      >
                        Cancel
                      </button>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => handleSaveLesion(selected.lesion.id)}
                        className="btn btn--primary"
                      >
                        {busy ? 'Saving...' : 'Save changes'}
                      </button>
                    </>
                  ) : (
                    <button
                      type="button"
                      onClick={() => startEditLesion(selected.lesion)}
                      className="btn"
                    >
                      Edit lesion
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};