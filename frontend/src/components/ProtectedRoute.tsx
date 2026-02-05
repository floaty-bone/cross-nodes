// src/components/ProtectedRoute.tsx
"use client";

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { Loader2 } from 'lucide-react';

interface ProtectedRouteProps {
  children: React.ReactNode;
  requireAdmin?: boolean;
}

export function ProtectedRoute({ children, requireAdmin = false }: ProtectedRouteProps) {
  const { user, loading } = useAuth();
  const router = useRouter();

  // In src/components/ProtectedRoute.tsx
  useEffect(() => {
    if (!loading) {
      if (!user) {
        // Not authenticated, redirect to login
        router.push('/auth/login');
      } else if (requireAdmin && user.role !== 'admin') {
        // Not authorized, redirect to dashboard sessions
        router.push('/dashboard/Sessions');
      }
    }
  }, [user, loading, requireAdmin, router]);

  // Show loading state while checking authentication
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="flex flex-col items-center gap-4">
          <Loader2 className="size-8 animate-spin text-primary" />
          <p className="text-sm text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  // Don't render anything if not authenticated or not authorized
  if (!user || (requireAdmin && user.role !== 'admin')) {
    return null;
  }

  // User is authenticated and authorized
  return <>{children}</>;
}