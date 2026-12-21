// Guided form: one step per category of the experts' schema (docs/data-schema.md, 4.3).
// Every field names the vocabulary it takes its options from (GET /api/v1/vocabularies).

export type FieldKind = 'select' | 'multi' | 'text' | 'longtext' | 'count';

export interface FieldDef {
  /** Attribute on the case (step 1) or on the lesion (other steps). */
  name: string;
  label: string;
  kind: FieldKind;
  vocab?: string;
  hint?: string;
}

/** Observation features scored present / absent / not assessable in a step. */
export interface FeatureGroup {
  title: string;
  features: string[];
}

export type StepExtra = 'photos' | 'marks' | 'measurements' | 'review';

export interface StepDef {
  key: string;
  title: string;
  /** Short guidance shown above the fields (FR-12). */
  help: string;
  /** 'case' fields are saved on the case, the rest on its lesion. */
  target: 'case' | 'lesion';
  fields: FieldDef[];
  featureGroups?: FeatureGroup[];
  extra?: StepExtra;
}

export const STEPS: StepDef[] = [
  {
    key: 'individual',
    title: 'Case and individual',
    help: 'Who and where the remains come from. Leave a field empty if you have not looked at it yet; choose Not reported when the source is silent.',
    target: 'case',
    fields: [
      { name: 'label', label: 'Case label', kind: 'text', hint: 'Your own reference, e.g. a burial or inventory number' },
      { name: 'sex', label: 'Sex', kind: 'select', vocab: 'sex' },
      { name: 'age_category', label: 'Age category', kind: 'select', vocab: 'age_category' },
      { name: 'age_text', label: 'Age as written', kind: 'text', hint: 'e.g. 20-35 years' },
      { name: 'site', label: 'Site', kind: 'text' },
      { name: 'country', label: 'Country', kind: 'text' },
      { name: 'chronology_text', label: 'Chronology', kind: 'text', hint: 'e.g. 5th-3rd century BC' },
      { name: 'other_trauma', label: 'Other trauma in the same individual', kind: 'longtext' },
    ],
  },
  {
    key: 'location',
    title: 'Anatomical location',
    help: 'Which bone and where on it. Several aspects can apply, e.g. posterior and medial.',
    target: 'lesion',
    fields: [
      { name: 'bone', label: 'Bone', kind: 'select', vocab: 'bone' },
      { name: 'side', label: 'Side', kind: 'select', vocab: 'side' },
      { name: 'element_text', label: 'Element as written', kind: 'text', hint: 'e.g. L3 vertebra, right lamina' },
      { name: 'portion', label: 'Portion', kind: 'select', vocab: 'portion' },
      { name: 'aspects', label: 'Aspects', kind: 'multi', vocab: 'aspect' },
      { name: 'joint_involvement', label: 'Joint involvement', kind: 'select', vocab: 'yes_no_nr' },
      { name: 'location_text', label: 'Location notes', kind: 'longtext' },
    ],
  },
  {
    key: 'documentation',
    title: 'Documentation',
    help: 'How the lesion was examined, and photos of it. Photos with a scale bar are the most useful for comparison.',
    target: 'lesion',
    fields: [
      { name: 'examination_methods', label: 'Examination methods', kind: 'multi', vocab: 'examination_method' },
      { name: 'record_basis', label: 'This record is based on', kind: 'multi', vocab: 'record_basis' },
      { name: 'preservation_text', label: 'Preservation of the specimen', kind: 'longtext' },
    ],
    extra: 'photos',
  },
  {
    key: 'morphology',
    title: 'Lesion morphology',
    help: 'What the lesion looks like. Describe each cut or mark separately below if there is more than one.',
    target: 'lesion',
    fields: [
      { name: 'lesion_pattern', label: 'Lesion pattern', kind: 'select', vocab: 'lesion_pattern' },
      { name: 'mark_count', label: 'Number of marks', kind: 'count' },
      { name: 'event_count', label: 'Number of traumatic events', kind: 'count' },
      { name: 'fragmentation', label: 'Fragmentation', kind: 'select', vocab: 'yes_no_nr' },
      { name: 'deformation', label: 'Plastic deformation', kind: 'select', vocab: 'yes_no_nr' },
      { name: 'fracture_completeness', label: 'Fracture completeness', kind: 'select', vocab: 'fracture_completeness' },
      { name: 'fracture_configuration', label: 'Fracture configuration', kind: 'multi', vocab: 'fracture_configuration' },
      { name: 'fracture_mechanism', label: 'Fracture mechanism', kind: 'select', vocab: 'fracture_mechanism' },
      { name: 'morphology_text', label: 'Morphology notes', kind: 'longtext' },
    ],
    featureGroups: [
      {
        title: 'Morphological features',
        features: [
          'visible cut marks', 'visible fracture line', 'associated fracture lines', 'impaction',
          'crushing', 'hinging', 'peeling', 'segmental fracture', 'colour differences',
        ],
      },
    ],
    extra: 'marks',
  },
  {
    key: 'measurements',
    title: 'Measurements',
    help: 'Type measurements in millimetres (angles in degrees). Leave the value empty and pick a status when it cannot be measured.',
    target: 'lesion',
    fields: [],
    extra: 'measurements',
  },
  {
    key: 'timing',
    title: 'Timing and healing',
    help: 'Antemortem: healing or remodelling shows the injury happened during life. Perimortem: fresh-bone features with no healing. Postmortem: damage after death, e.g. lighter-coloured margins. No visible healing alone does not prove perimortem timing.',
    target: 'lesion',
    fields: [
      { name: 'timing', label: 'Timing', kind: 'select', vocab: 'timing' },
      { name: 'timing_certainty', label: 'Certainty of timing', kind: 'select', vocab: 'certainty' },
      { name: 'healing_present', label: 'Healing present', kind: 'select', vocab: 'yes_no_nr' },
      { name: 'healing_stage', label: 'Healing stage', kind: 'select', vocab: 'healing_stage', hint: 'Stages after Scianò et al. (2020)' },
      { name: 'complications_text', label: 'Complications', kind: 'longtext' },
    ],
    featureGroups: [
      {
        title: 'Perimortem evidence',
        features: [
          'irregular edges', 'cortical flakes along margins', 'smoothed margins', 'radiating fractures',
          'concentric fractures', 'staining preserved along margins',
        ],
      },
      {
        title: 'Postmortem evidence',
        features: ['lighter-coloured margins', 'regular fragments', 'gnawing / carnivore punctures', 'other taphonomic evidence'],
      },
      { title: 'Antemortem evidence', features: ['periosteal reaction', 'rounded/remodelled margins'] },
      {
        title: 'Healing',
        features: [
          'periosteal callus', 'endosteal callus', 'cortical bridging', 'margin resorption', 'cortical cavity healing',
          'cortical continuity restored', 'remodelling', 'medullary canal reorganisation',
          'medullary canal obliteration', 'sclerosis', 'malunion', 'non-union', 'pseudoarthrosis', 'secondary infection',
        ],
      },
    ],
  },
  {
    key: 'classification',
    title: 'Classification',
    help: 'Your interpretation of the trauma. The app never decides this for you; similar published cases in the next step can help you check it.',
    target: 'lesion',
    fields: [
      { name: 'trauma_category', label: 'Trauma category', kind: 'select', vocab: 'trauma_category' },
      { name: 'trauma_subtype', label: 'Trauma subtype', kind: 'select', vocab: 'trauma_subtype' },
      { name: 'classification_certainty', label: 'Certainty', kind: 'select', vocab: 'certainty' },
      { name: 'differential', label: 'Ruled-out alternatives', kind: 'multi', vocab: 'differential' },
      { name: 'cause_of_death', label: 'Cause of death', kind: 'select', vocab: 'cause_of_death' },
      { name: 'instrument_text', label: 'Proposed weapon or tool', kind: 'text' },
      { name: 'dynamics_text', label: 'Proposed mechanism', kind: 'longtext' },
      { name: 'interpretation_text', label: 'Your interpretation', kind: 'longtext' },
      { name: 'alternative_diagnosis_text', label: 'Alternative diagnosis', kind: 'longtext' },
    ],
    featureGroups: [
      {
        title: 'Injury type features',
        features: ['puncture', 'chop', 'cut', 'stab-and-cut', 'patterned blunt-force', 'spider-web blunt-force', 'projectile'],
      },
    ],
  },
  {
    key: 'review',
    title: 'Review',
    help: 'Check your description, then compare it with published lesions. Matches count only the fields you answered.',
    target: 'lesion',
    fields: [],
    extra: 'review',
  },
];

/** Codes for "no value": they pair with an empty count or measurement. */
export const MISSING_STATUSES = ['NR', 'NA', 'NE'];
