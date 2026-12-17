import { api, API_V1 } from './client';
import type {
  Lesion,
  Mark,
  Measurement,
  PublicationResponse,
} from '../types/publication';
import type { LesionImage } from '../utils/resolveImageUrl';

export interface PublicationSummary {
  id: string;
  citation: string;
  authors: string;
  year: number | null;
  title: string | null;
  journal: string | null;
  doi: string;
}

export interface UploadLesionImageInput {
  publicationId: string;
  lesionId: string;
  file: File;
  meta?: { figure_ref?: string; view?: string; licence?: string };
}

export const publicationsApi = {
  list: (limit = 20, offset = 0) =>
    api.get<PublicationSummary[]>(
      `${API_V1}/published-cases?limit=${limit}&offset=${offset}`
    ),

  getById: (publicationId: string) =>
    api.get<PublicationResponse>(`${API_V1}/published-cases/${publicationId}`),

  updateLesion: (lesionId: string, payload: Partial<Lesion>) =>
    api.patch<Lesion>(`${API_V1}/lesions/${lesionId}`, payload),

  deleteLesion: (lesionId: string) =>
    api.delete<void>(`${API_V1}/lesions/${lesionId}`),

  createMark: (lesionId: string, payload: Partial<Mark>) =>
    api.post<Mark>(`${API_V1}/lesions/${lesionId}/marks`, payload),

  updateMark: (markId: string, payload: Partial<Mark>) =>
    api.patch<Mark>(`${API_V1}/marks/${markId}`, payload),

  deleteMark: (markId: string) =>
    api.delete<void>(`${API_V1}/marks/${markId}`),

  createMeasurement: (lesionId: string, payload: Partial<Measurement>) =>
    api.post<Measurement>(`${API_V1}/lesions/${lesionId}/measurements`, payload),

  updateMeasurement: (measurementId: string, payload: Partial<Measurement>) =>
    api.patch<Measurement>(`${API_V1}/measurements/${measurementId}`, payload),

  deleteMeasurement: (measurementId: string) =>
    api.delete<void>(`${API_V1}/measurements/${measurementId}`),

  uploadLesionImage: (
    publicationId: string,
    lesionId: string,
    file: File,
    meta?: { figure_ref?: string; view?: string; licence?: string }
  ) => {
    const form = new FormData();
    form.append('file', file);
    if (meta?.figure_ref) form.append('figure_ref', meta.figure_ref);
    if (meta?.view) form.append('view', meta.view);
    if (meta?.licence) form.append('licence', meta.licence);

    return api.post<LesionImage>(
      `${API_V1}/published-cases/${publicationId}/lesions/${lesionId}/images`,
      form
    );
  },

  deleteImage: (imageId: string) =>
    api.delete<void>(`${API_V1}/images/${imageId}`),
};