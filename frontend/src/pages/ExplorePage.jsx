import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PageShell } from '../components/PageShell';
import { validateExploreUsername } from './exploreForm';

/**
 * #221: Explore page (/explore). Lets any visitor (logged in or not) open another
 * collector's public profile and collection by username.
 */
export function ExplorePage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [error, setError] = useState('');

  function handleChange(event) {
    setUsername(event.target.value);
    if (error) setError('');
  }

  function handleSubmit(event) {
    event.preventDefault();
    const result = validateExploreUsername(username);
    if (result.error) {
      setError(result.error);
      return;
    }
    navigate(`/users/${encodeURIComponent(result.username)}`);
  }

  return (
    <PageShell
      title="Explore"
      subtitle="Enter a collector's username to view their public profile and collection."
    >
      <form className="card form-card" onSubmit={handleSubmit} noValidate>
        <div className="field">
          <label htmlFor="explore-username">Username</label>
          <input
            id="explore-username"
            name="username"
            type="text"
            placeholder="e.g. ata_minigt"
            autoComplete="username"
            className={error ? 'input-error' : undefined}
            aria-invalid={Boolean(error)}
            aria-describedby={error ? 'explore-username-error' : 'explore-username-hint'}
            value={username}
            onChange={handleChange}
          />
          {error ? (
            <span id="explore-username-error" className="field-error" role="alert">
              {error}
            </span>
          ) : (
            <small id="explore-username-hint" className="field-hint">
              Surrounding spaces and a leading @ are removed automatically.
            </small>
          )}
        </div>

        <div className="form-actions">
          <button type="submit" className="btn btn-primary">
            View profile
          </button>
        </div>
      </form>
    </PageShell>
  );
}
