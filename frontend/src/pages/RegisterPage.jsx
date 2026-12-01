import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/authContext';
import {
  PASSWORD_MIN,
  USERNAME_MAX,
  USERNAME_MIN,
  describeRegisterError,
  validateRegistration,
} from '../auth/registerValidation';
import { PageShell } from '../components/PageShell';

const EMPTY = { username: '', email: '', password: '' };

/**
 * US-01 (#4): registration page, screen 2 in docs/design/screens/02-register.png.
 * Calls `register`; on 201 the token is stored and the user goes to their collection.
 */
export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [values, setValues] = useState(EMPTY);
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    // The message under a field disappears as soon as the field is edited.
    setFieldErrors((current) => {
      if (!current[name]) return current;
      const next = { ...current };
      delete next[name];
      return next;
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError('');

    const payload = { ...values, username: values.username.trim(), email: values.email.trim() };
    const errors = validateRegistration(payload);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setSubmitting(true);
    try {
      await register(payload);
      navigate('/collection', { replace: true });
    } catch (err) {
      const described = describeRegisterError(err);
      setFieldErrors(described.fieldErrors);
      setFormError(described.formError);
      setSubmitting(false);
    }
  }

  function fieldProps(name) {
    const error = fieldErrors[name];
    return {
      id: `register-${name}`,
      name,
      value: values[name],
      onChange: handleChange,
      'aria-invalid': error ? true : undefined,
      'aria-describedby': error ? `register-${name}-error` : `register-${name}-hint`,
      className: error ? 'input-error' : undefined,
    };
  }

  function fieldMessage(name, hint) {
    const error = fieldErrors[name];
    if (error) {
      return (
        <small id={`register-${name}-error`} className="field-error">
          {error}
        </small>
      );
    }
    return hint ? (
      <small id={`register-${name}-hint`} className="field-hint">
        {hint}
      </small>
    ) : null;
  }

  return (
    <PageShell
      title="Create your collector account"
      subtitle="Start tracking your 1:64 and 1:18 diecast models."
      operations={['register']}
    >
      <form className="card form-card" onSubmit={handleSubmit} noValidate>
        {formError && (
          <div className="alert alert-error" role="alert">
            {formError}
          </div>
        )}

        <div className="field">
          <label htmlFor="register-username">
            Username ({USERNAME_MIN}–{USERNAME_MAX} characters, unique)
          </label>
          <input type="text" autoComplete="username" autoFocus {...fieldProps('username')} />
          {fieldMessage('username', 'Letters, digits, and _ . - only.')}
        </div>

        <div className="field">
          <label htmlFor="register-email">Email address</label>
          <input type="email" autoComplete="email" {...fieldProps('email')} />
          {fieldMessage('email')}
        </div>

        <div className="field">
          <label htmlFor="register-password">Password (minimum {PASSWORD_MIN} characters)</label>
          <input type="password" autoComplete="new-password" {...fieldProps('password')} />
          {fieldMessage('password')}
        </div>

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? 'Creating account...' : 'Create account'}
        </button>

        <p className="muted">
          Already registered? <Link to="/login">Log in</Link>
        </p>
      </form>
    </PageShell>
  );
}
