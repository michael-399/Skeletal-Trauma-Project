import type { FieldValue, Vocabularies, VocabularyOption } from '../api/userCases';
import { definitionOf, FEATURE_DEFINITIONS } from './guide';
import { labelFor, optionsFor } from './vocab';
import { MISSING_STATUSES, type FieldDef } from './steps';

/** Trauma subtypes that fit the chosen category, plus "other" and the missing codes. */
function subtypeOptions(vocabs: Vocabularies, category: FieldValue): VocabularyOption[] {
  const all = optionsFor(vocabs, 'trauma_subtype');
  const allowed = typeof category === 'string' ? vocabs.hierarchies.trauma_subtype_by_category?.[category] : undefined;
  if (!allowed) return all;
  const keep = new Set([...allowed, 'other', ...MISSING_STATUSES]);
  return all.filter((o) => keep.has(o.value));
}

interface FieldControlProps {
  field: FieldDef;
  vocabs: Vocabularies;
  values: Record<string, FieldValue>;
  error?: string;
  onChange: (name: string, value: FieldValue) => void;
}

export function FieldControl({ field, vocabs, values, error, onChange }: FieldControlProps) {
  const id = `field-${field.name}`;
  const value = values[field.name] ?? null;
  const wide = field.kind === 'longtext' || field.kind === 'multi';
  const options =
    field.name === 'trauma_subtype'
      ? subtypeOptions(vocabs, values.trauma_category ?? null)
      : optionsFor(vocabs, field.vocab);

  let control;
  switch (field.kind) {
    case 'select':
      control = (
        <select
          id={id}
          className="catalog__select"
          value={typeof value === 'string' ? value : ''}
          onChange={(e) => onChange(field.name, e.target.value || null)}
        >
          <option value="">Not answered</option>
          {options.map((o) => (
            <option key={o.value} value={o.value} title={definitionOf(field.vocab, o.value)}>
              {o.name}
            </option>
          ))}
        </select>
      );
      break;
    case 'multi': {
      const selected = Array.isArray(value) ? value : [];
      const toggle = (v: string) => {
        const next = selected.includes(v) ? selected.filter((s) => s !== v) : [...selected, v];
        onChange(field.name, next.length ? next : null);
      };
      control = (
        <div className="chip-group" role="group" aria-labelledby={`${id}-label`}>
          {options.map((o) => (
            <button
              key={o.value}
              type="button"
              className={`chip${selected.includes(o.value) ? ' chip--on' : ''}`}
              aria-pressed={selected.includes(o.value)}
              title={definitionOf(field.vocab, o.value)}
              onClick={() => toggle(o.value)}
            >
              {o.name}
            </button>
          ))}
        </div>
      );
      break;
    }
    case 'longtext':
      control = (
        <textarea
          id={id}
          className="catalog__input"
          rows={3}
          value={typeof value === 'string' ? value : ''}
          onChange={(e) => onChange(field.name, e.target.value || null)}
        />
      );
      break;
    case 'count': {
      const statusKey = `${field.name}_status`;
      const status = values[statusKey];
      control = (
        <div className="count-field">
          <input
            id={id}
            type="number"
            min={0}
            step={1}
            className="catalog__input"
            value={typeof value === 'number' ? value : ''}
            onChange={(e) => {
              const n = e.target.value === '' ? null : Math.max(0, Math.trunc(Number(e.target.value)));
              onChange(field.name, n);
              onChange(statusKey, n === null ? 'NR' : 'reported');
            }}
          />
          {typeof value !== 'number' && (
            <select
              aria-label={`${field.label} status`}
              className="catalog__select"
              value={typeof status === 'string' && status !== 'reported' ? status : 'NR'}
              onChange={(e) => onChange(statusKey, e.target.value)}
            >
              {MISSING_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {labelFor(vocabs, 'measurement_status', s)}
                </option>
              ))}
            </select>
          )}
        </div>
      );
      break;
    }
    default:
      control = (
        <input
          id={id}
          type="text"
          className="catalog__input"
          value={typeof value === 'string' ? value : ''}
          onChange={(e) => onChange(field.name, e.target.value || null)}
        />
      );
  }

  // Explain the chosen term(s) right under the control.
  const chosen = Array.isArray(value) ? value : typeof value === 'string' ? [value] : [];
  const definitions = chosen
    .map((v) => [labelFor(vocabs, field.vocab, v), definitionOf(field.vocab, v)] as const)
    .filter((pair): pair is readonly [string, string] => Boolean(pair[1]));

  return (
    <div className={`form-field${wide ? ' form-field--wide' : ''}`}>
      <label id={`${id}-label`} htmlFor={field.kind === 'multi' ? undefined : id} className="form-field__label">
        {field.label}
      </label>
      {control}
      {field.hint && <span className="form-field__hint">{field.hint}</span>}
      {definitions.map(([term, text]) => (
        <span key={term} className="form-field__def">
          <strong>{term}:</strong> {text}
        </span>
      ))}
      {error && (
        <span className="form-field__error" role="alert">
          {error}
        </span>
      )}
    </div>
  );
}

const OBSERVATION_CHOICES = [
  { value: 'present', label: 'Present' },
  { value: 'absent', label: 'Absent' },
  { value: 'NE', label: 'Not assessable' },
];

interface FeatureGroupProps {
  title: string;
  features: string[];
  statuses: Record<string, string>;
  onChange: (feature: string, status: string | null) => void;
}

/** Present / absent / not assessable for each feature; clicking the chosen one clears it. */
export function FeatureGroupEditor({ title, features, statuses, onChange }: FeatureGroupProps) {
  return (
    <fieldset className="feature-group">
      <legend>{title}</legend>
      {features.map((feature) => (
        <div key={feature} className="feature-row">
          <span className="feature-row__name">
            {feature}
            {FEATURE_DEFINITIONS[feature] && <small className="feature-row__def">{FEATURE_DEFINITIONS[feature]}</small>}
          </span>
          <div className="segmented" role="radiogroup" aria-label={feature}>
            {OBSERVATION_CHOICES.map((choice) => {
              const on = statuses[feature] === choice.value;
              return (
                <button
                  key={choice.value}
                  type="button"
                  role="radio"
                  aria-checked={on}
                  className={`segmented__opt${on ? ' segmented__opt--on' : ''}`}
                  onClick={() => onChange(feature, on ? null : choice.value)}
                >
                  {choice.label}
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </fieldset>
  );
}
