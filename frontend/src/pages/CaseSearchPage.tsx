import React, { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  searchApi,
  type LesionSearchHit,
  type LesionSearchParams,
} from '../api/search';
import { resolveImageUrl } from '../utils/resolveImageUrl';
import { SpecimenImage } from '../components/SpecimenImage';
import { LesionDetailDrawer } from '../components/LesionDetailDrawer';

const INITIAL_FILTERS: LesionSearchParams = {
  q: '',
  bone: '',
  side: '',
  portion: '',
  timing: '',
  trauma_category: '',
  trauma_subtype: '',
  lesion_pattern: '',
  timing_feature: '',
  limit: 30,
  offset: 0,
};

const BONE_OPTIONS = [
  'frontal',
  'parietal',
  'occipital',
  'temporal',
  'sphenoid',
  'zygomatic',
  'maxilla',
  'nasal',
  'mandible',
  'hyoid',
  'cervical vertebra',
  'thoracic vertebra',
  'lumbar vertebra',
  'sacrum',
  'coccyx',
  'rib',
  'sternum',
  'clavicle',
  'scapula',
  'humerus',
  'radius',
  'ulna',
  'carpal',
  'metacarpal',
  'hand phalanx',
  'os coxae',
  'femur',
  'patella',
  'tibia',
  'fibula',
  'tarsal',
  'metatarsal',
  'foot phalanx',
  'NR',
  'NA',
  'NE',
];

const SIDE_OPTIONS = [
  'left',
  'right',
  'midline',
  'bilateral',
  'NR',
  'NA',
  'NE',
];

const PORTION_OPTIONS = [
  'proximal epiphysis',
  'proximal metaphysis',
  'diaphysis proximal third',
  'diaphysis middle third',
  'diaphysis distal third',
  'diaphysis (unspecified)',
  'distal metaphysis',
  'distal epiphysis',
  'NR',
  'NA',
  'NE',
];

const TIMING_OPTIONS = [
  'antemortem',
  'perimortem',
  'postmortem',
  'uncertain',
  'NR',
  'NA',
  'NE',
];

const TRAUMA_CATEGORY_OPTIONS = [
  'blunt force',
  'sharp force',
  'sharp-blunt',
  'projectile',
  'stress fracture',
  'not trauma',
  'uncertain',
  'NR',
  'NA',
  'NE',
];

const TRAUMA_SUBTYPE_OPTIONS = [
  'cut (incised)',
  'stab/puncture',
  'stab-and-cut',
  'saw',
  'chop',
  'depressed fracture',
  'patterned depressed fracture',
  'spider-web fracture',
  'linear fracture',
  'comminuted fracture',
  'butterfly fracture',
  'parry fracture',
  'gunshot',
  'arrowhead',
  'spondylolysis',
  'other',
  'NR',
  'NA',
  'NE',
];

const LESION_PATTERN_OPTIONS = [
  'cut mark',
  'chop mark',
  'puncture',
  'depressed fracture',
  'linear fracture',
  'comminuted fracture',
  'radiating fracture',
  'concentric fracture',
  'penetrating defect',
  'projectile wound',
  'perforation',
  'other',
  'NR',
  'NA',
  'NE',
];

export const CaseSearchPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const activeLesionId = searchParams.get('lesion');

  const [filters, setFilters] = useState<LesionSearchParams>(() => ({
    ...INITIAL_FILTERS,
    q: searchParams.get('q') ?? '',
    bone: searchParams.get('bone') ?? '',
    side: searchParams.get('side') ?? '',
    portion: searchParams.get('portion') ?? '',
    timing: searchParams.get('timing') ?? '',
    trauma_category: searchParams.get('trauma_category') ?? '',
    trauma_subtype: searchParams.get('trauma_subtype') ?? '',
    lesion_pattern: searchParams.get('lesion_pattern') ?? '',
    timing_feature: searchParams.get('timing_feature') ?? '',
  }));

  const [qDraft, setQDraft] = useState(() => searchParams.get('q') ?? '');
  const [timingFeatureDraft, setTimingFeatureDraft] = useState(
    () => searchParams.get('timing_feature') ?? ''
  );

  const [results, setResults] = useState<LesionSearchHit[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const syncUrlParams = useCallback(
    (next: LesionSearchParams) => {
      const nextParams = new URLSearchParams();
      if (activeLesionId) nextParams.set('lesion', activeLesionId);
      (Object.entries(next) as [keyof LesionSearchParams, unknown][]).forEach(([k, v]) => {
        if (k !== 'limit' && k !== 'offset' && typeof v === 'string' && v.trim()) {
          nextParams.set(k, v.trim());
        }
      });
      setSearchParams(nextParams, { replace: true });
    },
    [activeLesionId, setSearchParams]
  );

  const updateFilter = useCallback(
    (key: keyof LesionSearchParams, value: string) => {
      setFilters((prev) => {
        const next: LesionSearchParams = { ...prev, [key]: value, offset: 0 };
        syncUrlParams(next);
        return next;
      });
    },
    [syncUrlParams]
  );

  useEffect(() => {
    const timer = window.setTimeout(() => {
      if (qDraft !== (filters.q ?? '')) {
        updateFilter('q', qDraft);
      }
    }, 250);
    return () => window.clearTimeout(timer);
  }, [qDraft, filters.q, updateFilter]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      if (timingFeatureDraft !== (filters.timing_feature ?? '')) {
        updateFilter('timing_feature', timingFeatureDraft);
      }
    }, 250);
    return () => window.clearTimeout(timer);
  }, [timingFeatureDraft, filters.timing_feature, updateFilter]);

  const runSearch = useCallback(async (params: LesionSearchParams) => {
    setLoading(true);
    setError(null);
    try {
      const data = await searchApi.searchLesions(params);
      setResults(data.items);
      setTotal(data.total);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to search published cases');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void runSearch(filters);
  }, [filters, runSearch]);

  const handleClearFilters = () => {
    setQDraft('');
    setTimingFeatureDraft('');
    setFilters(INITIAL_FILTERS);
    const nextParams = new URLSearchParams();
    if (activeLesionId) nextParams.set('lesion', activeLesionId);
    setSearchParams(nextParams, { replace: true });
  };

  const openLesion = (lesionId: string) => {
    const nextParams = new URLSearchParams(searchParams);
    nextParams.set('lesion', lesionId);
    setSearchParams(nextParams);
  };

  const closeLesion = () => {
    const nextParams = new URLSearchParams(searchParams);
    nextParams.delete('lesion');
    setSearchParams(nextParams);
  };

  const currentOffset = filters.offset ?? 0;
  const currentLimit = filters.limit ?? 30;

  return (
    <div className="cases-page search-page">
      <div className="icloud-bar">
        <div className="icloud-bar__left">
          <div className="icloud-bar__title-row">
            <h1 className="icloud-bar__title">Search Published Cases</h1>
            <span className="icloud-pill">{total} matches</span>
          </div>
          <p className="icloud-bar__sub">
            Search keywords (e.g. &ldquo;cut mark femur&rdquo;) and combine anatomical, timing, and trauma filters
          </p>
        </div>

        <div className="icloud-bar__right">
          <input
            type="search"
            aria-label="Keyword search"
            placeholder='Search keywords, e.g. "cut mark femur"...'
            value={qDraft}
            onChange={(e) => setQDraft(e.target.value)}
            className="catalog__input search-page__q"
          />
          <button type="button" className="btn" onClick={handleClearFilters}>
            Reset
          </button>
        </div>
      </div>

      <div className="search-filters">
        <label className="search-filters__item">
          <span>Bone</span>
          <select
            value={filters.bone ?? ''}
            onChange={(e) => updateFilter('bone', e.target.value)}
          >
            <option value="">Any bone</option>
            {BONE_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Side</span>
          <select
            value={filters.side ?? ''}
            onChange={(e) => updateFilter('side', e.target.value)}
          >
            <option value="">Any side</option>
            {SIDE_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Portion</span>
          <select
            value={filters.portion ?? ''}
            onChange={(e) => updateFilter('portion', e.target.value)}
          >
            <option value="">Any portion</option>
            {PORTION_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Timing</span>
          <select
            value={filters.timing ?? ''}
            onChange={(e) => updateFilter('timing', e.target.value)}
          >
            <option value="">Any timing</option>
            {TIMING_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Trauma Category</span>
          <select
            value={filters.trauma_category ?? ''}
            onChange={(e) => updateFilter('trauma_category', e.target.value)}
          >
            <option value="">Any category</option>
            {TRAUMA_CATEGORY_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Trauma Subtype</span>
          <select
            value={filters.trauma_subtype ?? ''}
            onChange={(e) => updateFilter('trauma_subtype', e.target.value)}
          >
            <option value="">Any subtype</option>
            {TRAUMA_SUBTYPE_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Lesion Pattern</span>
          <select
            value={filters.lesion_pattern ?? ''}
            onChange={(e) => updateFilter('lesion_pattern', e.target.value)}
          >
            <option value="">Any pattern</option>
            {LESION_PATTERN_OPTIONS.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        </label>

        <label className="search-filters__item">
          <span>Timing Feature</span>
          <input
            type="text"
            placeholder="e.g. callus, remodelling"
            value={timingFeatureDraft}
            onChange={(e) => setTimingFeatureDraft(e.target.value)}
          />
        </label>
      </div>

      {error && <div className="cases-state cases-state--error">{error}</div>}
      {loading && results.length === 0 && (
        <div className="cases-state">Searching published lesions...</div>
      )}
      {!loading && !error && results.length === 0 && (
        <div className="cases-state">No published lesions match the current query and filters.</div>
      )}

      <div className="search-results">
        {results.map((hit) => {
          const { lesion, publication } = hit;
          const thumb =
            hit.thumbnail_url ||
            lesion.images?.map(resolveImageUrl).find((u): u is string => Boolean(u)) ||
            null;

          return (
            <button
              key={lesion.id}
              type="button"
              onClick={() => openLesion(lesion.id)}
              className="search-result-card"
            >
              <div className="search-result-card__thumb">
                {thumb ? (
                  <SpecimenImage
                    src={thumb}
                    alt={`${lesion.bone ?? 'Specimen'} ${lesion.case_ref ?? ''}`}
                  />
                ) : (
                  <div className="tile__fallback">
                    <span className="tile__bone">{lesion.bone ?? 'Bone NR'}</span>
                    <span className="tile__ind">{hit.individual_label ?? 'Ind. NR'}</span>
                  </div>
                )}
              </div>

              <div className="search-result-card__body">
                <div className="search-result-card__top">
                  <span className="search-result-card__ref">
                    {lesion.case_ref ?? 'Case NR'}
                  </span>
                  {lesion.timing && (
                    <span className="icloud-pill">{lesion.timing}</span>
                  )}
                </div>

                <div className="search-result-card__fields">
                  <span>
                    <strong>Bone:</strong> {lesion.bone ?? '—'}
                  </span>
                  <span>
                    <strong>Side:</strong> {lesion.side ?? '—'}
                  </span>
                  <span>
                    <strong>Portion:</strong> {lesion.portion ?? '—'}
                  </span>
                  <span>
                    <strong>Category:</strong> {lesion.trauma_category ?? '—'}
                  </span>
                  <span>
                    <strong>Subtype:</strong> {lesion.trauma_subtype ?? '—'}
                  </span>
                  <span>
                    <strong>Pattern:</strong> {lesion.lesion_pattern ?? '—'}
                  </span>
                </div>

                {lesion.interpretation_text && (
                  <p className="search-result-card__note">
                    {lesion.interpretation_text}
                  </p>
                )}

                <div className="search-result-card__citation">
                  {publication.citation}
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {total > currentLimit && (
        <div className="search-pagination">
          <button
            type="button"
            className="btn"
            disabled={currentOffset === 0 || loading}
            onClick={() =>
              setFilters((p) => ({
                ...p,
                offset: Math.max(0, (p.offset ?? 0) - currentLimit),
              }))
            }
          >
            ← Previous
          </button>
          <span className="catalog__meta">
            Showing {currentOffset + 1}–{Math.min(total, currentOffset + results.length)} of{' '}
            {total}
          </span>
          <button
            type="button"
            className="btn"
            disabled={currentOffset + currentLimit >= total || loading}
            onClick={() =>
              setFilters((p) => ({
                ...p,
                offset: (p.offset ?? 0) + currentLimit,
              }))
            }
          >
            Next →
          </button>
        </div>
      )}

      {activeLesionId && (
        <LesionDetailDrawer lesionId={activeLesionId} onClose={closeLesion} />
      )}
    </div>
  );
};