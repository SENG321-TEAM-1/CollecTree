import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';

export function MyCollectionPage() {
  const { user } = useAuth();
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const username = user?.username || 'ata_minigt';
    let cancelled = false;
    setLoading(true);
    setError('');

    apiClient
      .listUserItems(username, { limit: 20, offset: 0 })
      .then((data) => {
        if (!cancelled) setItems(data);
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  return (
    <PageShell
      title="My Collection"
      subtitle="Skeleton page for browsing and filtering your models. Brand, scale, and series filters will be built here."
      operations={['listUserItems']}
    >
      <div className="toolbar">
        <Link to="/collection/new" className="btn btn-primary">
          + Add item
        </Link>
        <Link to="/portfolio" className="btn btn-secondary">
          View portfolio
        </Link>
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {loading ? (
        <div className="state-box">Loading collection...</div>
      ) : items.length === 0 ? (
        <div className="state-box">No items yet. Add your first model.</div>
      ) : (
        <div className="card-grid">
          {items.map((item) => (
            <article key={item.id} className="card">
              <div className="card-top">
                <span className="badge">{item.model.brand}</span>
                <span className="badge">{item.model.scale}</span>
                {item.openForTrade && <span className="badge badge-open">Open for trade</span>}
              </div>
              <h2 className="card-title">{item.model.name}</h2>
              <p className="muted">
                Purchase: {item.purchasePrice?.toFixed(2)} TRY · Market:{' '}
                {item.model.currentPrice != null
                  ? `${item.model.currentPrice.toFixed(2)} TRY`
                  : 'No market price yet'}
              </p>
              <div className="card-actions">
                <Link to={`/items/${item.id}/edit`} className="btn btn-secondary">
                  Edit item
                </Link>
                <Link to={`/models/${item.model.id}/prices`} className="btn btn-secondary">
                  Price history
                </Link>
              </div>
            </article>
          ))}
        </div>
      )}
    </PageShell>
  );
}
