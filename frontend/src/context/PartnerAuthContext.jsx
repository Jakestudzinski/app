import { createContext, useContext, useState, useEffect } from 'react';

const PartnerAuthContext = createContext(null);
const API = process.env.REACT_APP_BACKEND_URL;

export const usePartnerAuth = () => {
  const ctx = useContext(PartnerAuthContext);
  if (!ctx) throw new Error('usePartnerAuth must be used within PartnerAuthProvider');
  return ctx;
};

export const PartnerAuthProvider = ({ children }) => {
  const [token, setToken] = useState(localStorage.getItem('partner_token'));
  const [partner, setPartner] = useState(() => {
    const s = localStorage.getItem('partner_data');
    return s ? JSON.parse(s) : null;
  });

  const login = async (username, password) => {
    const res = await fetch(`${API}/api/partners/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) throw new Error('Invalid credentials');
    const data = await res.json();
    setToken(data.token);
    setPartner(data.partner);
    localStorage.setItem('partner_token', data.token);
    localStorage.setItem('partner_data', JSON.stringify(data.partner));
  };

  const logout = () => {
    setToken(null);
    setPartner(null);
    localStorage.removeItem('partner_token');
    localStorage.removeItem('partner_data');
  };

  return (
    <PartnerAuthContext.Provider value={{ token, partner, login, logout, isAuthenticated: !!token }}>
      {children}
    </PartnerAuthContext.Provider>
  );
};
