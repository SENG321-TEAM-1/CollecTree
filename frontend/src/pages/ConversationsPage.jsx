import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';
import { MESSAGE_REFRESH_MS } from '../messaging/openConversation';

export function ConversationsPage() {
  const [conversations, setConversations] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    const load = () =>
      apiClient
        .listConversations()
        .then((data) => {
          if (!cancelled) {
            setConversations(data);
            setError('');
          }
        })
        .catch((err) => {
          if (!cancelled) setError(getErrorMessage(err));
        });
    void load();
    const timer = window.setInterval(load, MESSAGE_REFRESH_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return (
    <PageShell
      title="Messages"
      subtitle="Your conversations with other collectors, the most recent first."
      operations={['listConversations']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {conversations === null && !error && (
        <div className="state-box" role="status">
          Loading conversations...
        </div>
      )}

      {conversations?.length === 0 && (
        <div className="state-box">
          No conversations yet. Open a collector&apos;s profile and choose <strong>Send message</strong>.
        </div>
      )}

      {conversations?.length > 0 && (
        <div className="stack" aria-label="Conversations">
          {conversations.map((conv) => (
            <Link key={conv.id} to={`/messages/${conv.id}`} className="card card-link">
              <strong>@{conv.otherUser}</strong>
              <p className="muted">{conv.lastMessage || 'No messages yet'}</p>
            </Link>
          ))}
        </div>
      )}
    </PageShell>
  );
}
