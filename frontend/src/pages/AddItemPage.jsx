import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { PageShell } from '../components/PageShell';

export function AddItemPage() {
  const [models, setModels] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    apiClient
      .searchModels({ limit: 20, offset: 0 })
      .then((data) => {
        if (!cancelled) setModels(data);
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
      title="Add Item"
      subtitle="Skeleton page for catalogue search and adding a model with purchase price, date, and trade status (#75)."
      operations={['searchModels', 'addItem']}
    >
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="card">
        <p className="muted">
          Sample catalogue entries loaded ({models.length}):
        </p>
        <ul className="simple-list">
          {models.map((model) => (
            <li key={model.id}>
              <strong>{model.brand}</strong> — {model.name} ({model.scale})
            </li>
          ))}
        </ul>
        <div className="card-actions">
          <Link to="/collection" className="btn btn-secondary">
            Back to My Collection
          </Link>
        </div>
      </div>
    </PageShell>
  );
}
