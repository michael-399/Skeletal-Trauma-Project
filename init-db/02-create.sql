CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TYPE sex_enum AS ENUM (
    'male',
    'probable male',
    'female',
    'probable female',
    'indeterminate',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE age_category_enum AS ENUM (
    'fetus',
    'infant',
    'child',
    'adolescent',
    'young adult',
    'middle adult',
    'old adult',
    'adult (unspecified)',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE bone_enum AS ENUM (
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
    'NE'
);

CREATE TYPE side_enum AS ENUM (
    'left',
    'right',
    'midline',
    'bilateral',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE portion_enum AS ENUM (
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
    'NE'
);

CREATE TYPE aspect_enum AS ENUM (
    'anterior',
    'posterior',
    'medial',
    'lateral',
    'superior',
    'inferior',
    'proximal',
    'distal',
    'ectocranial',
    'endocranial',
    'internal',
    'external',
    'NR',
    'NA',
    'NE'
);

-- 3. Examination & Lesion Morphology
CREATE TYPE examination_method_enum AS ENUM (
    'macroscopic',
    'magnification (lens)',
    'stereomicroscope',
    'SEM',
    'radiograph',
    'CT',
    'micro-CT',
    'histology',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE lesion_pattern_enum AS ENUM (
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
    'NE'
);

CREATE TYPE cross_section_enum AS ENUM (
    'V-shaped',
    'U-shaped',
    'flat-bottomed',
    'W-shaped',
    'irregular',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE margin_enum AS ENUM (
    'sharp',
    'irregular',
    'roughened',
    'smoothed',
    'bevelled',
    'polished',
    'NR',
    'NA',
    'NE'
);

-- 4. Timing, Healing & Differential Diagnosis
CREATE TYPE timing_enum AS ENUM (
    'antemortem',
    'perimortem',
    'postmortem',
    'uncertain',
    'NR',
    'NA',
    'NE'
);

-- Healing stages after Scianò et al. (2020)
CREATE TYPE healing_stage_enum AS ENUM (
    'none',
    '1 hematoma',
    '2 cellular proliferation / periostitis',
    '3 soft callus',
    '4 hard callus',
    '5 remodelling',
    'NR',
    'NA',
    'NE'
);

-- Features scored in the observation table (one row per feature, with a status)
CREATE TYPE feature_enum AS ENUM (
    -- timing evidence, perimortem
    'irregular edges',
    'cortical flakes along margins',
    'smoothed margins',
    'radiating fractures',
    'concentric fractures',
    'staining preserved along margins',
    -- timing evidence, postmortem
    'lighter-coloured margins',
    'regular fragments',
    'gnawing / carnivore punctures',
    'other taphonomic evidence',
    -- timing evidence, antemortem
    'periosteal reaction',
    'rounded/remodelled margins',
    -- healing
    'periosteal callus',
    'endosteal callus',
    'cortical bridging',
    'margin resorption',
    'cortical cavity healing',
    'cortical continuity restored',
    'remodelling',
    'medullary canal reorganisation',
    'medullary canal obliteration',
    'sclerosis',
    'malunion',
    'non-union',
    'pseudoarthrosis',
    'secondary infection',
    -- morphology
    'visible cut marks',
    'visible fracture line',
    'associated fracture lines',
    'impaction',
    'crushing',
    'hinging',
    'peeling',
    'segmental fracture',
    'colour differences',
    -- injury type
    'puncture',
    'chop',
    'cut',
    'stab-and-cut',
    'patterned blunt-force',
    'spider-web blunt-force',
    'projectile'
);

CREATE TYPE observation_status_enum AS ENUM ('present', 'absent', 'NR', 'NA', 'NE');

CREATE TYPE certainty_enum AS ENUM ('certain', 'probable', 'possible');

CREATE TYPE record_basis_enum AS ENUM (
    'source text',
    'source figure',
    'supplementary material',
    'direct examination',
    'user photograph',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE fracture_completeness_enum AS ENUM ('complete', 'incomplete', 'NR', 'NA', 'NE');

CREATE TYPE fracture_configuration_enum AS ENUM (
    'transverse',
    'oblique',
    'spiral',
    'longitudinal',
    'butterfly',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE fracture_mechanism_enum AS ENUM (
    'compression',
    'avulsion',
    'depression',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE basis_enum AS ENUM (
    'source text',
    'source figure',
    'source table',
    'supplementary material',
    'curator assessment',
    'derived'
);

CREATE TYPE trauma_category_enum AS ENUM (
    'blunt force',
    'sharp force',
    'sharp-blunt',
    'projectile',
    'stress fracture',
    'not trauma',
    'uncertain',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE trauma_subtype_enum AS ENUM (
    -- sharp force
    'cut (incised)',
    'stab/puncture',
    'stab-and-cut',
    'saw',
    -- sharp-blunt
    'chop',
    -- blunt force
    'depressed fracture',
    'patterned depressed fracture',
    'spider-web fracture',
    'linear fracture',
    'comminuted fracture',
    'butterfly fracture',
    'parry fracture',
    -- projectile
    'gunshot',
    'arrowhead',
    -- stress fracture
    'spondylolysis',
    -- any category
    'other',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE differential_enum AS ENUM (
    'taphonomic (carnivore gnawing)',
    'taphonomic (rodent gnawing)',
    'taphonomic (root etching)',
    'taphonomic (excavation damage)',
    'taphonomic (dry-bone breakage)',
    'taphonomic (weathering)',
    'anatomical variation',
    'bone disease',
    'NR',
    'NA',
    'NE'
);

-- 5. Measurements, Media & Licensing
CREATE TYPE quantity_enum AS ENUM (
    'length',
    'width',
    'depth',
    'diameter',
    'area',
    'fracture line extent',
    'longitudinal extent',
    'callus length',
    'callus width',
    'normal diameter',
    'diameter at callus',
    'shortening',
    'displacement',
    'angulation',
    'rotation',
    'distance from landmark',
    'total bone length',
    'lesion position',
    'lesion position (% of bone length)',
    'circumference involved',
    'volume',
    'fragment count',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE image_view_enum AS ENUM (
    'overview',
    'detail',
    'cross-section',
    'radiograph',
    'CT slice',
    '3D render',
    'micrograph',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE licence_enum AS ENUM (
    'CC BY',
    'CC BY-NC',
    'CC BY-NC-ND',
    'publisher permission',
    'all rights reserved',
    'unknown',
    'NR',
    'NA',
    'NE'
);

CREATE TYPE yes_no_nr_enum AS ENUM ('yes', 'no', 'NR', 'NA', 'NE');
CREATE TYPE yes_no_enum AS ENUM ('yes', 'no');
CREATE TYPE record_source_enum AS ENUM ('published', 'user_case');
CREATE TYPE cause_of_death_enum AS ENUM ('yes', 'possible', 'no', 'uncertain', 'NR', 'NA', 'NE');
CREATE TYPE interpretation_by_enum AS ENUM ('source_authors', 'expert', 'user');
CREATE TYPE measurement_unit_enum AS ENUM ('mm', 'deg', 'mm2', 'mm3', 'percent', 'count');
CREATE TYPE measurement_status_enum AS ENUM ('reported', 'NR', 'NA', 'NE');
CREATE TYPE image_usable_enum AS ENUM ('display_and_ml', 'display_only', 'ml_only', 'none');

CREATE TABLE publication (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    citation text NOT NULL,
    authors text,
    year int,
    title text,
    journal text,
    doi text UNIQUE
);

CREATE TABLE individual (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    publication_id uuid REFERENCES publication (id) ON DELETE SET NULL,
    label text,
    sex sex_enum,
    age_category age_category_enum,
    age_text text,
    site text,
    country text,
    chronology_text text,
    chronology_start_year int,
    chronology_end_year int,
    other_trauma text,
    CONSTRAINT chk_chronology_range CHECK (
        chronology_start_year IS NULL
        OR chronology_end_year IS NULL
        OR chronology_start_year <= chronology_end_year
    )
);

CREATE TABLE lesion (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    individual_id uuid NOT NULL REFERENCES individual (id) ON DELETE CASCADE,
    record_source record_source_enum NOT NULL,
    case_ref text,

    -- Anatomical location
    bone bone_enum,
    element_text text,
    side side_enum,
    portion portion_enum,
    aspects aspect_enum[],
    joint_involvement yes_no_nr_enum DEFAULT 'NR',
    location_text text,

    -- Documentation
    examination_methods examination_method_enum[],
    preservation_text text,
    record_basis record_basis_enum[],

    -- Morphology
    lesion_pattern lesion_pattern_enum,
    mark_count int,
    mark_count_status measurement_status_enum NOT NULL DEFAULT 'NR',
    event_count int,
    event_count_status measurement_status_enum NOT NULL DEFAULT 'NR',
    fragmentation yes_no_nr_enum DEFAULT 'NR',
    deformation yes_no_nr_enum DEFAULT 'NR',
    fracture_completeness fracture_completeness_enum,
    fracture_configuration fracture_configuration_enum[],
    fracture_mechanism fracture_mechanism_enum,
    morphology_text text,

    -- Timing and healing (timing evidence and healing indicators: observation table)
    timing timing_enum,
    timing_certainty certainty_enum,
    healing_present yes_no_nr_enum DEFAULT 'NR',
    healing_stage healing_stage_enum,
    complications_text text,

    -- Classification and interpretation
    trauma_category trauma_category_enum,
    trauma_subtype trauma_subtype_enum,
    classification_certainty certainty_enum,
    differential differential_enum[],
    instrument_text text,
    dynamics_text text,
    vascular_involvement_text text,
    cause_of_death cause_of_death_enum DEFAULT 'NR',
    sequence_text text,
    interpretation_by interpretation_by_enum,
    interpretation_text text,
    alternative_diagnosis_text text,

    CONSTRAINT chk_mark_count_status CHECK (
        (mark_count_status = 'reported' AND mark_count IS NOT NULL AND mark_count >= 0)
        OR (mark_count_status <> 'reported' AND mark_count IS NULL)
    ),
    CONSTRAINT chk_event_count_status CHECK (
        (event_count_status = 'reported' AND event_count IS NOT NULL AND event_count >= 0)
        OR (event_count_status <> 'reported' AND event_count IS NULL)
    ),
    CONSTRAINT chk_healing_stage_when_no_healing CHECK (
        healing_present <> 'no'
        OR healing_stage IS NULL
        OR healing_stage IN ('NA', 'none')
    )
);

CREATE TABLE mark (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesion_id uuid NOT NULL REFERENCES lesion (id) ON DELETE CASCADE,
    label text,
    orientation_text text,
    cross_section cross_section_enum,
    floor_text text,
    margins margin_enum[],
    flaking yes_no_nr_enum DEFAULT 'NR',
    description_text text,
    production_order int CHECK (production_order >= 1),
    relationship_text text
);

CREATE TABLE measurement (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesion_id uuid NOT NULL REFERENCES lesion (id) ON DELETE CASCADE,
    mark_id uuid REFERENCES mark (id) ON DELETE CASCADE,
    quantity quantity_enum NOT NULL,
    value numeric,
    unit measurement_unit_enum NOT NULL,
    status measurement_status_enum NOT NULL DEFAULT 'NR',
    note text,
    CONSTRAINT chk_measurement_value_status CHECK (
        (status = 'reported' AND value IS NOT NULL)
        OR (status <> 'reported' AND value IS NULL)
    )
);

CREATE TABLE image (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesion_id uuid NOT NULL REFERENCES lesion (id) ON DELETE CASCADE,
    publication_id uuid REFERENCES publication (id) ON DELETE SET NULL,
    photo_ref text,
    figure_ref text,
    bucket text NOT NULL,
    object_key text NOT NULL,
    file_path text,
    view image_view_enum DEFAULT 'NR',
    has_scale yes_no_enum,
    has_annotations yes_no_enum,
    clean_version_id uuid REFERENCES image (id) ON DELETE SET NULL,
    licence licence_enum DEFAULT 'unknown',
    licence_note text,
    usable image_usable_enum NOT NULL DEFAULT 'none',
    CONSTRAINT uq_image_bucket_object UNIQUE (bucket, object_key),
    CONSTRAINT chk_image_not_self_clean CHECK (
        clean_version_id IS NULL OR clean_version_id <> id
    )
);

CREATE TABLE observation (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesion_id uuid NOT NULL REFERENCES lesion (id) ON DELETE CASCADE,
    mark_id uuid REFERENCES mark (id) ON DELETE CASCADE,
    feature feature_enum NOT NULL,
    status observation_status_enum NOT NULL,
    certainty certainty_enum,
    note text,
    CONSTRAINT uq_observation_feature UNIQUE NULLS NOT DISTINCT (lesion_id, mark_id, feature)
);

CREATE TABLE field_source (
    id uuid PRIMARY KEY DEFAULT uuid_generate_v4(),
    lesion_id uuid NOT NULL REFERENCES lesion (id) ON DELETE CASCADE,
    field text NOT NULL,
    basis basis_enum,
    basis_text text
);

CREATE INDEX IF NOT EXISTS idx_individual_publication_id ON individual (publication_id);
CREATE INDEX IF NOT EXISTS idx_lesion_individual_id ON lesion (individual_id);
CREATE INDEX IF NOT EXISTS idx_lesion_filters ON lesion (
    bone,
    side,
    portion,
    timing,
    trauma_category,
    trauma_subtype,
    lesion_pattern
);
CREATE INDEX IF NOT EXISTS idx_mark_lesion_id ON mark (lesion_id);
CREATE INDEX IF NOT EXISTS idx_measurement_lesion_id ON measurement (lesion_id);
CREATE INDEX IF NOT EXISTS idx_measurement_mark_id ON measurement (mark_id);
CREATE INDEX IF NOT EXISTS idx_image_lesion_id ON image (lesion_id);
CREATE INDEX IF NOT EXISTS idx_image_publication_id ON image (publication_id);
CREATE INDEX IF NOT EXISTS idx_image_clean_version_id ON image (clean_version_id);
CREATE INDEX IF NOT EXISTS idx_observation_mark_id ON observation (mark_id);
CREATE INDEX IF NOT EXISTS idx_observation_feature_status ON observation (feature, status);
CREATE INDEX IF NOT EXISTS idx_field_source_lesion_id ON field_source (lesion_id);
