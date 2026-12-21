import { useState } from 'react';
import type { MarkInput, MeasurementInput, UserLesion, Vocabularies } from '../api/userCases';
import { SpecimenImage } from '../components/SpecimenImage';
import { resolveImageUrl } from '../utils/resolveImageUrl';
import { labelFor, optionsFor } from './vocab';
import { MISSING_STATUSES } from './steps';

const notMissing = (vocabs: Vocabularies, vocab: string) =>
  optionsFor(vocabs, vocab).filter((o) => !MISSING_STATUSES.includes(o.value));

interface MeasurementsEditorProps {
  vocabs: Vocabularies;
  rows: MeasurementInput[];
  onChange: (rows: MeasurementInput[]) => void;
}

/** Typed measurements. An empty value is saved with a status (NR / NA / NE), never as 0. */
export function MeasurementsEditor({ vocabs, rows, onChange }: MeasurementsEditorProps) {
  const update = (i: number, patch: Partial<MeasurementInput>) =>
    onChange(rows.map((row, j) => (j === i ? { ...row, ...patch } : row)));

  return (
    <div className="measure-table">
      {rows.length > 0 && (
        <div className="measure-row measure-row--head" aria-hidden="true">
          <span>Quantity</span>
          <span>Value</span>
          <span>Unit</span>
          <span>Status</span>
          <span>Note</span>
          <span />
        </div>
      )}
      {rows.map((row, i) => (
        <div key={i} className="measure-row">
          <select
            aria-label="Quantity"
            className="catalog__select"
            value={row.quantity}
            onChange={(e) => update(i, { quantity: e.target.value })}
          >
            {notMissing(vocabs, 'quantity').map((o) => (
              <option key={o.value} value={o.value}>
                {o.name}
              </option>
            ))}
          </select>
          <input
            aria-label="Value"
            type="number"
            step="any"
            min={0}
            className="catalog__input"
            value={row.value ?? ''}
            onChange={(e) => {
              const value = e.target.value === '' ? null : e.target.value;
              update(i, { value, status: value === null ? (row.status === 'reported' ? 'NR' : row.status) : 'reported' });
            }}
          />
          <select
            aria-label="Unit"
            className="catalog__select"
            value={row.unit}
            onChange={(e) => update(i, { unit: e.target.value })}
          >
            {optionsFor(vocabs, 'measurement_unit').map((o) => (
              <option key={o.value} value={o.value}>
                {o.name}
              </option>
            ))}
          </select>
          {row.value === null ? (
            <select
              aria-label="Status"
              className="catalog__select"
              value={row.status}
              onChange={(e) => update(i, { status: e.target.value })}
            >
              {MISSING_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {labelFor(vocabs, 'measurement_status', s)}
                </option>
              ))}
            </select>
          ) : (
            <span className="measure-row__status">Measured</span>
          )}
          <input
            aria-label="Note"
            className="catalog__input"
            value={row.note ?? ''}
            onChange={(e) => update(i, { note: e.target.value || null })}
          />
          <button type="button" className="btn btn--danger" onClick={() => onChange(rows.filter((_, j) => j !== i))}>
            Remove
          </button>
        </div>
      ))}
      <button
        type="button"
        className="btn"
        onClick={() => onChange([...rows, { quantity: 'length', value: null, unit: 'mm', status: 'NR', note: null }])}
      >
        Add measurement
      </button>
    </div>
  );
}

interface MarksEditorProps {
  vocabs: Vocabularies;
  marks: MarkInput[];
  onChange: (marks: MarkInput[]) => void;
}

/** One card per cut or mark. A mark's own measurements and observations are kept as they are. */
export function MarksEditor({ vocabs, marks, onChange }: MarksEditorProps) {
  const update = (i: number, patch: Partial<MarkInput>) =>
    onChange(marks.map((mark, j) => (j === i ? { ...mark, ...patch } : mark)));

  return (
    <div className="marks">
      <h3 className="form-subhead">Individual marks</h3>
      {marks.length === 0 && <p className="form-muted">No marks described. Add one per cut, chop or puncture.</p>}
      {marks.map((mark, i) => (
        <div key={i} className="mark-card">
          <div className="form-grid">
            <div className="form-field">
              <label className="form-field__label" htmlFor={`mark-${i}-label`}>Label</label>
              <input
                id={`mark-${i}-label`}
                className="catalog__input"
                value={mark.label ?? ''}
                onChange={(e) => update(i, { label: e.target.value || null })}
              />
            </div>
            <div className="form-field">
              <label className="form-field__label" htmlFor={`mark-${i}-orientation`}>Orientation</label>
              <input
                id={`mark-${i}-orientation`}
                className="catalog__input"
                placeholder="e.g. oblique, superior to inferior"
                value={mark.orientation_text ?? ''}
                onChange={(e) => update(i, { orientation_text: e.target.value || null })}
              />
            </div>
            <div className="form-field">
              <label className="form-field__label" htmlFor={`mark-${i}-section`}>Cross-section</label>
              <select
                id={`mark-${i}-section`}
                className="catalog__select"
                value={mark.cross_section ?? ''}
                onChange={(e) => update(i, { cross_section: e.target.value || null })}
              >
                <option value="">Not answered</option>
                {optionsFor(vocabs, 'cross_section').map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="form-field">
              <label className="form-field__label" htmlFor={`mark-${i}-flaking`}>Flaking</label>
              <select
                id={`mark-${i}-flaking`}
                className="catalog__select"
                value={mark.flaking}
                onChange={(e) => update(i, { flaking: e.target.value })}
              >
                {optionsFor(vocabs, 'yes_no_nr').map((o) => (
                  <option key={o.value} value={o.value}>
                    {o.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="form-field form-field--wide">
              <span className="form-field__label">Margins</span>
              <div className="chip-group" role="group" aria-label="Margins">
                {notMissing(vocabs, 'margin').map((o) => {
                  const on = mark.margins?.includes(o.value) ?? false;
                  const next = on ? (mark.margins ?? []).filter((m) => m !== o.value) : [...(mark.margins ?? []), o.value];
                  return (
                    <button
                      key={o.value}
                      type="button"
                      className={`chip${on ? ' chip--on' : ''}`}
                      aria-pressed={on}
                      onClick={() => update(i, { margins: next.length ? next : null })}
                    >
                      {o.name}
                    </button>
                  );
                })}
              </div>
            </div>
            <div className="form-field form-field--wide">
              <label className="form-field__label" htmlFor={`mark-${i}-desc`}>Description</label>
              <textarea
                id={`mark-${i}-desc`}
                rows={2}
                className="catalog__input"
                value={mark.description_text ?? ''}
                onChange={(e) => update(i, { description_text: e.target.value || null })}
              />
            </div>
          </div>
          <button type="button" className="btn btn--danger" onClick={() => onChange(marks.filter((_, j) => j !== i))}>
            Remove mark
          </button>
        </div>
      ))}
      <button
        type="button"
        className="btn"
        onClick={() =>
          onChange([
            ...marks,
            {
              label: `S${String(marks.length + 1).padStart(2, '0')}`,
              orientation_text: null,
              cross_section: null,
              margins: null,
              flaking: 'NR',
              description_text: null,
              measurements: [],
              observations: [],
            },
          ])
        }
      >
        Add mark
      </button>
    </div>
  );
}

interface PhotoPanelProps {
  vocabs: Vocabularies;
  lesion: UserLesion;
  onUpload: (file: File, view: string) => Promise<void>;
  onDelete: (imageId: string) => Promise<void>;
}

/** Photos upload straight away; they are not part of the step's Save. */
export function PhotoPanel({ vocabs, lesion, onUpload, onDelete }: PhotoPanelProps) {
  const [view, setView] = useState('overview');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const run = async (action: () => Promise<void>) => {
    setBusy(true);
    setError(null);
    try {
      await action();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="photos">
      <h3 className="form-subhead">Photos</h3>
      <div className="photos__grid">
        {lesion.images.map((img) => (
          <figure key={img.id} className="photos__item">
            <SpecimenImage src={resolveImageUrl(img)} alt={`Lesion photo, ${img.view}`} className="photos__img" />
            <figcaption>
              {labelFor(vocabs, 'image_view', img.view)}
              <button type="button" className="btn btn--danger" disabled={busy} onClick={() => run(() => onDelete(img.id))}>
                Delete
              </button>
            </figcaption>
          </figure>
        ))}
        {lesion.images.length === 0 && <p className="form-muted">No photos yet.</p>}
      </div>
      <div className="photos__upload">
        <label className="form-field__label" htmlFor="photo-view">View</label>
        <select id="photo-view" className="catalog__select" value={view} onChange={(e) => setView(e.target.value)}>
          {notMissing(vocabs, 'image_view').map((o) => (
            <option key={o.value} value={o.value}>
              {o.name}
            </option>
          ))}
        </select>
        <label className="btn" aria-disabled={busy}>
          {busy ? 'Uploading…' : 'Upload photo'}
          <input
            type="file"
            accept="image/jpeg,image/png"
            hidden
            disabled={busy}
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = '';
              if (file) void run(() => onUpload(file, view));
            }}
          />
        </label>
      </div>
      {error && <p className="form-field__error" role="alert">{error}</p>}
    </div>
  );
}
