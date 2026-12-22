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
  const [confirmingId, setConfirmingId] = useState(null);
  const [removingId, setRemovingId] = useState(null);
  const [removeError, setRemoveError] = useState(null);
  const [notice, setNotice] = useState('');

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

  // US-07 (#22): the item is removed only after the owner confirms it on the card.
  async function handleRemove(item) {
    setRemovingId(item.id);
    setRemoveError(null);
    setNotice('');
    try {
      await apiClient.deleteItem(item.id);
      setItems((current) => current.filter((other) => other.id !== item.id));
      setConfirmingId(null);
      setNotice(`${item.model.name} was removed from your collection.`);
    } catch (err) {
      // A 409 (BR-05) explains that the item is part of a pending offer.
      setConfirmingId(null);
      setRemoveError({ id: item.id, message: getErrorMessage(err) });
    } finally {
      setRemovingId(null);
    }
  }

  return (
    <PageShell
      title="My Collection"
      subtitle="Your models with their purchase prices and current market prices."
      operations={['listUserItems', 'deleteItem']}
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

      {notice && (
        <div className="alert alert-notice" role="status">
          {notice}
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
                <Link
                  to={`/models/${item.model.id}/prices`}
                  state={{ model: item.model }}
                  className="btn btn-secondary"
                >
                  Price history
                </Link>
                {confirmingId !== item.id && (
                  <button
                    type="button"
                    className="btn btn-danger-outline"
                    onClick={() => {
                      setConfirmingId(item.id);
                      setRemoveError(null);
                    }}
                  >
                    Remove
                  </button>
                )}
              </div>
              {confirmingId === item.id && (
                <div className="confirm-box" role="alertdialog" aria-label="Confirm removal">
                  <p>Remove this item from your collection? This cannot be undone.</p>
                  <div className="card-actions">
                    <button
                      type="button"
                      className="btn btn-danger"
                      disabled={removingId === item.id}
                      onClick={() => handleRemove(item)}
                    >
                      {removingId === item.id ? 'Removing...' : 'Yes, remove'}
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={removingId === item.id}
                      onClick={() => {
                        setConfirmingId(null);
                        setRemoveError(null);
                      }}
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}
              {removeError?.id === item.id && (
                <div className="alert alert-error" role="alert">
                  {removeError.message}
                </div>
              )}
            </article>
          ))}
        </div>
      )}
    </PageShell>
  );
}
