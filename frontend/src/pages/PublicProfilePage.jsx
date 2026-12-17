import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';
import { openConversationWith } from '../messaging/openConversation';

export function PublicProfilePage() {
  const { username } = useParams();
  const [profile, setProfile] = useState(null);
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');
  const { isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [opening, setOpening] = useState(false);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      apiClient.getUserProfile(username),
      apiClient.listUserItems(username, { limit: 20, offset: 0 }),
    ])
      .then(([userData, itemList]) => {
        if (!cancelled) {
          setProfile(userData);
          setItems(itemList);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });
    return () => {
      cancelled = true;
    };
  }, [username]);

  // US-05: a visitor is asked to log in first; an existing conversation is opened again.
  async function handleSendMessage() {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    setOpening(true);
    try {
      const conversationId = await openConversationWith(username);
      navigate(`/messages/${conversationId}`);
    } catch (err) {
      setError(getErrorMessage(err));
      setOpening(false);
    }
  }

  return (
    <PageShell
      title={`@${profile?.username || username}`}
      subtitle="Public collector profile and collection. Purchase prices and dates of other users are never shown (BR-02)."
      operations={['getUserProfile', 'listUserItems']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {user?.username !== username && (
        <div className="toolbar">
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleSendMessage}
            disabled={opening}
          >
            {opening ? 'Opening...' : 'Send message'}
          </button>
        </div>
      )}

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
              Market value:{' '}
              {item.model.currentPrice != null
                ? `${item.model.currentPrice.toFixed(2)} TRY`
                : 'No market price yet'}
            </p>
            <div className="card-actions">
              {item.openForTrade && (
                <Link to={`/items/${item.id}/offer`} className="btn btn-primary">
                  Make offer
                </Link>
              )}
              <Link to={`/models/${item.model.id}/prices`} className="btn btn-secondary">
                Price history
              </Link>
            </div>
          </article>
        ))}
      </div>
    </PageShell>
  );
}
