import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';
import { formatSentAt, MESSAGE_REFRESH_MS } from '../messaging/openConversation';

const MAX_LENGTH = 1000;

export function ConversationDetailPage() {
  const { conversationId } = useParams();
  const { user } = useAuth();
  const [messages, setMessages] = useState(null);
  const [otherUser, setOtherUser] = useState('');
  const [error, setError] = useState('');
  const [text, setText] = useState('');
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState('');
  const endRef = useRef(null);

  const loadMessages = useCallback(
    () => apiClient.listMessages(conversationId),
    [conversationId],
  );

  useEffect(() => {
    let cancelled = false;
    setMessages(null);
    setError('');
    const load = () =>
      loadMessages()
        .then((data) => {
          if (!cancelled) setMessages(data);
        })
        .catch((err) => {
          if (!cancelled) setError(getErrorMessage(err));
        });
    void load();
    apiClient
      .listConversations()
      .then((data) => {
        const current = data.find((c) => String(c.id) === String(conversationId));
        if (!cancelled && current) setOtherUser(current.otherUser);
      })
      .catch(() => {});
    const timer = window.setInterval(load, MESSAGE_REFRESH_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [conversationId, loadMessages]);

  const count = messages?.length ?? 0;
  useEffect(() => {
    endRef.current?.scrollIntoView?.({ block: 'end' });
  }, [count]);

  async function handleSubmit(event) {
    event.preventDefault();
    const trimmed = text.trim();
    if (!trimmed) {
      setSendError('Write a message first.');
      return;
    }
    setSending(true);
    setSendError('');
    try {
      const sent = await apiClient.sendMessage(conversationId, trimmed);
      setMessages((current) => [...(current || []), sent]);
      setText('');
    } catch (err) {
      setSendError(getErrorMessage(err));
    } finally {
      setSending(false);
    }
  }

  const title = otherUser ? `Conversation with @${otherUser}` : 'Conversation';

  return (
    <PageShell
      title={title}
      subtitle="Messages from oldest to newest. New messages appear within a few seconds."
      operations={['listMessages', 'sendMessage']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {messages === null && !error && (
        <div className="state-box" role="status">
          Loading messages...
        </div>
      )}

      {messages?.length === 0 && <div className="state-box">No messages yet. Say hello!</div>}

      {messages?.length > 0 && (
        <ol className="message-list" aria-label="Messages">
          {messages.map((msg) => {
            const mine = user && msg.sender === user.username;
            return (
              <li key={msg.id} className={`message ${mine ? 'message-mine' : ''}`}>
                <div className="message-meta">
                  <strong>{mine ? 'You' : `@${msg.sender}`}</strong>
                  <time className="muted" dateTime={msg.sentAt}>
                    {formatSentAt(msg.sentAt)}
                  </time>
                </div>
                <p className="message-text">{msg.text}</p>
              </li>
            );
          })}
          <li ref={endRef} aria-hidden="true" className="message-end" />
        </ol>
      )}

      {messages !== null && (
        <form className="card form-card form-card-wide message-form" onSubmit={handleSubmit} noValidate>
          {sendError && (
            <div className="alert alert-error" role="alert">
              {sendError}
            </div>
          )}
          <div className="field">
            <label htmlFor="message-text">Message</label>
            <textarea
              id="message-text"
              rows={3}
              maxLength={MAX_LENGTH}
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Write about the model you want to trade..."
            />
            <small className="field-hint">
              {text.length} / {MAX_LENGTH}
            </small>
          </div>
          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={sending || !text.trim()}>
              {sending ? 'Sending...' : 'Send'}
            </button>
          </div>
        </form>
      )}

      <div className="toolbar">
        <Link to="/messages" className="btn btn-secondary">
          Back to Messages
        </Link>
      </div>
    </PageShell>
  );
}
