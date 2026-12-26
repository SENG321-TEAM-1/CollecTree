import { useEffect, useState } from 'react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { MUTED_COLOR, PRIMARY_COLOR } from '../theme';

/**
 * US-03 (#71): "Portfolio value vs. purchase cost over time" card of
 * docs/design/screens/06-portfolio-dashboard.png. It loads `getMyPortfolioHistory`
 * for the chosen dates itself, so the page only places <PortfolioHistoryChart />.
 *
 * One y-axis in TRY. The current value is the solid primary line; the purchase cost
 * is a dashed gray reference line, so the two differ by more than color.
 */
const SERIES = [
  { key: 'totalCurrentValue', name: 'Total current value', color: PRIMARY_COLOR, dash: undefined },
  { key: 'totalPurchasePrice', name: 'Total purchase price', color: MUTED_COLOR, dash: '6 4' },
];

const DEFAULT_DAYS = 30;

function isoDate(date) {
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${date.getFullYear()}-${month}-${day}`;
}

function defaultRange() {
  const to = new Date();
  const from = new Date(to);
  from.setDate(from.getDate() - DEFAULT_DAYS);
  return { from: isoDate(from), to: isoDate(to) };
}

const dayFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
const longDayFormat = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
});
const tryFormat = new Intl.NumberFormat('en-US', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});
const axisFormat = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 });

/** The dates of the API are calendar days; read them as local days, not UTC midnight. */
function parseDay(text) {
  const [year, month, day] = text.split('-').map(Number);
  return new Date(year, month - 1, day);
}

function formatTry(value) {
  return `${tryFormat.format(value)} TRY`;
}

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const point = payload[0].payload;
  const profit = point.totalCurrentValue - point.totalPurchasePrice;
  return (
    <div className="chart-tooltip">
      <strong>{longDayFormat.format(parseDay(label))}</strong>
      {SERIES.map((series) => (
        <div key={series.key} className="chart-tooltip-row">
          <span className="chart-swatch" style={{ borderColor: series.color }} aria-hidden="true" />
          <span>{series.name}</span>
          <span className="chart-tooltip-value">{formatTry(point[series.key])}</span>
        </div>
      ))}
      <div className="chart-tooltip-row chart-tooltip-total">
        <span />
        <span>Profit / loss</span>
        <span className="chart-tooltip-value">
          {profit >= 0 ? '+' : ''}
          {formatTry(profit)}
        </span>
      </div>
    </div>
  );
}

export function PortfolioHistoryChart() {
  const [range, setRange] = useState(defaultRange);
  const [points, setPoints] = useState(null);
  const [error, setError] = useState('');

  const rangeError = range.from && range.to && range.from > range.to
    ? 'The start date must be before the end date.'
    : '';

  useEffect(() => {
    if (rangeError || !range.from || !range.to) return undefined;
    let cancelled = false;
    setError('');

    apiClient
      .getMyPortfolioHistory({ from: range.from, to: range.to })
      .then((data) => {
        if (!cancelled) setPoints(data);
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err));
      });

    return () => {
      cancelled = true;
    };
  }, [range, rangeError]);

  function handleRange(event) {
    const { name, value } = event.target;
    setRange((current) => ({ ...current, [name]: value }));
  }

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
        Loading history...
      </div>
    );
  } else if (points.length === 0) {
    body = (
      <div className="state-box">
        No history for these dates yet. Add a model to your collection, and its value appears
        here from the next daily price update.
      </div>
    );
  } else {
    body = (
      <>
        <div className="chart-frame">
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={points} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
              <CartesianGrid stroke="var(--border)" vertical={false} />
              <XAxis
                dataKey="date"
                tickFormatter={(value) => dayFormat.format(parseDay(value))}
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
                width={48}
                domain={['auto', 'auto']}
              />
              <Tooltip
                content={<ChartTooltip />}
                cursor={{ stroke: 'var(--muted)', strokeWidth: 1 }}
              />
              <Legend
                verticalAlign="top"
                align="right"
                height={32}
                iconType="plainline"
                wrapperStyle={{ fontSize: 13 }}
                formatter={(value) => <span className="chart-legend-label">{value}</span>}
              />
              {SERIES.map((series) => (
                <Line
                  key={series.key}
                  type="monotone"
                  dataKey={series.key}
                  name={series.name}
                  stroke={series.color}
                  strokeWidth={2}
                  strokeDasharray={series.dash}
                  dot={points.length === 1 ? { r: 4, fill: series.color } : false}
                  activeDot={{ r: 5, stroke: 'var(--surface)', strokeWidth: 2 }}
                  isAnimationActive={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>

        <details className="chart-table">
          <summary>Show as a table</summary>
          <table>
            <thead>
              <tr>
                <th scope="col">Date</th>
                {SERIES.map((series) => (
                  <th key={series.key} scope="col">
                    {series.name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {points.map((point) => (
                <tr key={point.date}>
                  <td>{point.date}</td>
                  {SERIES.map((series) => (
                    <td key={series.key}>{formatTry(point[series.key])}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      </>
    );
  }

  return (
    <section className="card chart-card" aria-labelledby="portfolio-history-title">
      <div className="chart-header">
        <h2 id="portfolio-history-title" className="card-title">
          Portfolio value vs. purchase cost over time
        </h2>
        <div className="chart-range">
          <label>
            From
            <input type="date" name="from" value={range.from} max={range.to} onChange={handleRange} />
          </label>
          <label>
            To
            <input type="date" name="to" value={range.to} min={range.from} onChange={handleRange} />
          </label>
        </div>
      </div>
      {rangeError ? (
        <div className="alert alert-error" role="alert">
          {rangeError}
        </div>
      ) : (
        body
      )}
    </section>
  );
}
