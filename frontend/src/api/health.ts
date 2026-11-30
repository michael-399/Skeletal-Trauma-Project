import { api } from './client'

export interface HealthResponse {
  status: 'ok'
}

export function getHealth(signal?: AbortSignal) {
  return api.get<HealthResponse>('/health', { signal })
}
