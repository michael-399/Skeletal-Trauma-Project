import { api, API_V1 } from './client';
import type { LesionSearchHit } from './search';
import type { LesionImage } from '../utils/resolveImageUrl';

/** Values the guided form edits: plain strings, string lists, numbers or empty. */
export type FieldValue = string | string[] | number | null;

export interface MeasurementInput {
  quantity: string;
  value: string | null;
  unit: string;
  status: string;
  note?: string | null;
}

export interface ObservationInput {
  feature: string;
  status: string;
  certainty?: string | null;
  note?: string | null;
}

export interface MarkInput {
  label: string | null;
  orientation_text: string | null;
  cross_section: string | null;
  margins: string[] | null;
  flaking: string;
  description_text: string | null;
  measurements: MeasurementInput[];
  observations: ObservationInput[];
}

/** A user lesion as the API returns it; child rows carry ids and mark ids. */
export interface UserLesion extends Record<string, unknown> {
  id: string;
  marks: (MarkInput & { id: string })[];
  measurements: (MeasurementInput & { id: string; mark_id: string | null })[];
  observations: (ObservationInput & { id: string; mark_id: string | null })[];
  images: LesionImage[];
}

export interface UserCaseSummary {
  id: string;
  label: string | null;
  sex: string | null;
  age_category: string | null;
  site: string | null;
  country: string | null;
  chronology_text: string | null;
}

export interface UserCaseDetail extends UserCaseSummary, Record<string, unknown> {
  lesions: UserLesion[];
}

export interface VocabularyOption {
  name: string;
  value: string;
}

export interface Vocabularies {
  vocabularies: Record<string, VocabularyOption[]>;
  hierarchies: { trauma_subtype_by_category?: Record<string, string[]> };
}

export interface SimilarLesionHit extends LesionSearchHit {
  score: number;
  matched_fields: string[];
}

export interface SimilarLesionsResponse {
  items: SimilarLesionHit[];
  compared: number;
}

const base = `${API_V1}/user-cases`;

export const userCasesApi = {
  list: () => api.get<UserCaseSummary[]>(`${base}?limit=100`),
  get: (caseId: string) => api.get<UserCaseDetail>(`${base}/${caseId}`),
  /** Every case starts with one empty lesion, which the form then fills in. */
  create: (label: string) =>
    api.post<UserCaseDetail>(base, { label: label || null, lesions: [{}] }),
  update: (caseId: string, changes: Record<string, unknown>) =>
    api.patch<UserCaseDetail>(`${base}/${caseId}`, changes),
  remove: (caseId: string) => api.delete<void>(`${base}/${caseId}`),
  updateLesion: (lesionId: string, changes: Record<string, unknown>) =>
    api.patch<UserLesion>(`${API_V1}/lesions/${lesionId}`, changes),
  uploadImage: (caseId: string, lesionId: string, file: File, view: string) => {
    const form = new FormData();
    form.append('file', file);
    form.append('view', view);
    return api.post<{ id: string; presigned_url: string }>(
      `${base}/${caseId}/lesions/${lesionId}/images`,
      form,
    );
  },
  deleteImage: (imageId: string) => api.delete<void>(`${API_V1}/images/${imageId}`),
  /** Moves a finished case into Publications; returns the new publication's id. */
  publish: (caseId: string) => api.post<{ publication_id: string }>(`${base}/${caseId}/publish`),
  /** Published lesions closest to a lesion description that may not be saved yet. */
  similarToDraft: (draft: SimilarityDraft, q: string, limit = 10) => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (q.trim()) params.set('q', q.trim());
    return api.post<SimilarLesionsResponse>(`${API_V1}/published-cases/lesions/similar?${params}`, draft);
  },
};

/** The lesion fields the similarity score reads (see API services/similarity.py). */
export interface SimilarityDraft {
  bone?: FieldValue;
  portion?: FieldValue;
  aspects?: FieldValue;
  lesion_pattern?: FieldValue;
  fracture_configuration?: FieldValue;
  timing?: FieldValue;
  healing_present?: FieldValue;
  healing_stage?: FieldValue;
  trauma_category?: FieldValue;
  trauma_subtype?: FieldValue;
  observations?: { feature: string; status: string }[];
}

let vocabulariesPromise: Promise<Vocabularies> | null = null;

/** Controlled vocabularies, fetched once per page load. */
export function loadVocabularies(): Promise<Vocabularies> {
  vocabulariesPromise ??= api.get<Vocabularies>(`${API_V1}/vocabularies`).catch((err: unknown) => {
    vocabulariesPromise = null;
    throw err;
  });
  return vocabulariesPromise;
}
