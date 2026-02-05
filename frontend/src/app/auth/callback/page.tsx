// src/app/auth/callback/page.tsx
"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { Loader2, AlertCircle, CheckCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { apiClient } from "@/lib/api";

type AuthStatus = 'loading' | 'success' | 'error' | 'idle';

export default function GoogleCallbackPage() {
  const [status, setStatus] = useState<AuthStatus>('loading');
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const { refreshUser, user } = useAuth();

  useEffect(() => {
    const accessToken = searchParams.get('access_token');
    const urlError = searchParams.get('message');

    if (urlError) {
      setErrorMessage(urlError);
      setStatus('error');
      apiClient.logout();
      return;
    }

    if (user) {
      setStatus('success');
      router.push('/dashboard/Sessions');
      return;
    }

    const handleAuthentication = async () => {
      if (!accessToken) {
        setErrorMessage('Authentication failed. Missing access token.');
        setStatus('error');
        return;
      }

      // Store access token
      apiClient.setTokens(accessToken);

      try {
        // Refresh user data using the new token
        await refreshUser();

        setStatus('success');
        setTimeout(() => {
          router.push('/dashboard/Sessions');
        }, 1000);

      } catch (e) {
        console.error("Failed to refresh user after OAuth callback:", e);
        apiClient.logout();
        setErrorMessage('Authentication failed: Could not retrieve user profile.');
        setStatus('error');
      }
    };

    if (status === 'loading') {
      handleAuthentication();
    }

  }, [searchParams, router, refreshUser, status, user]);

  if (status === 'loading') {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-[#111217] p-6">
        <Loader2 className="w-10 h-10 animate-spin text-blue-500 mb-4" />
        <h1 className="text-xl font-semibold text-white mb-2">Authenticating with Google...</h1>
        <p className="text-zinc-400 text-sm text-center max-w-md">
          Please wait, this should only take a moment.
        </p>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-[#111217] p-6">
        <AlertCircle className="w-12 h-12 text-red-500 mb-4" />
        <h1 className="text-2xl font-bold text-red-400 mb-3">Authentication Error</h1>
        <p className="text-zinc-400 text-center max-w-md mb-6 text-sm">
          {errorMessage || 'Something went wrong during the sign-in process.'}
        </p>
        <Link href="/auth/login" passHref>
          <Button className="bg-blue-600 hover:bg-blue-700 text-white border-none">
            Go to Login
          </Button>
        </Link>
      </div>
    );
  }

  if (status === 'success') {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-[#111217] p-6">
        <CheckCircle className="w-12 h-12 text-green-500 animate-pulse mb-4" />
        <h1 className="text-xl font-semibold text-green-400 mb-2">Success! Redirecting...</h1>
        <p className="text-zinc-400 text-sm">
          You will be redirected to the dashboard shortly.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-[#111217] p-6">
      <Loader2 className="w-8 h-8 animate-spin text-blue-500 mb-3" />
      <h1 className="text-lg font-semibold text-white">Processing...</h1>
    </div>
  );
}