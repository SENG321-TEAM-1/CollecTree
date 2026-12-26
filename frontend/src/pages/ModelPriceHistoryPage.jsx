import { useEffect, useState } from 'react';
import { useLocation, useParams } from 'react-router-dom';
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';
import { PRIMARY_COLOR } from '../theme';
import { latestPrice, priceHistoryTitle } from './priceHistory';

const tryFormat = new Intl.NumberFormat('en-US', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});
const axisFormat = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });

function formatTry(value) {
  return `${tryFormat.format(value)} TRY`;
}

function PriceTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <strong>{label}</strong>
      <div>{formatTry(payload[0].value)}</div>
    </div>
  );
}

/**
 * US-08: daily market price of one catalogue model (screen 7). The collection and the
 * public profile pass the model in the link state, so the title shows its name.
 */
export function ModelPriceHistoryPage() {
  const { modelId } = useParams();
  const location = useLocation();
  const model = location.state?.model;
  const [points, setPoints] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    setPoints(null);
    setError('');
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

  const latest = latestPrice(points || []);
  const details = model
    ? [`Scale: ${model.scale}`, model.series && `Series: ${model.series}`]
        .filter(Boolean)
        .join(' · ')
    : '';

  let body;
  if (error) {
    body = (
      <div className="alert alert-error" role="alert">
        {error}
      </div>
    );
  } else if (points === null) {
    body = (
      <div className="state-box" role="status">
        Loading prices...
      </div>
    );
  } else if (!latest) {
    body = (
      <div className="state-box">
        No market price yet. The price appears after the next daily update.
      </div>
    );
  } else {
    body = (
      <>
        <section className="card price-latest" aria-label="Latest market price">
          <span className="muted">Latest new-in-box market price ({latest.date})</span>
          <strong className="price-latest-value">{formatTry(latest.price)}</strong>
          <small className="muted">
            International listing price (eBay), converted to TRY with the daily TCMB rate.
          </small>
        </section>

        <section className="card chart-card" aria-labelledby="price-history-title">
          <h2 id="price-history-title" className="card-title">
            Daily market price (TRY)
          </h2>
          <div className="chart-frame">
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={points} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis
                  dataKey="date"
                  tick={{ fill: 'var(--muted)', fontSize: 12 }}
                  axisLine={{ stroke: 'var(--border)' }}
                  tickLine={false}
                  tickMargin={8}
                  minTickGap={24}
                />
                <YAxis
                  tickFormatter={(value) => axisFormat.format(value)}
                  tick={{ fill: 'var(--muted)', fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  width={56}
                  domain={['auto', 'auto']}
                />
                <Tooltip
                  content={<PriceTooltip />}
                  cursor={{ stroke: 'var(--muted)', strokeWidth: 1 }}
                />
                <Line
                  type="monotone"
                  dataKey="price"
                  name="Market price"
                  stroke={PRIMARY_COLOR}
                  strokeWidth={2}
                  dot={{ r: 4, fill: PRIMARY_COLOR }}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <details className="chart-table">
            <summary>Show as a table</summary>
            <table>
              <thead>
                <tr>
                  <th scope="col">Date</th>
                  <th scope="col">Market price</th>
                </tr>
              </thead>
              <tbody>
                {points.map((point) => (
                  <tr key={point.date}>
                    <td>{point.date}</td>
                    <td>{formatTry(point.price)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </section>
      </>
    );
  }

  return (
    <PageShell
      title={priceHistoryTitle(model, modelId)}
      subtitle={details || 'Market price history of a catalogue model.'}
      operations={['getPriceHistory']}
    >
      {body}
    </PageShell>
  );
}
