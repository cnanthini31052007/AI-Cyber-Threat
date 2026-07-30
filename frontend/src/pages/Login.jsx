import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Shield, Eye, EyeOff, Lock, User, AlertCircle } from 'lucide-react';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPwd, setShowPwd]   = useState(false);
  const { login, loading, error, clearError } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await login(username, password);
    if (result.success) navigate('/dashboard');
  };

  return (
    <div className="login-page">
      <div className="login-bg-grid" />
      <div className="login-bg-orb orb1" />
      <div className="login-bg-orb orb2" />

      {/* Floating particles */}
      <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none' }}>
        {[...Array(20)].map((_, i) => (
          <div key={i} style={{
            position: 'absolute',
            width: Math.random() * 3 + 1 + 'px',
            height: Math.random() * 3 + 1 + 'px',
            background: i % 2 === 0 ? '#00d4ff' : '#00ff88',
            borderRadius: '50%',
            left: Math.random() * 100 + '%',
            top: Math.random() * 100 + '%',
            opacity: Math.random() * 0.4 + 0.1,
            animation: `orb-float ${Math.random() * 8 + 4}s ease-in-out infinite`,
            animationDelay: Math.random() * 4 + 's',
          }} />
        ))}
      </div>

      <div className="glass-card login-card">
        {/* Logo */}
        <div className="login-logo">
          <div className="login-logo-icon">🛡️</div>
          <div>
            <div className="login-title">CyberShield AI</div>
            <div className="login-subtitle">Threat Detection System</div>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="login-error" style={{ marginBottom: 16 }}>
            <AlertCircle size={15} />
            {error}
          </div>
        )}

        {/* Form */}
        <form className="login-form" onSubmit={handleSubmit}>
          <div className="input-group">
            <label className="input-label">Username</label>
            <div className="input-with-icon">
              <User size={16} className="input-icon" />
              <input
                id="input-username"
                type="text"
                className="input-field"
                placeholder="Enter admin username"
                value={username}
                onChange={e => { setUsername(e.target.value); clearError(); }}
                required
                autoComplete="username"
              />
            </div>
          </div>

          <div className="input-group">
            <label className="input-label">Password</label>
            <div className="input-with-icon" style={{ position: 'relative' }}>
              <Lock size={16} className="input-icon" />
              <input
                id="input-password"
                type={showPwd ? 'text' : 'password'}
                className="input-field"
                placeholder="Enter password"
                value={password}
                onChange={e => { setPassword(e.target.value); clearError(); }}
                required
                autoComplete="current-password"
                style={{ paddingRight: 44 }}
              />
              <button
                type="button"
                id="btn-toggle-password"
                onClick={() => setShowPwd(v => !v)}
                style={{
                  position: 'absolute', right: 12, top: '50%',
                  transform: 'translateY(-50%)', background: 'none',
                  border: 'none', cursor: 'pointer', color: 'var(--text-muted)'
                }}
              >
                {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
          </div>

          <button
            id="btn-login"
            type="submit"
            className="btn btn-primary login-submit"
            disabled={loading}
          >
            {loading
              ? <><span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Authenticating...</>
              : <><Shield size={16} /> Access Dashboard</>
            }
          </button>
        </form>

        {/* Demo hint */}
        <div className="login-hint">
          <p>Demo credentials: <strong>admin</strong> / <strong>CyberAdmin@2024</strong></p>
        </div>
      </div>
    </div>
  );
}
