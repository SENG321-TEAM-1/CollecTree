import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import {
  describeCreateError,
  todayIsoDate,
  validateNewItemForm,
} from '../collection/itemForm';
import { PageShell } from '../components/PageShell';

const SEARCH_DEBOUNCE_MS = 200;

/**
 * US-02.2 (#75): add item form with live catalogue search, screen 4 in
 * docs/design/screens/04-add-item.png. Calls `searchModels` while typing and
 * `addItem` on submit; on 201 returns to My collection where the new item appears.
 */
export function AddItemPage() {
  const navigate = useNavigate();

  const [query, setQuery] = useState('');
  const [models, setModels] = useState([]);
  const [searching, setSearching] = useState(true);
  const [searchError, setSearchError] = useState('');

  const [selectedModel, setSelectedModel] = useState(null);
  const [values, setValues] = useState({
    purchasePrice: '',
    purchaseDate: todayIsoDate(),
    openForTrade: false,
  });
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setSearching(true);
    setSearchError('');

    const timer = window.setTimeout(() => {
      apiClient
        .searchModels({ q: query.trim() || undefined, limit: 20, offset: 0 })
        .then((data) => {
          if (!cancelled) {
            setModels(data);
          }
        })
        .catch((err) => {
          if (!cancelled) {
            setSearchError(getErrorMessage(err));
          }
        })
        .finally(() => {
          if (!cancelled) {
            setSearching(false);
          }
        });
    }, SEARCH_DEBOUNCE_MS);

    return () => {
      cancelled = true;
      window.clearTimeout(timer);
    };
  }, [query]);

  function clearFieldError(name) {
    setFieldErrors((current) => {
      if (!current[name]) return current;
      const next = { ...current };
      delete next[name];
      return next;
    });
  }

  function handleSelectModel(model) {
    setSelectedModel(model);
    clearFieldError('modelId');
    setFormError('');
  }

  function handleChange(event) {
    const { name, type, checked, value } = event.target;
    setValues((current) => ({ ...current, [name]: type === 'checkbox' ? checked : value }));
    clearFieldError(name);
    setFormError('');
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError('');

    const form = {
      modelId: selectedModel?.id ?? null,
      purchasePrice: values.purchasePrice.trim(),
      purchaseDate: values.purchaseDate,
      openForTrade: values.openForTrade,
    };

    const errors = validateNewItemForm(form);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setSubmitting(true);
    try {
      await apiClient.addItem({
        modelId: form.modelId,
        purchasePrice: Number(form.purchasePrice),
        purchaseDate: form.purchaseDate,
        openForTrade: form.openForTrade,
      });
      navigate('/collection', { replace: true });
    } catch (err) {
      const described = describeCreateError(err);
      setFieldErrors(described.fieldErrors);
      setFormError(described.formError);
      setSubmitting(false);
    }
  }

  function fieldProps(name) {
    const error = fieldErrors[name];
    return {
      id: `add-${name}`,
      name,
      value: values[name],
      onChange: handleChange,
      'aria-invalid': error ? true : undefined,
      'aria-describedby': error ? `add-${name}-error` : undefined,
      className: error ? 'input-error' : undefined,
    };
  }

  function fieldMessage(name, hint) {
    const error = fieldErrors[name];
    if (error) {
      return (
        <small id={`add-${name}-error`} className="field-error">
          {error}
        </small>
      );
    }
    return hint ? <small className="field-hint">{hint}</small> : null;
  }

  return (
    <PageShell
      title="Add a Model to My Collection"
      subtitle="Step 1: Search and select a catalogue model. Step 2: Enter your purchase price and date."
      operations={['searchModels', 'addItem']}
    >
      <form className="card form-card form-card-wide" onSubmit={handleSubmit} noValidate>
        {formError && (
          <div className="alert alert-error" role="alert">
            {formError}
          </div>
        )}

        <div className="field">
          <label htmlFor="add-search">1. Search catalogue model</label>
          <input
            id="add-search"
            type="search"
            placeholder="Type a model name, brand, or series (e.g. Skyline, MiniGT, Boulevard)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <small className="field-hint">
            Results update as you type. Market values show international listing prices (eBay),
            converted to TRY.
          </small>
        </div>

        {searchError && (
          <div className="alert alert-error" role="alert">
            {searchError}
          </div>
        )}

        <div
          className={fieldErrors.modelId ? 'model-picker model-picker-error' : 'model-picker'}
          role="listbox"
          aria-label="Catalogue search results"
        >
          {searching ? (
            <div className="model-picker-empty" role="status">
              Searching catalogue...
            </div>
          ) : models.length === 0 ? (
            <div className="model-picker-empty">No models found</div>
          ) : (
            models.map((model) => {
              const isSelected = selectedModel?.id === model.id;
              return (
                <button
                  key={model.id}
                  type="button"
                  role="option"
                  aria-selected={isSelected}
                  className={isSelected ? 'model-option model-option-selected' : 'model-option'}
                  onClick={() => handleSelectModel(model)}
                >
                  <strong>
                    {model.brand} — {model.name}
                  </strong>
                  <span className="model-option-meta">
                    Scale: {model.scale}
                    {model.series ? ` · Series: ${model.series}` : ''} ·{' '}
                    {model.currentPrice != null
                      ? `Market value: ${model.currentPrice.toFixed(2)} TRY`
                      : 'No market price yet'}
                  </span>
                </button>
              );
            })
          )}
        </div>
        {fieldMessage('modelId')}

        {selectedModel && (
          <div className="readonly-box">
            <small className="readonly-label">Selected catalogue model</small>
            <strong>
              {selectedModel.brand} — {selectedModel.name}
            </strong>
            <small className="muted">
              Scale: {selectedModel.scale}
              {selectedModel.series ? ` · Series: ${selectedModel.series}` : ''} ·{' '}
              {selectedModel.currentPrice != null
                ? `Current market value: ${selectedModel.currentPrice.toFixed(2)} TRY`
                : 'No market price yet'}
            </small>
          </div>
        )}

        <div className="form-grid">
          <div className="field">
            <label htmlFor="add-purchasePrice">2. Purchase price (TRY)</label>
            <input
              type="text"
              inputMode="decimal"
              placeholder="e.g. 450.00"
              {...fieldProps('purchasePrice')}
            />
            {fieldMessage('purchasePrice', 'Private — visible only to you (BR-02).')}
          </div>

          <div className="field">
            <label htmlFor="add-purchaseDate">Purchase date</label>
            <input type="date" max={todayIsoDate()} {...fieldProps('purchaseDate')} />
            {fieldMessage('purchaseDate')}
          </div>
        </div>

        <div className="toggle-row">
          <input
            id="add-openForTrade"
            name="openForTrade"
            type="checkbox"
            aria-describedby="add-openForTrade-hint"
            checked={values.openForTrade}
            onChange={handleChange}
          />
          <div>
            <label htmlFor="add-openForTrade">Open for trade</label>
            <small id="add-openForTrade-hint" className="muted">
              Allow other collectors to send trade or cash offers for this item.
            </small>
          </div>
        </div>
        {fieldMessage('openForTrade')}

        <div className="form-actions">
          <Link to="/collection" className="btn btn-secondary">
            Cancel
          </Link>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Adding item...' : 'Add to My Collection'}
          </button>
        </div>
      </form>
    </PageShell>
  );
}
