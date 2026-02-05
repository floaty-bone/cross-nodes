"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Workflow, Lock, Loader2, AlertCircle, CheckCircle } from "lucide-react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

export default function ResetPasswordPage() {
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get('token');

  useEffect(() => {
    if (!token) {
      setError("Invalid or missing reset token. Please request a new password reset link.");
    }
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!token) {
      setError("Invalid reset token");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    if (password.length < 8) {
      setError("Password must be at least 8 characters long");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/reset-password`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          token,
          new_password: password,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to reset password');
      }

      setSuccess(true);
      
      // Redirect to login after 2 seconds
      setTimeout(() => {
        router.push('/auth/login?reset=success');
      }, 2000);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reset password');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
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
            <div className="text-center space-y-4">
              <div className="flex justify-center">
                <div className="size-16 rounded-full bg-green-500/10 flex items-center justify-center">
                  <CheckCircle className="size-8 text-green-500" />
                </div>
              </div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Password Reset Successful!</h1>
              <p className="text-zinc-400 text-sm">
                Your password has been reset. Redirecting you to login...
              </p>
            </div>

            <div className="flex justify-center">
              <Loader2 className="size-6 animate-spin text-blue-500" />
            </div>
          </div>
        </div>
      </div>
    );
  }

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
            <h1 className="text-2xl font-bold text-white tracking-tight">Set new password</h1>
            <p className="text-zinc-400 text-sm">
              Enter your new password below
            </p>
          </div>

          {error && (
            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 flex items-start gap-3">
              <AlertCircle className="size-4 text-red-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-red-500">Reset failed</p>
                <p className="text-xs text-zinc-400">{error}</p>
              </div>
            </div>
          )}

          <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-700/60 rounded-lg p-6 space-y-5">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="password" className="text-sm text-zinc-300">New Password</Label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
                  <Input
                    id="password"
                    type="password"
                    placeholder="••••••••"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="pl-10 bg-zinc-800/50 border-zinc-700/60 text-white placeholder-zinc-400 focus:ring-1 focus:ring-blue-500"
                    required
                    minLength={8}
                    disabled={loading || !token}
                  />
                </div>
                <p className="text-xs text-zinc-400">
                  At least 8 characters
                </p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="confirm-password" className="text-sm text-zinc-300">Confirm New Password</Label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
                  <Input
                    id="confirm-password"
                    type="password"
                    placeholder="••••••••"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    className="pl-10 bg-zinc-800/50 border-zinc-700/60 text-white placeholder-zinc-400 focus:ring-1 focus:ring-blue-500"
                    required
                    disabled={loading || !token}
                  />
                </div>
              </div>

              <Button
                type="submit"
                className="w-full cursor-pointer bg-blue-600 hover:bg-blue-700 text-white border-none"
                size="lg"
                disabled={loading || !token}
              >
                {loading ? (
                  <>
                    <Loader2 className="size-4 animate-spin mr-2" />
                    Resetting password...
                  </>
                ) : (
                  "Reset Password"
                )}
              </Button>
            </form>

            {!token && (
              <div className="pt-4 border-t border-zinc-700/60">
                <Button
                  variant="outline"
                  className="w-full cursor-pointer bg-zinc-800/50 border-zinc-700/60 text-zinc-300 hover:bg-zinc-700/50 hover:text-white"
                  asChild
                >
                  <Link href="/auth/forgot-password">
                    Request New Reset Link
                  </Link>
                </Button>
              </div>
            )}
          </div>

          <div className="text-center space-y-2">
            <p className="text-sm text-zinc-400">
              Remember your password?{" "}
              <Link
                href="/auth/login"
                className="text-blue-400 hover:text-blue-300 hover:underline font-medium"
              >
                Sign in
              </Link>
            </p>
          </div>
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