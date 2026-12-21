import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ApiError } from '../api/client';
import {
  loadVocabularies,
  userCasesApi,
  type FieldValue,
  type MarkInput,
  type MeasurementInput,
  type ObservationInput,
  type SimilarityDraft,
  type UserCaseDetail,
  type UserLesion,
  type Vocabularies,
} from '../api/userCases';
import { MarksEditor, MeasurementsEditor, PhotoPanel } from '../form/editors';
import { FeatureGroupEditor, FieldControl } from '../form/fields';
import { STEP_GUIDES } from '../form/guide';
import { labelFor } from '../form/vocab';
import { forgetSteps, rememberStep } from '../form/progress';
import { SimilarCases } from '../form/SimilarCases';
import { STEPS, type StepDef } from '../form/steps';

/** Everything a step can edit, kept apart from the saved record until Save. */
interface Draft {
  values: Record<string, FieldValue>;
  observations: Record<string, string>;
  measurements: MeasurementInput[];
  marks: MarkInput[];
}

const stepFeatures = (step: StepDef) => step.featureGroups?.flatMap((g) => g.features) ?? [];

/** Field names a step saves, including the status that goes with each count. */
function stepKeys(step: StepDef): string[] {
  return step.fields.flatMap((f) => (f.kind === 'count' ? [f.name, `${f.name}_status`] : [f.name]));
}

const lesionObservations = (lesion: UserLesion) => lesion.observations.filter((o) => o.mark_id === null);

function draftFor(step: StepDef, record: UserCaseDetail, lesion: UserLesion): Draft {
  const source: Record<string, unknown> = step.target === 'case' ? record : lesion;
  const values: Record<string, FieldValue> = {};
  for (const key of stepKeys(step)) values[key] = (source[key] as FieldValue) ?? null;

  const features = new Set(stepFeatures(step));
  const observations: Record<string, string> = {};
  for (const o of lesionObservations(lesion)) if (features.has(o.feature)) observations[o.feature] = o.status;

  return {
    values,
    observations,
    measurements: lesion.measurements
      .filter((m) => m.mark_id === null)
      .map(({ quantity, value, unit, status, note }) => ({ quantity, value: value === null ? null : String(value), unit, status, note })),
    marks: lesion.marks.map((m) => ({
      label: m.label,
      orientation_text: m.orientation_text,
      cross_section: m.cross_section,
      margins: m.margins,
      flaking: m.flaking ?? 'NR',
      description_text: m.description_text,
      measurements: m.measurements.map(({ quantity, value, unit, status, note }) => ({ quantity, value, unit, status, note })),
      observations: m.observations.map(({ feature, status, certainty, note }) => ({ feature, status, certainty, note })),
    })),
  };
}

const same = (a: unknown, b: unknown) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);

/** The changes a PATCH must carry: only fields and lists that differ from the saved record. */
function changesFor(step: StepDef, draft: Draft, saved: Draft, lesion: UserLesion): Record<string, unknown> {
  const changes: Record<string, unknown> = {};
  for (const key of stepKeys(step)) {
    if (!same(draft.values[key], saved.values[key])) changes[key] = draft.values[key];
  }
  const sortedObs = (o: Record<string, string>) => Object.entries(o).sort(([a], [b]) => a.localeCompare(b));
  if (step.featureGroups && !same(sortedObs(draft.observations), sortedObs(saved.observations))) {
    const features = new Set(stepFeatures(step));
    const kept: ObservationInput[] = lesionObservations(lesion)
      .filter((o) => !features.has(o.feature))
      .map(({ feature, status, certainty, note }) => ({ feature, status, certainty, note }));
    const edited = Object.entries(draft.observations).map(([feature, status]) => ({ feature, status }));
    changes.observations = [...kept, ...edited];
  }
  if (step.extra === 'measurements' && !same(draft.measurements, saved.measurements)) {
    changes.measurements = draft.measurements;
  }
  if (step.extra === 'marks' && !same(draft.marks, saved.marks)) changes.marks = draft.marks;
  return changes;
}

const SIMILARITY_FIELDS = [
  'bone', 'portion', 'aspects', 'lesion_pattern', 'fracture_configuration', 'timing',
  'healing_present', 'healing_stage', 'trauma_category', 'trauma_subtype',
] as const;

/** The lesion as it looks on screen now: saved values with this step's unsaved edits on top. */
function similarityDraftFor(step: StepDef, draft: Draft, lesion: UserLesion): SimilarityDraft {
  const result: SimilarityDraft = {};
  const editing = step.target === 'lesion' ? draft.values : {};
  for (const field of SIMILARITY_FIELDS) {
    result[field] = field in editing ? editing[field] : ((lesion as unknown as Record<string, FieldValue>)[field] ?? null);
  }
  const features = new Set(stepFeatures(step));
  result.observations = [
    ...lesionObservations(lesion)
      .filter((o) => !features.has(o.feature))
      .map(({ feature, status }) => ({ feature, status })),
    ...Object.entries(draft.observations).map(([feature, status]) => ({ feature, status })),
  ];
  return result;
}

/** FastAPI validation errors as field -> message, plus anything not tied to one field. */
function readErrors(err: unknown): { fields: Record<string, string>; general: string | null } {
  if (err instanceof ApiError && Array.isArray(err.detail)) {
    const fields: Record<string, string> = {};
    const other: string[] = [];
    for (const item of err.detail as { loc?: unknown[]; msg?: string }[]) {
      const loc = item.loc ?? [];
      const msg = (item.msg ?? 'Invalid value').replace(/^Value error, /, '');
      if (loc.length === 2 && typeof loc[1] === 'string') fields[loc[1]] = msg;
      else other.push(msg);
    }
    return { fields, general: other.length ? other.join('; ') : null };
  }
  return { fields: {}, general: err instanceof Error ? err.message : 'Could not save this step' };
}

function displayValue(vocabs: Vocabularies, vocab: string | undefined, value: unknown): string {
  if (value === null || value === undefined || value === '') return '';
  if (Array.isArray(value)) return value.map((v) => labelFor(vocabs, vocab, String(v))).join(', ');
  return labelFor(vocabs, vocab, String(value));
}

export function CaseFormPage() {
  const { caseId = '', step: stepParam } = useParams();
  const navigate = useNavigate();
  const stepNo = Math.min(Math.max(Number(stepParam) || 1, 1), STEPS.length);
  const step = STEPS[stepNo - 1];

  const [vocabs, setVocabs] = useState<Vocabularies | null>(null);
  const [record, setRecord] = useState<UserCaseDetail | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [errors, setErrors] = useState<{ fields: Record<string, string>; general: string | null }>({ fields: {}, general: null });
  const [toast, setToast] = useState<{ text: string; error?: boolean } | null>(null);
  const [publishing, setPublishing] = useState(false);

  const lesion = record?.lesions[0] ?? null;
  const saved = useMemo(() => (record && lesion ? draftFor(step, record, lesion) : null), [step, record, lesion]);
  const changes = useMemo(
    () => (draft && saved && lesion ? changesFor(step, draft, saved, lesion) : {}),
    [step, draft, saved, lesion],
  );
  const dirty = Object.keys(changes).length > 0;
  const similarityDraft = useMemo(
    () => (draft && lesion ? similarityDraftFor(step, draft, lesion) : null),
    [step, draft, lesion],
  );

  // A save confirmation stays on screen for a few seconds.
  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 3000);
    return () => window.clearTimeout(timer);
  }, [toast]);

  useEffect(() => {
    let cancelled = false;
    Promise.all([loadVocabularies(), userCasesApi.get(caseId)])
      .then(([v, r]) => {
        if (cancelled) return;
        setVocabs(v);
        setRecord(r);
      })
      .catch((err: unknown) => !cancelled && setLoadError(err instanceof Error ? err.message : 'Failed to load the case'));
    return () => {
      cancelled = true;
    };
  }, [caseId]);

  // Start each step from the saved record.
  useEffect(() => {
    setDraft(saved);
    setErrors({ fields: {}, general: null });
    // Only when the step or the case changes, not after every save of the same step.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [stepNo, record?.id]);

  useEffect(() => {
    if (caseId) rememberStep(caseId, stepNo);
  }, [caseId, stepNo]);

  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [dirty]);

  /** Saves this step's changes; `announce` shows a confirmation even when nothing changed. */
  const save = useCallback(async (announce = false): Promise<boolean> => {
    if (!record || !lesion) return false;
    if (!dirty) {
      if (announce) setToast({ text: 'Everything on this step is already saved' });
      return true;
    }
    setSaving(true);
    setErrors({ fields: {}, general: null });
    try {
      let next: UserCaseDetail;
      if (step.target === 'case') {
        next = await userCasesApi.update(record.id, changes);
      } else {
        const updated = await userCasesApi.updateLesion(lesion.id, changes);
        next = { ...record, lesions: record.lesions.map((l) => (l.id === updated.id ? updated : l)) };
      }
      setRecord(next);
      // Re-read the draft from what the server stored (e.g. normalised numbers).
      setDraft(draftFor(step, next, next.lesions[0] ?? lesion));
      setToast({ text: `Progress saved: ${step.title}` });
      return true;
    } catch (err: unknown) {
      setErrors(readErrors(err));
      setToast({ text: 'Not saved: check the highlighted fields', error: true });
      return false;
    } finally {
      setSaving(false);
    }
  }, [record, lesion, dirty, step, changes]);

  const goTo = async (n: number) => {
    if (await save()) navigate(`/my-cases/${caseId}/step/${n}`);
  };

  const refresh = async () => setRecord(await userCasesApi.get(caseId));

  const publish = async () => {
    if (!record) return;
    const ok = window.confirm(
      'Publish this case? It moves to Publications, where it appears in search and similar-case lists, and leaves My cases.',
    );
    if (!ok || !(await save())) return;
    setPublishing(true);
    try {
      const { publication_id } = await userCasesApi.publish(record.id);
      forgetSteps(record.id);
      navigate(`/cases?pub=${publication_id}`);
    } catch (err: unknown) {
      setToast({ text: `Not published: ${err instanceof Error ? err.message : 'unknown error'}`, error: true });
      setPublishing(false);
    }
  };

  const setValue = (name: string, value: FieldValue) =>
    setDraft((d) => (d ? { ...d, values: { ...d.values, [name]: value } } : d));

  if (loadError) {
    return (
      <div className="cases-page">
        <p className="cases-state cases-state--error" role="alert">{loadError}</p>
        <Link to="/my-cases">Back to my cases</Link>
      </div>
    );
  }
  if (!record || !vocabs || !draft || !similarityDraft) return <p className="cases-state">Loading…</p>;
  if (!lesion) {
    return (
      <div className="cases-page">
        <p className="cases-state cases-state--error">This case has no lesion to describe. Create a new case from My cases.</p>
        <Link to="/my-cases">Back to my cases</Link>
      </div>
    );
  }

  return (
    <div className={`case-form${step.extra === 'review' ? ' case-form--review' : ''}`}>
      <nav className="stepper" aria-label="Form steps">
        <Link to="/my-cases" className="stepper__back">← My cases</Link>
        <p className="stepper__case">{record.label || 'Untitled case'}</p>
        <ol>
          {STEPS.map((s, i) => {
            const n = i + 1;
            const state = n === stepNo ? 'active' : 'other';
            return (
              <li key={s.key}>
                <button
                  type="button"
                  className={`stepper__item stepper__item--${state}`}
                  aria-current={n === stepNo ? 'step' : undefined}
                  onClick={() => void goTo(n)}
                  disabled={saving}
                >
                  <span className="stepper__num">{n}</span>
                  {s.title}
                </button>
              </li>
            );
          })}
        </ol>
      </nav>

      <section className="form-panel" aria-labelledby="step-title">
        <header className="form-panel__head">
          <p className="form-muted">Step {stepNo} of {STEPS.length}</p>
          <h1 id="step-title" className="form-panel__title">{step.title}</h1>
        </header>

        <aside className="guide" aria-label="Guidance for this step">
          <p className="guide__lead">{step.help}</p>
          {STEP_GUIDES[step.key] && (
            <details className="guide__more" open>
              <summary>How to fill this step</summary>
              <ul>
                {STEP_GUIDES[step.key].map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
            </details>
          )}
        </aside>

        {step.fields.length > 0 && (
          <div className="form-grid">
            {step.fields.map((field) => (
              <FieldControl
                key={field.name}
                field={field}
                vocabs={vocabs}
                values={draft.values}
                error={errors.fields[field.name] ?? errors.fields[`${field.name}_status`]}
                onChange={setValue}
              />
            ))}
          </div>
        )}

        {step.featureGroups?.map((group) => (
          <FeatureGroupEditor
            key={group.title}
            title={group.title}
            features={group.features}
            statuses={draft.observations}
            onChange={(feature, status) =>
              setDraft((d) => {
                if (!d) return d;
                const observations = { ...d.observations };
                if (status) observations[feature] = status;
                else delete observations[feature];
                return { ...d, observations };
              })
            }
          />
        ))}

        {step.extra === 'photos' && (
          <PhotoPanel
            vocabs={vocabs}
            lesion={lesion}
            onUpload={async (file, view) => {
              await userCasesApi.uploadImage(record.id, lesion.id, file, view);
              await refresh();
            }}
            onDelete={async (imageId) => {
              await userCasesApi.deleteImage(imageId);
              await refresh();
            }}
          />
        )}
        {step.extra === 'marks' && (
          <MarksEditor vocabs={vocabs} marks={draft.marks} onChange={(marks) => setDraft((d) => (d ? { ...d, marks } : d))} />
        )}
        {step.extra === 'measurements' && (
          <MeasurementsEditor
            vocabs={vocabs}
            rows={draft.measurements}
            onChange={(measurements) => setDraft((d) => (d ? { ...d, measurements } : d))}
          />
        )}
        {step.extra === 'review' && (
          <>
            <Summary record={record} lesion={lesion} vocabs={vocabs} onEdit={(n) => void goTo(n)} />
            <SimilarCases draft={similarityDraft} />
          </>
        )}

        {errors.general && <p className="form-field__error" role="alert">{errors.general}</p>}

        <footer className="form-panel__foot">
          <span className={`save-state${dirty ? ' save-state--dirty' : ''}`}>
            {saving ? 'Saving…' : dirty ? 'Unsaved changes' : 'All changes saved'}
          </span>
          <div className="form-panel__actions">
            {stepNo > 1 && (
              <button type="button" className="btn" disabled={saving} onClick={() => void goTo(stepNo - 1)}>
                Back
              </button>
            )}
            <button type="button" className="btn" disabled={saving} onClick={() => void save(true)}>
              {saving ? 'Saving…' : 'Save'}
            </button>
            {stepNo < STEPS.length ? (
              <button type="button" className="btn btn--primary" disabled={saving} onClick={() => void goTo(stepNo + 1)}>
                Save and next
              </button>
            ) : (
              <button type="button" className="btn btn--primary" disabled={saving || publishing} onClick={() => void publish()}>
                {publishing ? 'Publishing…' : 'Publish to Publications'}
              </button>
            )}
          </div>
        </footer>
      </section>

      {step.extra !== 'review' && (
        <aside className="case-form__similar">
          <SimilarCases draft={similarityDraft} compact />
        </aside>
      )}

      <div className="toast-region" role="status" aria-live="polite">
        {toast && <p className={`toast${toast.error ? ' toast--error' : ''}`}>{toast.error ? '' : '✓ '}{toast.text}</p>}
      </div>
    </div>
  );
}

interface SummaryProps {
  record: UserCaseDetail;
  lesion: UserLesion;
  vocabs: Vocabularies;
  onEdit: (step: number) => void;
}

/** Read-only overview of what has been entered, with a link back to each step. */
function Summary({ record, lesion, vocabs, onEdit }: SummaryProps) {
  const obsByFeature = new Map(lesionObservations(lesion).map((o) => [o.feature, o.status]));
  return (
    <div className="summary">
      {STEPS.slice(0, -1).map((step, i) => {
        const source: Record<string, unknown> = step.target === 'case' ? record : lesion;
        const rows = step.fields
          .map((f) => {
            let shown = displayValue(vocabs, f.vocab, source[f.name]);
            if (!shown && f.kind === 'count' && source[`${f.name}_status`] !== 'reported') {
              shown = displayValue(vocabs, 'measurement_status', source[`${f.name}_status`]);
            }
            return [f.label, shown] as const;
          })
          .filter(([, v]) => v);
        const features = stepFeatures(step)
          .filter((f) => obsByFeature.has(f))
          .map((f) => `${f}: ${labelFor(vocabs, 'observation_status', obsByFeature.get(f) ?? '')}`);
        const extras: string[] = [];
        if (step.extra === 'photos') extras.push(`${lesion.images.length} photo(s)`);
        if (step.extra === 'marks' && lesion.marks.length) extras.push(`${lesion.marks.length} mark(s) described`);
        if (step.extra === 'measurements') {
          lesion.measurements
            .filter((m) => m.mark_id === null)
            .forEach((m) =>
              extras.push(
                `${labelFor(vocabs, 'quantity', m.quantity)}: ${m.value !== null ? `${m.value} ${m.unit}` : labelFor(vocabs, 'measurement_status', m.status)}`,
              ),
            );
        }
        return (
          <div key={step.key} className="summary__block">
            <div className="summary__head">
              <h3>{step.title}</h3>
              <button type="button" className="btn" onClick={() => onEdit(i + 1)}>
                Edit
              </button>
            </div>
            {rows.length + features.length + extras.length === 0 ? (
              <p className="form-muted">Nothing entered.</p>
            ) : (
              <dl className="summary__list">
                {rows.map(([k, v]) => (
                  <div key={k}>
                    <dt>{k}</dt>
                    <dd>{v}</dd>
                  </div>
                ))}
                {features.length > 0 && (
                  <div>
                    <dt>Observations</dt>
                    <dd>{features.join('; ')}</dd>
                  </div>
                )}
                {extras.length > 0 && (
                  <div>
                    <dt>Also</dt>
                    <dd>{extras.join('; ')}</dd>
                  </div>
                )}
              </dl>
            )}
          </div>
        );
      })}
    </div>
  );
}
