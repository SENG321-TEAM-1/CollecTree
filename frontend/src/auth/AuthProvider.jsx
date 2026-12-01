import { useCallback, useEffect, useMemo, useState } from 'react';
import { apiClient, getStoredToken, setStoredToken } from '../api/client';
import { AuthContext } from './authContext';

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => getStoredToken());
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(getStoredToken()));

  const clearSession = useCallback(() => {
    setStoredToken(null);
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);

    apiClient
      .getMe()
      .then((me) => {
        if (!cancelled) {
          setUser(me);
        }
      })
      .catch(() => {
        if (!cancelled) {
          clearSession();
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [token, clearSession]);

  const login = useCallback(async (credentials) => {
    const { accessToken } = await apiClient.login(credentials);
    setStoredToken(accessToken);
    setToken(accessToken);
    const me = await apiClient.getMe();
    setUser(me);
    return me;
  }, []);

  // The account exists as soon as `register` returns 201, so a failure of the
  // follow-up `getMe` must not be shown as a failed registration (a retry would
  // get 409). The effect above loads the user when the token changes.
  const register = useCallback(async (payload) => {
    const { accessToken } = await apiClient.register(payload);
    setStoredToken(accessToken);
    setToken(accessToken);
  }, []);

  const logout = useCallback(() => {
    clearSession();
  }, [clearSession]);

  const value = useMemo(
    () => ({
      token,
      user,
      loading,
      isAuthenticated: Boolean(token),
      login,
      register,
      logout,
    }),
    [token, user, loading, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
