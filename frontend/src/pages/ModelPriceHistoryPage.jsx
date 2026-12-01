import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function ModelPriceHistoryPage() {
  const { modelId } = useParams();
  const [points, setPoints] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .getPriceHistory(modelId)
      .then((data) => {
        if (!cancelled) setPoints(data);
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });
    return () => {
      cancelled = true;
    };
  }, [modelId]);

  return (
    <PageShell
      title={`Model Price History (#${modelId})`}
      subtitle="International listing price (eBay), converted to TRY. Updated daily at 16:00 Europe/Istanbul."
      operations={['getPriceHistory']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="card">
        <p className="muted">Daily price points loaded ({points.length}):</p>
        <ul className="simple-list">
          {points.map((point) => (
            <li key={point.date}>
              {point.date}: <strong>{point.price.toFixed(2)} TRY</strong>
            </li>
          ))}
        </ul>
      </div>
    </PageShell>
  );
}
