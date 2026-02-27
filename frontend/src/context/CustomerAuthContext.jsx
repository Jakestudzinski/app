import { createContext, useContext, useState, useEffect } from 'react';

const CustomerAuthContext = createContext(null);
const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

export const CustomerAuthProvider = ({ children }) => {
  const [token, setToken] = useState(() => localStorage.getItem('redpep_customer_token'));
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      fetch(`${BACKEND_URL}/api/auth/me`, { headers: { Authorization: `Bearer ${token}` } })
        .then(r => r.ok ? r.json() : Promise.reject())
        .then(setCustomer)
        .catch(() => logout())
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [token]);

  const login = async (email, password) => {
    const res = await fetch(`${BACKEND_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    if (!res.ok) {
      let msg = 'Invalid email or wrong password';
      try { const d = await res.json(); msg = d.detail || msg; } catch {}
      throw new Error(msg);
    }
    const data = await res.json();
    localStorage.setItem('redpep_customer_token', data.token);
    setToken(data.token);
    setCustomer({ email: data.email, firstName: data.firstName, lastName: data.lastName });
    return data;
  };

  const register = async (email, password, firstName, lastName) => {
    const res = await fetch(`${BACKEND_URL}/api/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, firstName, lastName }),
    });
    if (!res.ok) { const d = await res.json(); throw new Error(d.detail); }
    const data = await res.json();
    localStorage.setItem('redpep_customer_token', data.token);
    setToken(data.token);
    setCustomer({ email: data.email, firstName: data.firstName, lastName: data.lastName });
    return data;
  };

  const logout = () => {
    localStorage.removeItem('redpep_customer_token');
    setToken(null);
    setCustomer(null);
  };

  return (
    <CustomerAuthContext.Provider value={{ token, customer, loading, login, register, logout, isLoggedIn: !!customer }}>
      {children}
    </CustomerAuthContext.Provider>
  );
};

export const useCustomerAuth = () => useContext(CustomerAuthContext);
