import { api, API_V1 } from './client';
import type { Lesion, Mark, Measurement, Observation } from '../types/publication';
import type { LesionImage } from '../utils/resolveImageUrl';
import type { PublicationSummary } from './publications';

export interface LesionSearchParams {
    q?: string;
    bone?: string;
    side?: string;
    portion?: string;
    timing?: string;
    trauma_category?: string;
    trauma_subtype?: string;
    lesion_pattern?: string;
    timing_feature?: string;
    limit?: number;
    offset?: number;
}

export interface LesionSearchHit {
  lesion: Lesion;
  individual_id: string;
  individual_label: string | null;
  site: string | null;
  country: string | null;
  publication: PublicationSummary;
  thumbnail_url: string | null;
}

export interface LesionSearchResponse {
  items: LesionSearchHit[];
  total: number;
  limit: number;
  offset: number;
}

export interface FieldSourceItem {
  id: string;
  lesion_id: string;
  field: string;
  basis: string | null;
  basis_text: string | null;
}

export interface LesionFullRecordResponse {
  lesion: Lesion & {
    marks?: Mark[];
    measurements?: Measurement[];
    observations?: Observation[];
    field_sources?: FieldSourceItem[];
    images?: LesionImage[];
  };
  individual_id: string;
  individual_label: string | null;
  sex: string | null;
  age_category: string | null;
  age_text: string | null;
  site: string | null;
  country: string | null;
  chronology_text: string | null;
  chronology_start_year: number | null;
  chronology_end_year: number | null;
  publication: PublicationSummary;
  images: LesionImage[];
}

export const searchApi = {
  searchLesions(params: LesionSearchParams): Promise<LesionSearchResponse> {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== null && String(val).trim() !== '') {
        qs.set(key, String(val));
      }
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return api.get<LesionSearchResponse>(
      `${API_V1}/published-cases/lesions/search${suffix}`
    );
  },

  getLesionFullRecord(lesionId: string): Promise<LesionFullRecordResponse> {
    return api.get<LesionFullRecordResponse>(
      `${API_V1}/published-cases/lesions/${lesionId}`
    );
  },
};