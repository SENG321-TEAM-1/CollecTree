import { Suspense, lazy, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';
import { formatModelCount } from './portfolioFormat';

// Recharts is large, so the chart is loaded only when the portfolio page opens.
const PortfolioHistoryChart = lazy(() =>
  import('../components/PortfolioHistoryChart').then((module) => ({
    default: module.PortfolioHistoryChart,
  })),
);

const money = new Intl.NumberFormat('en-US', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function formatTry(value) {
  return `${money.format(value)} TRY`;
}

function formatSigned(value) {
  return `${value >= 0 ? '+' : '−'}${money.format(Math.abs(value))} TRY`;
}

/** All items of the user: the API returns at most 50 items a page. */
async function loadAllItems(username) {
  const items = [];
  for (let offset = 0; ; offset += 50) {
    const page = await apiClient.listUserItems(username, { limit: 50, offset });
    items.push(...page);
    if (page.length < 50) return items;
  }
}

/**
 * US-03 (#6): portfolio dashboard, screen 6 in docs/design/screens/06-portfolio-dashboard.png.
 * The totals come from `getMyPortfolio`, the breakdown from the user's items, and the
 * chart from <PortfolioHistoryChart />.
 */
export function PortfolioPage() {
  const { user } = useAuth();
  const [portfolio, setPortfolio] = useState(null);
  const [items, setItems] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return undefined;
    let cancelled = false;

    Promise.all([apiClient.getMyPortfolio(), loadAllItems(user.username)])
      .then(([summary, list]) => {
        if (!cancelled) {
          setPortfolio(summary);
          setItems(list);
        }
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  let body;
  if (error) {
    body = (
      <div className="alert alert-error" role="alert">
        {error}
      </div>
    );
  } else if (!portfolio || !items) {
    body = (
      <div className="state-box" role="status">
        Loading portfolio...
      </div>
    );
  } else if (portfolio.itemCount === 0) {
    body = (
      <div className="state-box">
        No items yet. <Link to="/collection/new">Add your first model</Link> to see its value
        here.
      </div>
    );
  } else {
    const percent =
      portfolio.totalPurchasePrice > 0
        ? (portfolio.profitLoss / portfolio.totalPurchasePrice) * 100
        : 0;
    const profitClass = portfolio.profitLoss >= 0 ? 'stat-positive' : 'stat-negative';

    body = (
      <>
        <div className="stats-grid">
          <div className="card">
            <span className="muted">Models owned</span>
            <strong className="stat-value">{formatModelCount(portfolio.itemCount)}</strong>
          </div>
          <div className="card">
            <span className="muted">Total purchase cost</span>
            <strong className="stat-value">{formatTry(portfolio.totalPurchasePrice)}</strong>
          </div>
          <div className="card">
            <span className="muted">Total current market value</span>
            <strong className="stat-value">{formatTry(portfolio.totalCurrentValue)}</strong>
          </div>
          <div className={`card ${profitClass}`}>
            <span className="muted">Total profit / loss</span>
            <strong className="stat-value">
              {formatSigned(portfolio.profitLoss)} ({percent >= 0 ? '+' : '−'}
              {Math.abs(percent).toFixed(1)}%)
            </strong>
          </div>
        </div>

        <Suspense fallback={<div className="state-box">Loading chart...</div>}>
          <PortfolioHistoryChart />
        </Suspense>

        <section className="card" aria-labelledby="valuation-title">
          <h2 id="valuation-title" className="card-title">
            Collection valuation breakdown
          </h2>
          <table className="valuation-table">
            <thead>
              <tr>
                <th scope="col">Model</th>
                <th scope="col">Paid</th>
                <th scope="col">Current value</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => {
                const hasPrice = item.model.currentPrice != null;
                return (
                  <tr key={item.id}>
                    <td>
                      {item.model.brand} {item.model.name}
                    </td>
                    <td>{formatTry(item.purchasePrice)}</td>
                    <td>{formatTry(hasPrice ? item.model.currentPrice : item.purchasePrice)}</td>
                    <td>
                      {hasPrice ? (
                        <span className="muted">
                          International listing price (eBay), converted to TRY
                        </span>
                      ) : (
                        <span className="badge badge-fallback">
                          No market price yet: uses the purchase price
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>
      </>
    );
  }

  return (
    <PageShell
      title="Portfolio dashboard"
      subtitle="International listing price (eBay), converted to TRY with the daily TCMB rate."
      operations={['getMyPortfolio', 'getMyPortfolioHistory']}
    >
      {body}
    </PageShell>
  );
}
