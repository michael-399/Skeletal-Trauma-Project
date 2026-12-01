import type { LesionImage } from '../utils/resolveImageUrl';

export interface Measurement {
  id: string;
  lesion_id: string;
  mark_id: string | null;
  quantity: string;
  value: string | null;
  unit: string;
  status: string;
  note: string | null;
}

export interface Mark {
  id: string;
  lesion_id: string;
  label: string;
  orientation_text: string | null;
  cross_section: string | null;
  floor_text: string | null;
  margins: string[] | null;
  flaking: string | null;
  description_text: string | null;
  measurements: Measurement[];
}

export interface Lesion {
  id: string;
  individual_id: string;
  record_source: string;
  case_ref: string;
  bone: string;
  side: string;
  portion: string;
  aspects: string[];
  joint_involvement: string;
  location_text: string;
  examination_methods: string[];
  preservation_text: string;
  lesion_pattern: string;
  mark_count: number | null;
  mark_count_status: string;
  fragmentation: string;
  deformation: string;
  morphology_text: string;
  timing: string;
  healing_present: string;
  healing_stage: string;
  timing_features: string[] | null;
  complications_text: string;
  trauma_category: string;
  trauma_subtype: string;
  differential: string[] | null;
  instrument_text: string;
  dynamics_text: string;
  vascular_involvement_text: string;
  cause_of_death: string;
  sequence_text: string;
  interpretation_by: string;
  interpretation_text: string;
  marks: Mark[];
  measurements: Measurement[];
  images: LesionImage[];
}

export interface Individual {
  id: string;
  publication_id: string;
  label: string;
  sex: string;
  age_category: string;
  age_text: string;
  site: string;
  country: string | null;
  chronology_text: string;
  chronology_start_year: number;
  chronology_end_year: number;
  other_trauma: string;
  lesions: Lesion[];
}

export interface PublicationResponse {
  id: string;
  citation: string;
  authors: string;
  year: number;
  title: string;
  journal: string | null;
  doi: string;
  individuals: Individual[];
}