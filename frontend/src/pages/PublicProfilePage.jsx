import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { getErrorMessage } from '../api/errors';
import { useAuth } from '../auth/authContext';
import { PageShell } from '../components/PageShell';
import { openConversationWith } from '../messaging/openConversation';
import {
  EMPTY_FILTERS,
  EMPTY_FILTER_OPTIONS,
  collectFilterOptions,
  formatCollectionCount,
  hasActiveFilters,
  isUserNotFoundError,
  loadAllFilteredItems,
} from './publicProfileFilters';

function ProfileFilterBar({ username, filters, options, onChange, onClear }) {
  const active = hasActiveFilters(filters);

  return (
    <section className="card filter-bar" aria-label="Filter collection">
      <div className="filter-bar-header">
        <span className="filter-bar-label">Filter @{username}&apos;s collection</span>
        {active && (
          <button type="button" className="btn btn-secondary" onClick={onClear}>
            Clear filters
          </button>
        )}
      </div>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="public-filter-brand">Brand</label>
          <select
            id="public-filter-brand"
            name="brand"
            value={filters.brand}
            onChange={onChange}
          >
            <option value="">All brands</option>
            {options.brands.map((brand) => (
              <option key={brand} value={brand}>
                {brand}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="public-filter-scale">Scale</label>
          <select
            id="public-filter-scale"
            name="scale"
            value={filters.scale}
            onChange={onChange}
          >
            <option value="">All scales</option>
            {options.scales.map((scale) => (
              <option key={scale} value={scale}>
                {scale}
              </option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="public-filter-series">Series</label>
          <select
            id="public-filter-series"
            name="series"
            value={filters.series}
            onChange={onChange}
          >
            <option value="">All series</option>
            {options.series.map((seriesName) => (
              <option key={seriesName} value={seriesName}>
                {seriesName}
              </option>
            ))}
          </select>
        </div>
      </div>
    </section>
  );
}

function PublicCollectionSection({ loading, items, activeFilters, isOwnProfile }) {
  if (loading) {
    return (
      <div className="state-box" role="status">
        Loading collection...
      </div>
    );
  }

  if (items.length === 0) {
    const emptyText = activeFilters
      ? 'No items match the selected filters.'
      : 'This collector has no items in their collection yet.';
    return <div className="state-box">{emptyText}</div>;
  }

  return (
    <div className="card-grid">
      {items.map((item) => {
        const marketText =
          item.model.currentPrice != null
            ? `${item.model.currentPrice.toFixed(2)} TRY`
            : 'No market price yet';

        return (
          <article key={item.id} className="card">
            <div className="card-top">
              <span className="badge">{item.model.brand}</span>
              <span className="badge">{item.model.scale}</span>
              {item.model.series && <span className="badge">{item.model.series}</span>}
              {item.openForTrade && <span className="badge badge-open">Open for trade</span>}
            </div>
            <h2 className="card-title">{item.model.name}</h2>
            <p className="muted">Market value: {marketText}</p>
            <div className="card-actions">
              {item.openForTrade && !isOwnProfile && (
                <Link to={`/items/${item.id}/offer`} className="btn btn-primary">
                  Make offer
                </Link>
              )}
              <Link
                  to={`/models/${item.model.id}/prices`}
                  state={{ model: item.model }}
                  className="btn btn-secondary"
                >
                Price history
              </Link>
            </div>
          </article>
        );
      })}
    </div>
  );
}

/**
 * US-04.2 (#63): public collector profile and collection page with brand, scale,
 * and series filters (screen 8 in docs/design/screens/08-public-profile.svg).
 * Purchase prices and purchase dates are never shown on this page (BR-02).
 */
export function PublicProfilePage() {
  const { username = '' } = useParams();
  const [profile, setProfile] = useState(null);
  const [items, setItems] = useState([]);
  const [optionsByOwner, setOptionsByOwner] = useState({
    owner: '',
    options: EMPTY_FILTER_OPTIONS,
  });
  const [filterState, setFilterState] = useState({
    owner: '',
    ...EMPTY_FILTERS,
  });
  const [loadingProfile, setLoadingProfile] = useState(true);
  const [loadingItems, setLoadingItems] = useState(true);
  const [notFound, setNotFound] = useState(false);
  const [profileError, setProfileError] = useState('');
  const [itemsError, setItemsError] = useState('');
  const [actionError, setActionError] = useState('');
  const [opening, setOpening] = useState(false);

  const { isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const filters =
    filterState.owner === username
      ? { brand: filterState.brand, scale: filterState.scale, series: filterState.series }
      : EMPTY_FILTERS;
  const filterOptions =
    optionsByOwner.owner === username ? optionsByOwner.options : EMPTY_FILTER_OPTIONS;
  const { brand, scale, series } = filters;

  useEffect(() => {
    let cancelled = false;
    setProfile(null);
    setNotFound(false);
    setProfileError('');
    setActionError('');
    setLoadingProfile(true);

    apiClient
      .getUserProfile(username)
      .then((userData) => {
        if (!cancelled) {
          setProfile(userData);
        }
      })
      .catch((err) => {
        if (cancelled) return;
        if (isUserNotFoundError(err)) {
          setNotFound(true);
        } else {
          setProfileError(getErrorMessage(err));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoadingProfile(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [username]);

  useEffect(() => {
    let cancelled = false;
    const unfiltered = !brand.trim() && !scale.trim() && !series.trim();
    setItemsError('');
    setLoadingItems(true);

    loadAllFilteredItems(username, { brand, scale, series }, (target, params) =>
      apiClient.listUserItems(target, params),
    )
      .then((itemList) => {
        if (cancelled) return;
        setItems(itemList);
        if (unfiltered) {
          setOptionsByOwner({
            owner: username,
            options: collectFilterOptions(itemList),
          });
        }
      })
      .catch((err) => {
        if (cancelled) return;
        if (isUserNotFoundError(err)) {
          setItems([]);
          setNotFound(true);
        } else {
          setItemsError(getErrorMessage(err));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoadingItems(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [username, brand, scale, series]);

  function handleFilterChange(event) {
    const { name, value } = event.target;
    setFilterState((current) => {
      const base =
        current.owner === username
          ? { brand: current.brand, scale: current.scale, series: current.series }
          : EMPTY_FILTERS;
      return {
        owner: username,
        ...base,
        [name]: value,
      };
    });
  }

  function handleClearFilters() {
    setFilterState({
      owner: username,
      ...EMPTY_FILTERS,
    });
  }

  // US-05: a visitor is asked to log in first; an existing conversation is opened again.
  async function handleSendMessage() {
    if (!isAuthenticated) {
      navigate('/login', { state: { from: location } });
      return;
    }
    const targetUsername = profile?.username || username;
    setOpening(true);
    setActionError('');
    try {
      const conversationId = await openConversationWith(targetUsername);
      navigate(`/messages/${conversationId}`);
    } catch (err) {
      setActionError(getErrorMessage(err));
      setOpening(false);
    }
  }

  const displayUsername = profile?.username || username;
  const isOwnProfile = Boolean(
    user?.username &&
      displayUsername &&
      user.username.toLowerCase() === displayUsername.toLowerCase(),
  );
  const countPrefix =
    typeof profile?.itemCount === 'number'
      ? `${formatCollectionCount(profile.itemCount)} · `
      : '';
  const subtitle = `${countPrefix}Public collector profile and collection. Purchase prices and dates of other users are never shown (BR-02).`;

  return (
    <PageShell
      title={`@${displayUsername}`}
      subtitle={subtitle}
      operations={['getUserProfile', 'listUserItems']}
    >
      {notFound && (
        <div className="alert alert-error" role="alert">
          User not found: no collector with username <strong>@{username}</strong> exists.
        </div>
      )}

      {!notFound && profileError && (
        <div className="alert alert-error" role="alert">
          {profileError}
        </div>
      )}

      {!notFound && itemsError && (
        <div className="alert alert-error" role="alert">
          {itemsError}
        </div>
      )}

      {!notFound && actionError && (
        <div className="alert alert-error" role="alert">
          {actionError}
        </div>
      )}

      {!notFound && profile && !isOwnProfile && (
        <div className="toolbar">
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleSendMessage}
            disabled={opening}
          >
            {opening ? 'Opening...' : 'Send message'}
          </button>
        </div>
      )}

      {!notFound && !loadingProfile && (
        <ProfileFilterBar
          username={displayUsername}
          filters={filters}
          options={filterOptions}
          onChange={handleFilterChange}
          onClear={handleClearFilters}
        />
      )}

      {!notFound && (
        <PublicCollectionSection
          loading={loadingProfile || loadingItems}
          items={items}
          activeFilters={hasActiveFilters(filters)}
          isOwnProfile={isOwnProfile}
        />
      )}
    </PageShell>
  );
}
