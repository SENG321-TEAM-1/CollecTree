import { USE_MOCKS } from '../api/client';

/**
 * Title, subtitle, and body of a page. The OpenAPI operations of the page are shown only
 * with the mock API, as a hint for development; users of the real system do not see them.
 */
export function PageShell({ title, subtitle, operations = [], children }) {
  return (
    <section className="page">
      <header className="page-header">
        <div>
          <h1 className="page-title">{title}</h1>
          {subtitle && <p className="page-subtitle">{subtitle}</p>}
        </div>
        {USE_MOCKS && operations.length > 0 && (
          <div className="op-list" aria-label="OpenAPI operations">
            {operations.map((op) => (
              <code key={op} className="op-chip">
                {op}
              </code>
            ))}
          </div>
        )}
      </header>
      <div className="page-body">{children}</div>
    </section>
  );
}
