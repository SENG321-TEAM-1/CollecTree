import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function ConversationDetailPage() {
  const { conversationId } = useParams();
  const [messages, setMessages] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .listMessages(conversationId)
      .then((data) => {
        if (!cancelled) setMessages(data);
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });
    return () => {
      cancelled = true;
    };
  }, [conversationId]);

  return (
    <PageShell
      title={`Conversation #${conversationId}`}
      subtitle="Skeleton page for direct messages (refreshed by polling, ADR-001)."
      operations={['listMessages', 'sendMessage']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="stack">
        {messages.map((msg) => (
          <article key={msg.id} className="card">
            <div className="card-top">
              <strong>@{msg.sender}</strong>
              <span className="muted">{msg.sentAt}</span>
            </div>
            <p>{msg.text}</p>
          </article>
        ))}
      </div>

      <div className="toolbar">
        <Link to="/messages" className="btn btn-secondary">
          Back to Messages
        </Link>
      </div>
    </PageShell>
  );
}
