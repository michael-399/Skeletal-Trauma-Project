import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { userCasesApi, type UserCaseSummary } from '../api/userCases';
import { forgetSteps, lastStep } from '../form/progress';

/** The researcher's own cases: create, continue where they stopped, delete. */
export function MyCasesPage() {
  const navigate = useNavigate();
  const [cases, setCases] = useState<UserCaseSummary[] | null>(null);
  const [label, setLabel] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      setCases(await userCasesApi.list());
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load your cases');
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const create = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const created = await userCasesApi.create(label.trim());
      navigate(`/my-cases/${created.id}/step/1`);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to create the case');
      setBusy(false);
    }
  };

  const remove = async (c: UserCaseSummary) => {
    if (!window.confirm(`Delete "${c.label || 'Untitled case'}" ? This cannot be undone.`)) return;
    setError(null);
    try {
      await userCasesApi.remove(c.id);
      forgetSteps(c.id);
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to delete the case');
    }
  };

  return (
    <div className="cases-page">
      <div className="icloud-bar">
        <div className="icloud-bar__left">
          <div className="icloud-bar__title-row">
            <h1 className="icloud-bar__title">My cases</h1>
            {cases && <span className="icloud-pill">{cases.length} cases</span>}
          </div>
          <p className="icloud-bar__sub">Describe a lesion step by step, then compare it with published cases</p>
        </div>
        <form className="icloud-bar__right" onSubmit={create}>
          <input
            className="catalog__input"
            aria-label="New case label"
            placeholder="Label, e.g. Burial 12"
            value={label}
            onChange={(e) => setLabel(e.target.value)}
          />
          <button type="submit" className="btn btn--primary" disabled={busy}>
            {busy ? 'Creating…' : 'New case'}
          </button>
        </form>
      </div>

      {error && <p className="cases-state cases-state--error" role="alert">{error}</p>}
      {!cases && !error && <p className="cases-state">Loading…</p>}
      {cases?.length === 0 && <p className="cases-state">No cases yet. Create one to start a guided description.</p>}

      <ul className="case-list">
        {cases?.map((c) => (
          <li key={c.id} className="case-list__item">
            <div>
              <Link to={`/my-cases/${c.id}/step/${lastStep(c.id)}`} className="case-list__title">
                {c.label || 'Untitled case'}
              </Link>
              <span className="case-list__meta">
                {[c.site, c.country, c.chronology_text].filter(Boolean).join(' · ') || 'No site or period yet'}
              </span>
            </div>
            <div className="case-list__actions">
              <Link to={`/my-cases/${c.id}/step/${lastStep(c.id)}`} className="btn">
                Continue at step {lastStep(c.id)}
              </Link>
              <button type="button" className="btn btn--danger" onClick={() => void remove(c)}>
                Delete
              </button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
