import React, { useCallback, useEffect, useState } from 'react';
import { publicationsApi, type PublicationSummary } from '../api/publications';
import { PublicationCatalog } from '../components/PublicationCatalog';
import type { PublicationResponse } from '../types/publication';

const PREFERRED_PUBLICATION_ID = '8d84a2f5-02e8-420a-8495-cfdadb753426';

export const CasesPage: React.FC = () => {
  const [publications, setPublications] = useState<PublicationSummary[]>([]);
  const [selectedPubId, setSelectedPubId] = useState<string | null>(null);
  const [publication, setPublication] = useState<PublicationResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadListAndDetail = useCallback(async (targetId?: string | null) => {
    setLoading(true);
    setError(null);
    try {
      const list = await publicationsApi.list(20, 0);
      setPublications(list);

      const hasPreferred = list.some((p) => p.id === PREFERRED_PUBLICATION_ID);
      const idToLoad =
        targetId ?? (hasPreferred ? PREFERRED_PUBLICATION_ID : list[0]?.id ?? null);

      if (!idToLoad) {
        setPublication(null);
        setSelectedPubId(null);
        return;
      }

      setSelectedPubId(idToLoad);
      const detail = await publicationsApi.getById(idToLoad);
      setPublication(detail);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load published cases');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadListAndDetail(null);
  }, [loadListAndDetail]);

  if (loading) {
    return <div className="p-8 text-sm text-slate-500">Loading specimen catalog...</div>;
  }

  if (error) {
    return <div className="p-8 text-sm text-red-600">{error}</div>;
  }

  if (!publication || publications.length === 0) {
    return (
      <div className="p-8 text-sm text-slate-500">
        No published cases found in the database yet.
      </div>
    );
  }

  return (
    <div>
      {publications.length > 1 && (
        <div className="bg-white border-b border-slate-200 px-6 py-2 flex items-center gap-3 text-xs">
          <span className="text-slate-500 font-medium">Publication:</span>
          <select
            value={selectedPubId ?? ''}
            onChange={(e) => void loadListAndDetail(e.target.value)}
            className="px-2.5 py-1 border border-slate-200 rounded-md bg-slate-50 text-slate-800"
          >
            {publications.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title} ({p.year})
              </option>
            ))}
          </select>
        </div>
      )}

      <PublicationCatalog
        data={publication}
        onRefresh={() => loadListAndDetail(selectedPubId)}
      />
    </div>
  );
};