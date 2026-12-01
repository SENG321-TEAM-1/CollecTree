import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function ConversationsPage() {
  const [conversations, setConversations] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .listConversations()
      .then((data) => {
        if (!cancelled) setConversations(data);
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <PageShell
      title="Messages"
      subtitle="Skeleton page for listing direct conversations with other collectors (at most one per pair of users, BR-12)."
      operations={['listConversations', 'startConversation']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {conversations.length === 0 ? (
        <div className="state-box">No conversations yet.</div>
      ) : (
        <div className="stack">
          {conversations.map((conv) => (
            <Link key={conv.id} to={`/messages/${conv.id}`} className="card card-link">
              <strong>@{conv.otherUser}</strong>
              <p className="muted">{conv.lastMessage || 'Open conversation'}</p>
            </Link>
          ))}
        </div>
      )}
    </PageShell>
  );
}
