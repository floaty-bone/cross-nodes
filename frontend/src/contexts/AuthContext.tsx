// src/contexts/AuthContext.tsx
"use client";

import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { apiClient } from '@/lib/api';
import { useRouter } from 'next/navigation';

interface User {
  id: string;
  email: string;
  username: string;
  role: 'admin' | 'user';
  is_active: boolean;
  is_verified: boolean;
  google_id?: string;
  profile_picture?: string;
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  // Load user on mount
  useEffect(() => {
    loadUser();
  }, []);

  const loadUser = async () => {
    try {
      if (apiClient.isAuthenticated()) {
        const userData = await apiClient.getCurrentUser();
        setUser(userData);
      }
    } catch (err) {
      console.error('Failed to load user:', err);
      // If token is invalid, clear it
      if (err instanceof Error && (err.message.includes('Authentication failed') || err.message.includes('Not Found'))) {
        await apiClient.logout();
      }
    } finally {
      setLoading(false);
    }
  };

  const login = async (email: string, password: string) => {
    setError(null);

    try {
      await apiClient.login(email, password);
      const userData = await apiClient.getCurrentUser();

      if (!userData.is_verified) {
        // Save the email for the verify-email page
        if (typeof window !== 'undefined') {
          sessionStorage.setItem('pendingVerificationEmail', email);
        }

        await apiClient.logout(); // Clear tokens
        router.push('/verify-email');
        return;
      }

      setUser(userData);
      router.push('/dashboard/Sessions');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Login failed. Please try again.';

      // Handle email verification redirect for 403 errors
      if (message.toLowerCase().includes('email not verified') ||
        message.toLowerCase().includes('account not verified') ||
        message.includes('403')) {
        if (typeof window !== 'undefined') {
          sessionStorage.setItem('pendingVerificationEmail', email);
        }
        router.push('/verify-email');
        return;
      }

      setError(message);
      throw err;
    }
  };

  const register = async (email: string, username: string, password: string) => {
    setError(null);

    try {
      await apiClient.register({ email, username, password });

      if (typeof window !== 'undefined') {
        sessionStorage.setItem('pendingVerificationEmail', email);
      }

      router.push('/verify-email');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Registration failed. Please try again.';
      setError(message);
      throw err;
    }
  };

  const logout = async () => {
    try {
      await apiClient.logout();
    } catch (err) {
      console.error('Logout error:', err);
    } finally {
      // Always clear local state
      setUser(null);
      setError(null);
      apiClient.clearTokens();

      // Use a hard redirect to ensure it works
      if (typeof window !== 'undefined') {
        window.location.href = '/auth/login';
      }
    }
  };

  const refreshUser = async () => {
    try {
      const userData = await apiClient.getCurrentUser();
      setUser(userData);
      return userData;
    } catch (err) {
      console.error('Failed to refresh user:', err);
      throw err;
    }
  };

  const clearError = () => setError(null);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        error,
        login,
        register,
        logout,
        refreshUser,
        clearError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}