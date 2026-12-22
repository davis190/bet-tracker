import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { UserProfileProvider } from './contexts/UserProfileContext';
import { ProtectedRoute } from './components/shared/ProtectedRoute';
import { FeedbackLink } from './components/shared/FeedbackLink';
import { useAuth } from './contexts/AuthContext';
import { apiClient } from './services/api';

/** "Report a problem or idea" (App Hub feedback) — signed-in people only; the public dashboard stays clean. */
function FeedbackFooter() {
  const { isAuthenticated } = useAuth();
  if (!isAuthenticated) return null;
  return (
    <footer style={{ textAlign: 'center', padding: '24px 0 16px' }}>
      <FeedbackLink send={(b) => apiClient.submitFeedback(b)} />
    </footer>
  );
}
import { Dashboard } from './pages/Dashboard';
import { Login } from './pages/Login';
import { Admin } from './pages/Admin';
import { Settings } from './pages/Settings';
import { UserManagement } from './pages/UserManagement';

function App() {
  return (
    <AuthProvider>
      <UserProfileProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/login" element={<Login />} />
            <Route
              path="/admin"
              element={
                <ProtectedRoute>
                  <Admin />
                </ProtectedRoute>
              }
            />
            <Route
              path="/settings"
              element={
                <ProtectedRoute>
                  <Settings />
                </ProtectedRoute>
              }
            />
            <Route
              path="/user-management"
              element={
                <ProtectedRoute>
                  <UserManagement />
                </ProtectedRoute>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
          <FeedbackFooter />
        </BrowserRouter>
      </UserProfileProvider>
    </AuthProvider>
  );
}

export default App;

