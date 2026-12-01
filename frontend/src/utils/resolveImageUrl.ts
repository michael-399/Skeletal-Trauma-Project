export interface LesionImage {
  id: string;
  lesion_id: string;
  publication_id: string;
  figure_ref: string;
  bucket: string;
  object_key: string;
  file_path: string;
  view: string;
  licence: string;
  usable: string;
  presigned_url: string | null;
}

const MINIO_BASE_URL = (import.meta.env.VITE_MINIO_URL ?? '').replace(/\/+$/, '');

export function resolveImageUrl(img: LesionImage): string | null {
  if (img.presigned_url && img.presigned_url.trim() !== '' && img.presigned_url !== 'string') {
    return img.presigned_url;
  }
  if (MINIO_BASE_URL && img.bucket && img.object_key) {
    return `${MINIO_BASE_URL}/${img.bucket}/${img.object_key}`;
  }
  return null;
}