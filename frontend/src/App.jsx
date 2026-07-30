import { useState, useEffect } from 'react';
import {
  BrowserRouter, Routes, Route, Navigate, useLocation
} from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Sidebar from './components/Sidebar';
import Login    from './pages/Login';
import Dashboard from './pages/Dashboard';
import Threats   from './pages/Threats';
import Reports   from './pages/Reports';
import Alerts    from './pages/Alerts';
import { alertsAPI } from './api/client';

function PrivateRoute({ children }) {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" replace />;
}

function AppShell() {
  const { user } = useAuth();
  const location = useLocation();
  const isLogin  = location.pathname === '/login' || !user;
  const [unread, setUnread] = useState(0);

  useEffect(() => {
    if (!user) return;
    const fetchUnread = async () => {
      try {
        const res = await alertsAPI.list({ unread_only: true, page_size: 1 });
        setUnread(res.data?.unread_count || 0);
      } catch {}
    };
    fetchUnread();
    const iv = setInterval(fetchUnread, 30000);
    return () => clearInterval(iv);
  }, [user]);

  if (isLogin) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  }

  return (
    <div className="app-layout">
      <Sidebar unreadAlerts={unread} />
      <div className="main-content">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<PrivateRoute><Dashboard /></PrivateRoute>} />
          <Route path="/threats"   element={<PrivateRoute><Threats /></PrivateRoute>} />
          <Route path="/reports"   element={<PrivateRoute><Reports /></PrivateRoute>} />
          <Route path="/alerts"    element={<PrivateRoute><Alerts /></PrivateRoute>} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppShell />
      </BrowserRouter>
    </AuthProvider>
  );
}
