import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { splitFieldErrors } from '../api/fieldErrors';
import { useAuth } from '../auth/authContext';
import { loadAllUserItems } from '../collection/loadAllUserItems';
import { PageShell } from '../components/PageShell';
import { OFFER_FIELDS, validateOfferForm } from '../offers/offerForm';

/**
 * US-09.2 (#78): make offer form, screen 9 in docs/design/screens/09-make-offer.png.
 * Loads the collector's own items, lets them pick items and/or cash in TRY (BR-06),
 * submits `createOffer`, and redirects to My Offers on 201.
 */
export function MakeOfferPage() {
  const { itemId } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [myItems, setMyItems] = useState(null);
  const [loadError, setLoadError] = useState('');
  const [selectedIds, setSelectedIds] = useState([]);
  const [cashAmount, setCashAmount] = useState('');
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (!user) return undefined;
    let cancelled = false;
    setLoadError('');

    loadAllUserItems(user.username, (username, params) =>
      apiClient.listUserItems(username, params),
    )
      .then((data) => {
        if (!cancelled) setMyItems(data);
      })
      .catch((err) => {
        if (!cancelled) setLoadError(getErrorMessage(err));
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  function toggleItem(id) {
    setFormError('');
    setSelectedIds((current) =>
      current.includes(id) ? current.filter((item) => item !== id) : [...current, id],
    );
  }

  function handleCashChange(event) {
    setCashAmount(event.target.value);
    setFormError('');
    setFieldErrors((current) => {
      if (!current.cashAmount) return current;
      const next = { ...current };
      delete next.cashAmount;
      return next;
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError('');

    const validation = validateOfferForm({
      offeredItemIds: selectedIds,
      cashAmount,
    });
    setFieldErrors(validation.fieldErrors);
    if (validation.formError || Object.keys(validation.fieldErrors).length > 0) {
      setFormError(validation.formError);
      return;
    }

    const trimmedCash = cashAmount.trim();
    const payload = {
      targetItemId: Number(itemId),
      offeredItemIds: selectedIds,
      cashAmount: trimmedCash === '' ? 0 : Number(trimmedCash),
    };

    setSubmitting(true);
    try {
      await apiClient.createOffer(payload);
      navigate('/offers', {
        replace: true,
        state: { notice: 'Offer sent with status Pending.', tab: 'sent' },
      });
    } catch (err) {
      const described = splitFieldErrors(err, OFFER_FIELDS);
      setFieldErrors(described.fieldErrors);
      setFormError(described.formError);
      setSubmitting(false);
    }
  }

  return (
    <PageShell
      title={`Make Offer for Item #${itemId}`}
      subtitle="Offer one or more of your items, a cash amount in TRY, or both (BR-06)."
      operations={['listUserItems', 'createOffer']}
    >
      <div className="alert alert-notice">
        Payment and delivery are handled by the users outside the platform.
      </div>

      <form className="card form-card form-card-wide" onSubmit={handleSubmit} noValidate>
        {formError && (
          <div className="alert alert-error" role="alert">
            {formError}
          </div>
        )}
        {loadError && (
          <div className="alert alert-error" role="alert">
            {loadError}
          </div>
        )}

        <div className="field">
          <span className="field-label">1. Choose items from your collection to offer (optional)</span>
          {myItems === null && !loadError ? (
            <div className="state-box" role="status">
              Loading your collection...
            </div>
          ) : myItems?.length === 0 ? (
            <div className="state-box">
              You have no items in your collection yet — you can still make a cash offer.
            </div>
          ) : (
            <div className="offer-item-picker" role="group" aria-label="Your items to offer">
              {myItems?.map((item) => {
                const checked = selectedIds.includes(item.id);
                return (
                  <label
                    key={item.id}
                    className={
                      checked ? 'model-option offer-item-option model-option-selected' : 'model-option offer-item-option'
                    }
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleItem(item.id)}
                    />
                    <span>
                      <strong>
                        {item.model.brand} — {item.model.name}
                      </strong>
                      <small className="model-option-meta">
                        Item #{item.id} · Scale: {item.model.scale} ·{' '}
                        {item.model.currentPrice != null
                          ? `Market value: ${item.model.currentPrice.toFixed(2)} TRY`
                          : 'No market price yet'}
                      </small>
                    </span>
                  </label>
                );
              })}
            </div>
          )}
        </div>

        <div className="field">
          <label htmlFor="offer-cashAmount">2. Cash amount to add in TRY (optional)</label>
          <input
            id="offer-cashAmount"
            name="cashAmount"
            type="text"
            inputMode="decimal"
            placeholder="e.g. 150.00"
            value={cashAmount}
            onChange={handleCashChange}
            aria-invalid={fieldErrors.cashAmount ? true : undefined}
            aria-describedby={fieldErrors.cashAmount ? 'offer-cashAmount-error' : undefined}
            className={fieldErrors.cashAmount ? 'input-error' : undefined}
          />
          {fieldErrors.cashAmount ? (
            <small id="offer-cashAmount-error" className="field-error">
              {fieldErrors.cashAmount}
            </small>
          ) : (
            <small className="field-hint">
              Leave empty or 0 if you are only offering items.
            </small>
          )}
        </div>

        <div className="form-actions">
          <Link to="/offers" className="btn btn-secondary">
            Cancel
          </Link>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Sending offer...' : 'Send offer'}
          </button>
        </div>
      </form>
    </PageShell>
  );
}
