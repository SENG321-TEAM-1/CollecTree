import { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function PortfolioPage() {
  const [portfolio, setPortfolio] = useState(null);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    Promise.all([apiClient.getMyPortfolio(), apiClient.getMyPortfolioHistory()])
      .then(([summary, points]) => {
        if (!cancelled) {
          setPortfolio(summary);
          setHistory(points);
        }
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
      title="Portfolio Dashboard"
      subtitle="Skeleton page for total value, profit or loss, and portfolio history chart. International listing price (eBay), converted to TRY."
      operations={['getMyPortfolio', 'getMyPortfolioHistory']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      {portfolio ? (
        <div className="stats-grid">
          <div className="card">
            <span className="muted">Models owned</span>
            <strong className="stat-value">{portfolio.itemCount}</strong>
          </div>
          <div className="card">
            <span className="muted">Total purchase cost</span>
            <strong className="stat-value">{portfolio.totalPurchasePrice.toFixed(2)} TRY</strong>
          </div>
          <div className="card">
            <span className="muted">Total current value</span>
            <strong className="stat-value">{portfolio.totalCurrentValue.toFixed(2)} TRY</strong>
          </div>
          <div className="card">
            <span className="muted">Profit / loss</span>
            <strong className="stat-value">
              {portfolio.profitLoss >= 0 ? '+' : ''}
              {portfolio.profitLoss.toFixed(2)} TRY
            </strong>
          </div>
        </div>
      ) : (
        <div className="state-box">Loading portfolio...</div>
      )}

      <div className="card">
        <h2 className="card-title">History points ({history.length})</h2>
        <p className="muted">
          The Recharts line chart for purchase cost vs. market value will be mounted here.
        </p>
      </div>
    </PageShell>
  );
}
