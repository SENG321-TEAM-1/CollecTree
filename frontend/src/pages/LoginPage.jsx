import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { USE_MOCKS } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || '/collection';

  // The mock user is filled in only in mock mode, so a real login starts empty.
  const [email, setEmail] = useState(USE_MOCKS ? 'ata@collectree.dev' : '');
  const [password, setPassword] = useState(USE_MOCKS ? 'password123' : '');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login({ email, password });
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(getErrorMessage(err));
      setPassword('');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <PageShell
      title="Log in"
      subtitle="Sign in to manage your diecast collection, portfolio, offers, and messages."
      operations={['login']}
    >
      <form className="card form-card" onSubmit={handleSubmit}>
        {error && (
          <div className="alert alert-error" role="alert">
            {error}
          </div>
        )}

        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>

        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? 'Logging in...' : 'Log in'}
        </button>

        <p className="muted">
          No account yet? <Link to="/register">Register</Link>
        </p>
      </form>
    </PageShell>
  );
}
