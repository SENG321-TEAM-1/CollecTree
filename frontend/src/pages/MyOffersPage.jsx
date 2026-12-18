import { useCallback, useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';
import { formatOfferStatus } from '../offers/offerForm';

/**
 * US-09.2 (#78): offers list page, screen 10 in docs/design/screens/10-my-offers.png.
 * Splits offers into Received and Sent tabs and exposes role-guarded actions on
 * PENDING offers: Accept / Reject for the receiver, Withdraw for the sender (BR-09).
 */
export function MyOffersPage() {
  const { user } = useAuth();
  const location = useLocation();

  const [offers, setOffers] = useState(null);
  const [tab, setTab] = useState(() => (location.state?.tab === 'sent' ? 'sent' : 'received'));
  const [error, setError] = useState('');
  const [notice, setNotice] = useState(() => location.state?.notice || '');
  const [busyOfferId, setBusyOfferId] = useState(null);

  const loadOffers = useCallback(() => {
    return apiClient.listMyOffers().then((data) => {
      setOffers(data);
      return data;
    });
  }, []);

  useEffect(() => {
    let cancelled = false;
    loadOffers().catch((err) => {
      if (!cancelled) setError(getErrorMessage(err));
    });
    return () => {
      cancelled = true;
    };
  }, [loadOffers]);

  async function handleAction(offerId, status) {
    setError('');
    setNotice('');
    setBusyOfferId(offerId);
    try {
      await apiClient.updateOfferStatus(offerId, status);
      await loadOffers();
      if (status === 'ACCEPTED') {
        setNotice(
          'Offer accepted. Payment and delivery are handled by the users outside the platform.',
        );
      } else if (status === 'REJECTED') {
        setNotice('Offer rejected.');
      } else if (status === 'WITHDRAWN') {
        setNotice('Offer withdrawn.');
      }
    } catch (err) {
      setError(getErrorMessage(err));
      if (err?.status === 409) {
        loadOffers().catch(() => {});
      }
    } finally {
      setBusyOfferId(null);
    }
  }

  const received = (offers || []).filter((o) => user && o.receiver === user.username);
  const sent = (offers || []).filter((o) => user && o.sender === user.username);
  const visible = tab === 'received' ? received : sent;

  return (
    <PageShell
      title="My Offers"
      subtitle="Manage received and sent trade or cash offers."
      operations={['listMyOffers', 'updateOfferStatus']}
    >
      <div className="alert alert-notice">
        Payment and delivery are handled by the users outside the platform.
      </div>

      {notice && (
        <div className="alert alert-notice" role="status">
          {notice}
        </div>
      )}

      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="tab-bar" role="tablist" aria-label="Offer direction">
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'received'}
          className={tab === 'received' ? 'btn btn-primary' : 'btn btn-secondary'}
          onClick={() => setTab('received')}
        >
          Received ({received.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'sent'}
          className={tab === 'sent' ? 'btn btn-primary' : 'btn btn-secondary'}
          onClick={() => setTab('sent')}
        >
          Sent ({sent.length})
        </button>
      </div>

      {offers === null && !error ? (
        <div className="state-box" role="status">
          Loading offers...
        </div>
      ) : visible.length === 0 ? (
        <div className="state-box">
          {tab === 'received' ? 'No received offers yet.' : 'No sent offers yet.'}
        </div>
      ) : (
        <div className="stack">
          {visible.map((offer) => {
            const isPending = offer.status === 'PENDING';
            const isReceiver = user && offer.receiver === user.username;
            const isSender = user && offer.sender === user.username;
            const isBusy = busyOfferId === offer.id;
            const offeredCount = offer.offeredItemIds?.length || 0;

            return (
              <article key={offer.id} className="card">
                <div className="card-top">
                  <strong>Offer #{offer.id}</strong>
                  <span className={`badge badge-status-${offer.status.toLowerCase()}`}>
                    {formatOfferStatus(offer.status)}
                  </span>
                </div>

                <p className="muted">
                  {isReceiver ? `From @${offer.sender}` : `To @${offer.receiver}`} · Target item #
                  {offer.targetItemId} · Offered items:{' '}
                  {offeredCount > 0 ? offer.offeredItemIds.map((id) => `#${id}`).join(', ') : 'None'}{' '}
                  · Cash: {Number(offer.cashAmount ?? 0).toFixed(2)} TRY
                </p>

                {isPending && isReceiver && (
                  <div className="card-actions">
                    <button
                      type="button"
                      className="btn btn-primary"
                      disabled={isBusy}
                      onClick={() => handleAction(offer.id, 'ACCEPTED')}
                    >
                      Accept
                    </button>
                    <button
                      type="button"
                      className="btn btn-danger-outline"
                      disabled={isBusy}
                      onClick={() => handleAction(offer.id, 'REJECTED')}
                    >
                      Reject
                    </button>
                  </div>
                )}

                {isPending && isSender && (
                  <div className="card-actions">
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isBusy}
                      onClick={() => handleAction(offer.id, 'WITHDRAWN')}
                    >
                      Withdraw
                    </button>
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </PageShell>
  );
}
