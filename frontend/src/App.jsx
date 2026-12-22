import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './auth/AuthProvider';
import { ProtectedRoute } from './auth/ProtectedRoute';
import { Layout } from './components/Layout';
import { AddItemPage } from './pages/AddItemPage';
import { ConversationDetailPage } from './pages/ConversationDetailPage';
import { ConversationsPage } from './pages/ConversationsPage';
import { EditItemPage } from './pages/EditItemPage';
import { ExplorePage } from './pages/ExplorePage';
import { LoginPage } from './pages/LoginPage';
import { MakeOfferPage } from './pages/MakeOfferPage';
import { ModelPriceHistoryPage } from './pages/ModelPriceHistoryPage';
import { MyCollectionPage } from './pages/MyCollectionPage';
import { MyOffersPage } from './pages/MyOffersPage';
import { PortfolioPage } from './pages/PortfolioPage';
import { PublicProfilePage } from './pages/PublicProfilePage';
import { RegisterPage } from './pages/RegisterPage';

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Navigate to="/collection" replace />} />

            {/* Public routes */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/explore" element={<ExplorePage />} />
            <Route path="/users/:username" element={<PublicProfilePage />} />
            <Route path="/models/:modelId/prices" element={<ModelPriceHistoryPage />} />

            {/* Protected routes */}
            <Route
              path="/collection"
              element={
                <ProtectedRoute>
                  <MyCollectionPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/collection/new"
              element={
                <ProtectedRoute>
                  <AddItemPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/items/:itemId/edit"
              element={
                <ProtectedRoute>
                  <EditItemPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/portfolio"
              element={
                <ProtectedRoute>
                  <PortfolioPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/items/:itemId/offer"
              element={
                <ProtectedRoute>
                  <MakeOfferPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/offers"
              element={
                <ProtectedRoute>
                  <MyOffersPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/messages"
              element={
                <ProtectedRoute>
                  <ConversationsPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/messages/:conversationId"
              element={
                <ProtectedRoute>
                  <ConversationDetailPage />
                </ProtectedRoute>
              }
            />

            <Route path="*" element={<Navigate to="/collection" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
