"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Workflow, Mail, Lock, Loader2, XCircle, CheckCircle } from "lucide-react";
import Link from "next/link";
import { useAuth } from "@/contexts/AuthContext";
import { useRouter, useSearchParams } from "next/navigation";
import { apiClient } from "@/lib/api";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loginError, setLoginError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { login, user } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const registered = searchParams.get('registered');
  const verified = searchParams.get('verified');
  const reset = searchParams.get('reset');

  useEffect(() => {
    if (user) {
      router.push('/dashboard/Sessions');
    }
  }, [user, router]);

  // Clear error when user types
  const handleEmailChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setEmail(e.target.value);
    if (loginError) setLoginError(null);
  };

  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setPassword(e.target.value);
    if (loginError) setLoginError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginError(null);

    // Basic validation
    if (!email.trim()) {
      setLoginError('Please enter your email address');
      return;
    }

    if (!password) {
      setLoginError('Please enter your password');
      return;
    }

    // Email format validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setLoginError('Please enter a valid email address');
      return;
    }

    setIsSubmitting(true);

    try {
      await login(email.trim(), password);
      // If successful, user will be set and useEffect will redirect
    } catch (err) {
      // Error handling
      if (err instanceof Error) {
        setLoginError(err.message);
      } else {
        setLoginError('Login failed. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleGoogleLogin = () => {
    const googleAuthUrl = apiClient.getGoogleAuthUrl();
    window.location.href = googleAuthUrl;
  };

  return (
    <div className="min-h-screen bg-[#111217] flex flex-col">
      <header className="border-b border-zinc-800/60 bg-[#111217]">
        <div className="container mx-auto px-6 py-4">
          <Link href="/" className="flex items-center gap-2 w-fit">
            <Workflow className="size-7 text-white" />
            <span className="text-xl font-bold text-white">Syntra</span>
          </Link>
        </div>
      </header>

      <div className="flex-1 flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-md space-y-6">
          <div className="text-center space-y-2">
            <h1 className="text-2xl font-bold text-white tracking-tight">Welcome back</h1>
            <p className="text-zinc-400 text-sm">
              Sign in to your account to continue
            </p>
          </div>

          {registered && !loginError && (
            <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 flex items-start gap-3">
              <CheckCircle className="size-4 text-green-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-green-500">Registration successful!</p>
                <p className="text-xs text-zinc-400">
                  Please check your email to verify your account, then sign in.
                </p>
              </div>
            </div>
          )}

          {verified && !loginError && (
            <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 flex items-start gap-3">
              <CheckCircle className="size-4 text-green-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-green-500">Email verified successfully!</p>
                <p className="text-xs text-zinc-400">
                  You can now sign in to your account.
                </p>
              </div>
            </div>
          )}

          {reset === 'success' && !loginError && (
            <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 flex items-start gap-3">
              <CheckCircle className="size-4 text-green-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-green-500">Password reset successful!</p>
                <p className="text-xs text-zinc-400">
                  You can now sign in with your new password.
                </p>
              </div>
            </div>
          )}

          {loginError && (
            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 flex items-start gap-3">
              <XCircle className="size-4 text-red-500 shrink-0 mt-0.5" />
              <div className="space-y-1 flex-1">
                <p className="text-sm font-medium text-red-500">Unable to sign in</p>
                <p className="text-xs text-zinc-400">{loginError}</p>
              </div>
            </div>
          )}

          <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-700/60 rounded-lg p-6 space-y-5">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email" className="text-sm text-zinc-300">Email</Label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
                  <Input
                    id="email"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={handleEmailChange}
                    className="pl-10 bg-zinc-800/50 border-zinc-700/60 text-white placeholder-zinc-400 focus:ring-1 focus:ring-blue-500"
                    required
                    disabled={isSubmitting}
                    autoComplete="email"
                  />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="password" className="text-sm text-zinc-300">Password</Label>
                  <Link
                    href="/auth/forgot-password"
                    className="text-xs text-blue-400 hover:text-blue-300 hover:underline"
                    tabIndex={-1}
                  >
                    Forgot password?
                  </Link>
                </div>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
                  <Input
                    id="password"
                    type="password"
                    placeholder="••••••••"
                    value={password}
                    onChange={handlePasswordChange}
                    className="pl-10 bg-zinc-800/50 border-zinc-700/60 text-white placeholder-zinc-400 focus:ring-1 focus:ring-blue-500"
                    required
                    disabled={isSubmitting}
                    autoComplete="current-password"
                  />
                </div>
              </div>

              <Button
                type="submit"
                className="w-full cursor-pointer bg-blue-600 hover:bg-blue-700 text-white border-none"
                size="lg"
                disabled={isSubmitting}
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="size-4 animate-spin mr-2" />
                    Signing in...
                  </>
                ) : (
                  "Sign in"
                )}
              </Button>
            </form>

            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-zinc-700/60"></div>
              </div>
              <div className="relative flex justify-center text-xs uppercase">
                <span className="bg-zinc-900/60 px-2 text-zinc-400 text-xs">
                  Or continue with
                </span>
              </div>
            </div>

            <Button
              type="button"
              variant="outline"
              className="w-full cursor-pointer bg-zinc-800/50 border-zinc-700/60 text-zinc-300 hover:bg-zinc-700/50 hover:text-white"
              size="lg"
              onClick={handleGoogleLogin}
              disabled={isSubmitting}
            >
              <svg className="size-5 mr-2" viewBox="0 0 24 24">
                <path
                  fill="currentColor"
                  d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                />
                <path
                  fill="currentColor"
                  d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                />
                <path
                  fill="currentColor"
                  d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                />
                <path
                  fill="currentColor"
                  d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                />
              </svg>
              Continue with Google
            </Button>
          </div>

          <p className="text-center text-sm text-zinc-400">
            Don't have an account?{" "}
            <Link
              href="/auth/signup"
              className="text-blue-400 hover:text-blue-300 hover:underline font-medium"
            >
              Sign up
            </Link>
          </p>
        </div>
      </div>

      <footer className="border-t border-zinc-800/60 py-4 bg-[#111217]">
        <div className="container mx-auto px-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-zinc-400">
            <p className="text-xs">© 2025 Syntra. All rights reserved.</p>
            <div className="flex items-center gap-4">
              <Link href="#" className="text-xs hover:text-white transition-colors">
                Privacy
              </Link>
              <Link href="#" className="text-xs hover:text-white transition-colors">
                Terms
              </Link>
              <Link href="#" className="text-xs hover:text-white transition-colors">
                Support
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}