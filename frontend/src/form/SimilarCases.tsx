import { useEffect, useState } from 'react';
import { userCasesApi, type SimilarityDraft, type SimilarLesionsResponse } from '../api/userCases';
import { LesionDetailDrawer } from '../components/LesionDetailDrawer';
import { SpecimenImage } from '../components/SpecimenImage';

const FIELD_LABELS: Record<string, string> = {
  trauma_category: 'category',
  trauma_subtype: 'subtype',
  lesion_pattern: 'pattern',
  healing_present: 'healing',
  healing_stage: 'healing stage',
  fracture_configuration: 'fracture configuration',
};

/** Wait this long after the last edit before asking the server again. */
const REFRESH_DELAY_MS = 400;

interface SimilarCasesProps {
  /** The lesion as currently on screen, saved or not. */
  draft: SimilarityDraft;
  /** Narrow sidebar version shown beside the form steps. */
  compact?: boolean;
}

/**
 * Published lesions ranked by the answers given so far (FR-23), refreshed as the
 * user edits, optionally narrowed by keywords (FR-20). A card opens the full record.
 */
export function SimilarCases({ draft, compact = false }: SimilarCasesProps) {
  const [keyword, setKeyword] = useState('');
  const [data, setData] = useState<SimilarLesionsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [openId, setOpenId] = useState<string | null>(null);

  // Re-run when the answers or keywords change, not on every re-render.
  const request = JSON.stringify({ draft, keyword: keyword.trim() });

  useEffect(() => {
    let cancelled = false;
    const { draft: body, keyword: q } = JSON.parse(request) as { draft: SimilarityDraft; keyword: string };
    const timer = window.setTimeout(() => {
      setLoading(true);
      userCasesApi
        .similarToDraft(body, q, compact ? 5 : 10)
        .then((res) => {
          if (cancelled) return;
          setData(res);
          setError(null);
        })
        .catch((err: unknown) => !cancelled && setError(err instanceof Error ? err.message : 'Failed to load similar cases'))
        .finally(() => !cancelled && setLoading(false));
    }, REFRESH_DELAY_MS);
    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [request, compact]);

  return (
    <section className={`similar${compact ? ' similar--compact' : ''}`} aria-labelledby="similar-title" aria-busy={loading}>
      <div className="similar__head">
        <h2 id="similar-title" className="form-subhead">Similar published cases</h2>
        {data && (
          <span className="icloud-pill">
            {data.items.length} of {data.compared}
          </span>
        )}
      </div>
      <p className="form-muted">Updates as you answer. Only the fields you answered count.</p>
      <input
        type="search"
        className="catalog__input similar__search"
        placeholder="Narrow by keyword, e.g. sword, cranium"
        aria-label="Narrow similar cases by keyword"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      {error && <p className="cases-state cases-state--error">{error}</p>}
      {!data && !error && <p className="form-muted">Comparing with published lesions…</p>}
      {data && data.items.length === 0 && (
        <p className="form-muted">
          {keyword.trim()
            ? 'No published lesion matches these keywords.'
            : 'No match yet. Bone, timing and trauma category count the most.'}
        </p>
      )}
      <ol className={`similar__list${loading && data ? ' similar__list--stale' : ''}`}>
        {data?.items.map((hit) => (
          <li key={hit.lesion.id}>
            <button type="button" className="similar-card" onClick={() => setOpenId(hit.lesion.id)}>
              <span className="similar-card__thumb">
                <SpecimenImage src={hit.thumbnail_url} alt={`Published lesion ${hit.lesion.case_ref ?? ''}`} />
              </span>
              <span className="similar-card__body">
                <span className="similar-card__title">
                  {[hit.lesion.side, hit.lesion.bone].filter((v) => v && v !== 'NR').join(' ') || 'Lesion'}
                  {hit.lesion.trauma_subtype && hit.lesion.trauma_subtype !== 'NR' ? ` · ${hit.lesion.trauma_subtype}` : ''}
                </span>
                <span className="similar-card__cite">
                  {hit.publication.citation}
                  {hit.lesion.case_ref ? ` · ${hit.lesion.case_ref}` : ''}
                </span>
                {!compact && (
                  <span className="chip-group">
                    {hit.matched_fields.map((f) => (
                      <span key={f} className="chip chip--match">
                        {FIELD_LABELS[f] ?? f}
                      </span>
                    ))}
                  </span>
                )}
              </span>
              <span
                className="similar-card__score"
                aria-label={`Score ${Math.round(hit.score * 100)} percent`}
                title={compact ? `Matched: ${hit.matched_fields.map((f) => FIELD_LABELS[f] ?? f).join(', ') || 'keywords only'}` : undefined}
              >
                <strong>{Math.round(hit.score * 100)}%</strong>
                <span className="score-bar">
                  <span className="score-bar__fill" style={{ width: `${hit.score * 100}%` }} />
                </span>
              </span>
            </button>
          </li>
        ))}
      </ol>
      {openId && <LesionDetailDrawer lesionId={openId} onClose={() => setOpenId(null)} />}
    </section>
  );
}
