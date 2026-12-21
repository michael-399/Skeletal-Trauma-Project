import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { publicationsApi, type PublicationSummary } from '../api/publications';
import { PublicationCatalog } from '../components/PublicationCatalog';
import type { PublicationResponse } from '../types/publication';

export const CasesPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const activePubId = searchParams.get('pub');

  const [publications, setPublications] = useState<PublicationSummary[]>([]);
  const [publication, setPublication] = useState<PublicationResponse | null>(null);
  const [pubQuery, setPubQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadPublications = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await publicationsApi.list(100, 0);
      setPublications(list);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load publications');
    } finally {
      setLoading(false);
    }
  }, []);

  const loadPublicationDetail = useCallback(async (id: string) => {
    setDetailLoading(true);
    setPublication(null);
    setError(null);
    try {
      const detail = await publicationsApi.getById(id);
      setPublication(detail);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load publication cases');
    } finally {
      setDetailLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadPublications();
  }, [loadPublications]);

  useEffect(() => {
    if (!activePubId) {
      setPublication(null);
      return;
    }
    void loadPublicationDetail(activePubId);
  }, [activePubId, loadPublicationDetail]);

  const openPublication = (id: string) => {
    setSearchParams({ pub: id });
  };

  const backToAllPublications = () => {
    setSearchParams({});
  };

  const filteredPublications = useMemo(() => {
    const q = pubQuery.trim().toLowerCase();
    if (!q) return publications;
    return publications.filter((p) =>
      [p.title, p.citation, p.authors, p.year ? String(p.year) : '']
        .some((v) => (v ?? '').toLowerCase().includes(q))
    );
  }, [publications, pubQuery]);

  if (loading && publications.length === 0) {
    return <div className="cases-state">Loading publications...</div>;
  }

  if (error) {
    return (
      <div className="cases-state cases-state--error">
        <span>{error}</span>
        <button
          type="button"
          className="btn"
          onClick={() =>
            activePubId ? void loadPublicationDetail(activePubId) : void loadPublications()
          }
        >
          Retry
        </button>
      </div>
    );
  }

  // Detail view: inside a selected publication folder
  if (activePubId) {
    if (detailLoading && !publication) {
      return <div className="cases-state">Loading specimens...</div>;
    }

    if (!publication) {
      return (
        <div className="cases-state">
          <span>Publication not found.</span>
          <button type="button" className="btn" onClick={backToAllPublications}>
            Back to Publications
          </button>
        </div>
      );
    }

    return (
      <div className="cases-page">
        <PublicationCatalog
          data={publication}
          onBack={backToAllPublications}
          onRefresh={() => loadPublicationDetail(activePubId)}
        />
      </div>
    );
  }

  // Root view: iCloud-style publication folder directory
  return (
    <div className="cases-page">
      <div className="icloud-bar">
        <div className="icloud-bar__left">
          <div className="icloud-bar__title-row">
            <h1 className="icloud-bar__title">Publications</h1>
            <span className="icloud-pill">{publications.length} publications</span>
          </div>
          <p className="icloud-bar__sub">
            Select a publication folder to inspect individuals, lesions, and specimen scans
          </p>
        </div>

        <div className="icloud-bar__right">
          <input
            type="search"
            placeholder="Filter publications..."
            value={pubQuery}
            onChange={(e) => setPubQuery(e.target.value)}
            className="catalog__input"
          />
          <button
            type="button"
            className="btn"
            onClick={() => void loadPublications()}
          >
            Refresh
          </button>
        </div>
      </div>

      {filteredPublications.length === 0 ? (
        <div className="cases-state">No publications match your search.</div>
      ) : (
        <div className="pub-grid">
          {filteredPublications.map((pub) => (
            <button
              key={pub.id}
              type="button"
              onClick={() => openPublication(pub.id)}
              title={pub.citation}
              className="pub-card"
            >
              <div className="pub-card__top">
                <span className="pub-card__icon" aria-hidden="true">
                  📁
                </span>
                {pub.year && <span className="icloud-pill">{pub.year}</span>}
              </div>

              <div className="pub-card__title">
                {pub.title ?? pub.citation}
              </div>

              <div className="pub-card__authors">
                {pub.authors ?? 'Authors not reported'}
              </div>

              <div className="pub-card__footer">
                <span className="pub-card__year">
                  {pub.year ? `Published ${pub.year}` : 'Unpublished / draft'}
                </span>
                <span className="pub-card__action">Open →</span>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
};