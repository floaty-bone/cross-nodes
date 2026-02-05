"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Workflow, Mail, Loader2, AlertCircle, CheckCircle, ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);
    setLoading(true);

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/forgot-password`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to send reset email');
      }

      setSuccess(true);
      setEmail("");
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send reset email');
    } finally {
      setLoading(false);
    }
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
            <h1 className="text-2xl font-bold text-white tracking-tight">Reset your password</h1>
            <p className="text-zinc-400 text-sm">
              Enter your email address and we'll send you a link to reset your password
            </p>
          </div>

          {success && (
            <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 flex items-start gap-3">
              <CheckCircle className="size-4 text-green-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-green-500">Reset email sent!</p>
                <p className="text-xs text-zinc-400">
                  Check your inbox for the password reset link. It will expire in 1 hour.
                </p>
              </div>
            </div>
          )}

          {error && (
            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 flex items-start gap-3">
              <AlertCircle className="size-4 text-red-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-medium text-red-500">Request failed</p>
                <p className="text-xs text-zinc-400">{error}</p>
              </div>
            </div>
          )}

          <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-700/60 rounded-lg p-6 space-y-5">
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email" className="text-sm text-zinc-300">Email Address</Label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 size-4 text-zinc-400" />
                  <Input
                    id="email"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="pl-10 bg-zinc-800/50 border-zinc-700/60 text-white placeholder-zinc-400 focus:ring-1 focus:ring-blue-500"
                    required
                    disabled={loading}
                  />
                </div>
              </div>

              <Button
                type="submit"
                className="w-full cursor-pointer bg-blue-600 hover:bg-blue-700 text-white border-none"
                size="lg"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <Loader2 className="size-4 animate-spin mr-2" />
                    Sending reset link...
                  </>
                ) : (
                  "Send Reset Link"
                )}
              </Button>
            </form>

            <div className="pt-4 border-t border-zinc-700/60">
              <Button
                variant="ghost"
                className="w-full cursor-pointer text-zinc-400 hover:text-white"
                asChild
              >
                <Link href="/auth/login">
                  <ArrowLeft className="size-4 mr-2" />
                  Back to Login
                </Link>
              </Button>
            </div>
          </div>

          <div className="text-center space-y-2">
            <p className="text-sm text-zinc-400">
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