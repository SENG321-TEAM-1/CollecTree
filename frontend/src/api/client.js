import { ApiError, fromProblemResponse } from './errors';
import {
  mockCollectionItems,
  mockConversations,
  mockCurrentUser,
  mockMessages,
  mockModels,
  mockOffers,
  mockPortfolio,
  mockPortfolioHistory,
  mockPriceHistory,
  mockPublicCollectionItems,
  mockPublicUser,
} from './mockData';

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
export const TOKEN_STORAGE_KEY = 'collectree_access_token';

/**
 * Mock mode is enabled only in the Vite dev server (unless VITE_USE_MOCKS=false).
 * Production builds always call the live backend API.
 */
export const USE_MOCKS = import.meta.env.DEV && import.meta.env.VITE_USE_MOCKS !== 'false';

export function getStoredToken() {
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token) {
  if (token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

/**
 * Build a query string from an object, skipping undefined, null, and empty values.
 */
function buildQuery(params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, String(value));
    }
  });
  const qs = search.toString();
  return qs ? `?${qs}` : '';
}

/**
 * Low-level HTTP request helper for /api/v1.
 * - Automatically attaches `Authorization: Bearer <token>` when a JWT is stored.
 * - Parses RFC 7807 `application/problem+json` error responses into ApiError.
 *
 * @param {string} path - Path relative to /api/v1 (e.g. "/models")
 * @param {RequestInit} [options]
 * @returns {Promise<any>}
 */
export async function apiRequest(path, options = {}) {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});

  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers,
    });
  } catch {
    throw new ApiError({
      message: 'Could not reach the server. Check your connection and try again.',
      status: 0,
      code: 'NETWORK_ERROR',
    });
  }

  if (response.status === 204) {
    return null;
  }

  const contentType = response.headers.get('content-type') || '';
  const isJson =
    contentType.includes('application/json') ||
    contentType.includes('application/problem+json');

  const payload = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    throw fromProblemResponse(response.status, payload);
  }

  return payload;
}

/**
 * Typed operation helpers matching api/openapi.yaml operationIds.
 * Each helper returns mock data when USE_MOCKS is true and calls /api/v1 when false.
 */
export const apiClient = {
  // System
  getHealth() {
    if (USE_MOCKS) return Promise.resolve({ status: 'ok' });
    return apiRequest('/health');
  },

  // Auth
  register(payload) {
    if (USE_MOCKS) {
      return Promise.resolve({ accessToken: 'mock-jwt-token' });
    }
    return apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  login(payload) {
    if (USE_MOCKS) {
      return Promise.resolve({ accessToken: 'mock-jwt-token' });
    }
    return apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  getMe() {
    if (USE_MOCKS) {
      return Promise.resolve(mockCurrentUser);
    }
    return apiRequest('/auth/me');
  },

  // Users
  getUserProfile(username) {
    if (USE_MOCKS) {
      const normalized = (username || '').trim().toLowerCase();
      if (normalized === mockCurrentUser.username.toLowerCase()) {
        return Promise.resolve(mockCurrentUser);
      }
      if (normalized === mockPublicUser.username.toLowerCase()) {
        return Promise.resolve(mockPublicUser);
      }
      return Promise.reject(
        new ApiError({
          message: 'This user does not exist.',
          status: 404,
          code: 'USER_NOT_FOUND',
        }),
      );
    }
    return apiRequest(`/users/${encodeURIComponent(username)}`);
  },

  // Catalog
  searchModels(params = {}) {
    if (USE_MOCKS) {
      const q = (params.q || '').trim().toLowerCase();
      const filtered = mockModels.filter(
        (m) =>
          (!q ||
            m.name.toLowerCase().includes(q) ||
            m.brand.toLowerCase().includes(q) ||
            (m.series || '').toLowerCase().includes(q)) &&
          (!params.brand || m.brand === params.brand) &&
          (!params.scale || m.scale === params.scale) &&
          (!params.series || m.series === params.series),
      );
      return Promise.resolve([...filtered]);
    }
    return apiRequest(`/models${buildQuery(params)}`);
  },

  // Pricing
  getPriceHistory(modelId) {
    if (USE_MOCKS) {
      return Promise.resolve(mockPriceHistory);
    }
    return apiRequest(`/models/${encodeURIComponent(modelId)}/prices`);
  },

  getMyPortfolio() {
    if (USE_MOCKS) {
      return Promise.resolve(mockPortfolio);
    }
    return apiRequest('/me/portfolio');
  },

  getMyPortfolioHistory(params = {}) {
    if (USE_MOCKS) {
      return Promise.resolve(mockPortfolioHistory);
    }
    return apiRequest(`/me/portfolio/history${buildQuery(params)}`);
  },

  // Collection
  listUserItems(username, params = {}) {
    if (USE_MOCKS) {
      const normalized = (username || '').trim().toLowerCase();
      let source;
      if (normalized === mockCurrentUser.username.toLowerCase()) {
        source = mockCollectionItems;
      } else if (normalized === mockPublicUser.username.toLowerCase()) {
        source = mockPublicCollectionItems;
      } else {
        return Promise.reject(
          new ApiError({
            message: 'This user does not exist.',
            status: 404,
            code: 'USER_NOT_FOUND',
          }),
        );
      }
      const brand = (params.brand || '').trim().toLowerCase();
      const scale = (params.scale || '').trim().toLowerCase();
      const series = (params.series || '').trim().toLowerCase();
      const filtered = source.filter(
        (item) =>
          (!brand || item.model.brand.toLowerCase() === brand) &&
          (!scale || item.model.scale.toLowerCase() === scale) &&
          (!series || (item.model.series || '').toLowerCase() === series),
      );
      const offset = Number(params.offset ?? 0);
      const limit = Number(params.limit ?? 20);
      return Promise.resolve(filtered.slice(offset, offset + limit));
    }
    return apiRequest(`/users/${encodeURIComponent(username)}/items${buildQuery(params)}`);
  },

  addItem(payload) {
    if (USE_MOCKS) {
      const model = mockModels.find((m) => m.id === Number(payload.modelId)) || mockModels[0];
      const created = {
        id: Date.now(),
        owner: mockCurrentUser.username,
        model,
        openForTrade: Boolean(payload.openForTrade),
        purchasePrice: Number(payload.purchasePrice),
        purchaseDate: payload.purchaseDate,
      };
      mockCollectionItems.unshift(created);
      return Promise.resolve(created);
    }
    return apiRequest('/items', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateItem(itemId, payload) {
    if (USE_MOCKS) {
      const existing =
        mockCollectionItems.find((i) => i.id === Number(itemId)) || mockCollectionItems[0];
      return Promise.resolve({ ...existing, ...payload });
    }
    return apiRequest(`/items/${encodeURIComponent(itemId)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  },

  deleteItem(itemId) {
    if (USE_MOCKS) {
      return Promise.resolve(null);
    }
    return apiRequest(`/items/${encodeURIComponent(itemId)}`, {
      method: 'DELETE',
    });
  },

  // Offers
  listMyOffers() {
    if (USE_MOCKS) {
      return Promise.resolve(mockOffers.map((o) => ({ ...o })));
    }
    return apiRequest('/offers');
  },

  createOffer(payload) {
    if (USE_MOCKS) {
      const created = {
        id: Date.now(),
        sender: mockCurrentUser.username,
        receiver: mockPublicUser.username,
        targetItemId: Number(payload.targetItemId),
        offeredItemIds: payload.offeredItemIds || [],
        cashAmount: payload.cashAmount ?? 0,
        status: 'PENDING',
        createdAt: new Date().toISOString(),
      };
      mockOffers.unshift(created);
      return Promise.resolve({ ...created });
    }
    return apiRequest('/offers', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateOfferStatus(offerId, status) {
    if (USE_MOCKS) {
      const target = mockOffers.find((o) => o.id === Number(offerId));
      if (target) {
        target.status = status;
        if (status === 'ACCEPTED') {
          const usedIds = new Set([target.targetItemId, ...(target.offeredItemIds || [])]);
          mockOffers.forEach((other) => {
            if (other.id !== target.id && other.status === 'PENDING') {
              const otherIds = [other.targetItemId, ...(other.offeredItemIds || [])];
              if (otherIds.some((id) => usedIds.has(id))) {
                other.status = 'CANCELLED';
              }
            }
          });
        }
        return Promise.resolve({ ...target });
      }
      return Promise.resolve({ ...mockOffers[0], status });
    }
    return apiRequest(`/offers/${encodeURIComponent(offerId)}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    });
  },

  // Messaging
  listConversations() {
    if (USE_MOCKS) {
      return Promise.resolve(mockConversations);
    }
    return apiRequest('/conversations');
  },

  startConversation(username) {
    if (USE_MOCKS) {
      return Promise.resolve({
        id: 14,
        otherUser: username,
        lastMessage: '',
      });
    }
    return apiRequest('/conversations', {
      method: 'POST',
      body: JSON.stringify({ username }),
    });
  },

  listMessages(conversationId) {
    if (USE_MOCKS) {
      return Promise.resolve(mockMessages);
    }
    return apiRequest(`/conversations/${encodeURIComponent(conversationId)}/messages`);
  },

  sendMessage(conversationId, text) {
    if (USE_MOCKS) {
      return Promise.resolve({
        id: Date.now(),
        sender: mockCurrentUser.username,
        text,
        sentAt: new Date().toISOString(),
      });
    }
    return apiRequest(`/conversations/${encodeURIComponent(conversationId)}/messages`, {
      method: 'POST',
      body: JSON.stringify({ text }),
    });
  },
};
