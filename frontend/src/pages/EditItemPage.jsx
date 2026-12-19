import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import {
  changedFields,
  describeUpdateError,
  findMyItem,
  toFormValues,
  validateItemForm,
} from '../collection/itemForm';
import { PageShell } from '../components/PageShell';

/**
 * US-10 (#107): edit item screen, screen 5 in docs/design/screens/05-edit-item.png.
 * The owner changes the purchase price, the purchase date, and the trade status with
 * `updateItem`; the model is read-only (BR-19).
 */
export function EditItemPage() {
  const { itemId } = useParams();
  const { user } = useAuth();

  const [item, setItem] = useState(null);
  const [loadError, setLoadError] = useState('');
  const [values, setValues] = useState(null);
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [pendingOffers, setPendingOffers] = useState(false);
  const [notice, setNotice] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!user) return undefined;
    let cancelled = false;
    setItem(null);
    setLoadError('');

    findMyItem(user.username, itemId)
      .then((found) => {
        if (cancelled) return;
        if (found) {
          setItem(found);
          setValues(toFormValues(found));
        } else {
          setLoadError('This item does not exist in your collection or was removed.');
        }
      })
      .catch((err) => {
        if (!cancelled) setLoadError(getErrorMessage(err));
      });

    return () => {
      cancelled = true;
    };
  }, [user, itemId]);

  function clearMessages() {
    setFormError('');
    setPendingOffers(false);
    setNotice('');
  }

  function handleChange(event) {
    const { name, type, checked, value } = event.target;
    setValues((current) => ({ ...current, [name]: type === 'checkbox' ? checked : value }));
    setNotice('');
    setFieldErrors((current) => {
      if (!current[name]) return current;
      const next = { ...current };
      delete next[name];
      return next;
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    clearMessages();

    const form = { ...values, purchasePrice: values.purchasePrice.trim() };
    const errors = validateItemForm(form);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return;

    const changes = changedFields(item, form);
    if (Object.keys(changes).length === 0) {
      setNotice('Nothing to save: change a field first.');
      return;
    }

    setSaving(true);
    try {
      const updated = await apiClient.updateItem(item.id, changes);
      setItem(updated);
      setValues(toFormValues(updated));
      setNotice('Changes saved.');
    } catch (err) {
      const described = describeUpdateError(err);
      setFieldErrors(described.fieldErrors);
      setFormError(described.formError);
      setPendingOffers(described.pendingOffers);
    } finally {
      setSaving(false);
    }
  }

  function fieldProps(name) {
    const error = fieldErrors[name];
    return {
      id: `edit-${name}`,
      name,
      value: values[name],
      onChange: handleChange,
      'aria-invalid': error ? true : undefined,
      'aria-describedby': error ? `edit-${name}-error` : undefined,
      className: error ? 'input-error' : undefined,
    };
  }

  function fieldMessage(name) {
    const error = fieldErrors[name];
    return error ? (
      <small id={`edit-${name}-error`} className="field-error">
        {error}
      </small>
    ) : null;
  }

  const backLink = (
    <Link to="/collection" className="btn btn-secondary">
      Back to collection
    </Link>
  );

  let body;
  if (loadError) {
    body = (
      <div className="card form-card form-card-wide">
        <div className="alert alert-error" role="alert">
          {loadError}
        </div>
        <div className="form-actions">{backLink}</div>
      </div>
    );
  } else if (!item) {
    body = (
      <div className="state-box" role="status">
        Loading item...
      </div>
    );
  } else {
    const { model } = item;
    body = (
      <form className="card form-card form-card-wide" onSubmit={handleSubmit} noValidate>
        <div className="readonly-box">
          <small className="readonly-label">Catalogue model (cannot be changed)</small>
          <strong>
            {model.brand} — {model.name}
          </strong>
          <small className="muted">
            Scale: {model.scale} ·{' '}
            {model.currentPrice != null
              ? `Current market value: ${model.currentPrice.toFixed(2)} TRY`
              : 'No market price yet'}
          </small>
        </div>

        {formError && (
          <div className="alert alert-error" role="alert">
            {formError}
            {pendingOffers && (
              <>
                {' '}
                <Link to="/offers">Go to My offers</Link>
              </>
            )}
          </div>
        )}
        {notice && (
          <div className="alert alert-notice" role="status">
            {notice}
          </div>
        )}

        <div className="form-grid">
          <div className="field">
            <label htmlFor="edit-purchasePrice">Purchase price (TRY)</label>
            <input type="text" inputMode="decimal" {...fieldProps('purchasePrice')} />
            {fieldMessage('purchasePrice')}
          </div>
          <div className="field">
            <label htmlFor="edit-purchaseDate">Purchase date</label>
            <input type="date" {...fieldProps('purchaseDate')} />
            {fieldMessage('purchaseDate')}
          </div>
        </div>

        <div className="toggle-row">
          <input
            id="edit-openForTrade"
            name="openForTrade"
            type="checkbox"
            aria-describedby="edit-openForTrade-hint"
            checked={values.openForTrade}
            onChange={handleChange}
          />
          <div>
            <label htmlFor="edit-openForTrade">Open for trade</label>
            <small id="edit-openForTrade-hint" className="muted">
              Cannot be turned off while a pending offer targets this item.
            </small>
          </div>
        </div>
        {fieldMessage('openForTrade')}

        <div className="form-actions">
          {backLink}
          <button type="submit" className="btn btn-primary" disabled={saving}>
            {saving ? 'Saving...' : 'Save changes'}
          </button>
        </div>
      </form>
    );
  }

  return (
    <PageShell
      title={`Edit collection item #${itemId}`}
      subtitle="Change the purchase price, purchase date, or trade status of your item."
      operations={['updateItem']}
    >
      {body}
    </PageShell>
  );
}
