import { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function MyOffersPage() {
  const [offers, setOffers] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .listMyOffers()
      .then((data) => {
        if (!cancelled) setOffers(data);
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
      title="My Offers"
      subtitle="Skeleton page for received and sent offers with Pending, Accepted, Rejected, Withdrawn, and Cancelled statuses."
      operations={['listMyOffers', 'updateOfferStatus']}
    >
      <div className="alert alert-notice">
        Payment and delivery are handled by the users outside the platform.
      </div>

      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="stack">
        {offers.map((offer) => (
          <article key={offer.id} className="card">
            <div className="card-top">
              <strong>Offer #{offer.id}</strong>
              <span className={`badge badge-status-${offer.status.toLowerCase()}`}>
                {offer.status}
              </span>
            </div>
            <p className="muted">
              From @{offer.sender} to @{offer.receiver} · Target item #{offer.targetItemId} · Cash:{' '}
              {offer.cashAmount ?? 0} TRY
            </p>
          </article>
        ))}
      </div>
    </PageShell>
  );
}
