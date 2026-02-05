"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Workflow, Mail, Loader2, AlertCircle, CheckCircle, Clock } from "lucide-react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

export default function VerifyEmailPage() {
  const [email, setEmail] = useState<string | null>(null);
  const [verifying, setVerifying] = useState(false);
  const [resending, setResending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resendSuccess, setResendSuccess] = useState(false);
  const [verificationStatus, setVerificationStatus] = useState<'pending' | 'success' | 'error'>('pending');
  
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get('token');

  useEffect(() => {
    const storedEmail = sessionStorage.getItem('pendingVerificationEmail');
    if (storedEmail) {
      setEmail(storedEmail);
    }

    if (token) {
      verifyEmail(token);
    }
  }, [token]);

  const verifyEmail = async (verificationToken: string) => {
    setVerifying(true);
    setError(null);

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/verify-email`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ token: verificationToken }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Verification failed');
      }

      setVerificationStatus('success');
      sessionStorage.removeItem('pendingVerificationEmail');
      
      setTimeout(() => {
        router.push('/auth/login?verified=true');
      }, 2000);

    } catch (err) {
      setVerificationStatus('error');
      setError(err instanceof Error ? err.message : 'Verification failed');
    } finally {
      setVerifying(false);
    }
  };

  const handleResendEmail = async () => {
    if (!email) {
      setError('No email address found. Please sign up again.');
      return;
    }

    setResending(true);
    setError(null);
    setResendSuccess(false);

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/auth/resend-verification?email=${encodeURIComponent(email)}`,
        {
          method: 'POST',
        }
      );

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to resend verification email');
      }

      setResendSuccess(true);
      setTimeout(() => setResendSuccess(false), 5000);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to resend email');
    } finally {
      setResending(false);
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
          {verificationStatus === 'success' && (
            <>
              <div className="text-center space-y-4">
                <div className="flex justify-center">
                  <div className="size-16 rounded-full bg-green-500/10 flex items-center justify-center">
                    <CheckCircle className="size-8 text-green-500" />
                  </div>
                </div>
                <h1 className="text-2xl font-bold text-white tracking-tight">Email Verified!</h1>
                <p className="text-zinc-400 text-sm">
                  Your email has been successfully verified. Redirecting you to login...
                </p>
              </div>

              <div className="flex justify-center">
                <Loader2 className="size-6 animate-spin text-blue-500" />
              </div>
            </>
          )}

          {verificationStatus === 'error' && (
            <>
              <div className="text-center space-y-4">
                <div className="flex justify-center">
                  <div className="size-16 rounded-full bg-red-500/10 flex items-center justify-center">
                    <AlertCircle className="size-8 text-red-500" />
                  </div>
                </div>
                <h1 className="text-2xl font-bold text-white tracking-tight">Verification Failed</h1>
                <p className="text-zinc-400 text-sm">
                  We couldn't verify your email. The link may be expired or invalid.
                </p>
              </div>

              {error && (
                <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 flex items-start gap-3">
                  <AlertCircle className="size-4 text-red-500 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-red-500">Error</p>
                    <p className="text-xs text-zinc-400">{error}</p>
                  </div>
                </div>
              )}

              {email && (
                <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-700/60 rounded-lg p-4 space-y-4">
                  <p className="text-sm text-zinc-400 text-center">
                    Request a new verification link to {email}
                  </p>
                  <Button
                    onClick={handleResendEmail}
                    disabled={resending}
                    className="w-full cursor-pointer bg-blue-600 hover:bg-blue-700 text-white border-none"
                    size="lg"
                  >
                    {resending ? (
                      <>
                        <Loader2 className="size-4 animate-spin mr-2" />
                        Sending...
                      </>
                    ) : (
                      <>
                        <Mail className="size-4 mr-2" />
                        Resend Verification Email
                      </>
                    )}
                  </Button>
                </div>
              )}

              <div className="text-center">
                <Button variant="ghost" className="cursor-pointer text-zinc-400 hover:text-white" asChild>
                  <Link href="/signup">Return to Sign Up</Link>
                </Button>
              </div>
            </>
          )}

          {verificationStatus === 'pending' && !token && (
            <>
              <div className="text-center space-y-4">
                <div className="flex justify-center">
                  <div className="size-16 rounded-full bg-blue-500/10 flex items-center justify-center">
                    <Mail className="size-8 text-blue-500" />
                  </div>
                </div>
                <h1 className="text-2xl font-bold text-white tracking-tight">Check Your Email</h1>
                <p className="text-zinc-400 text-sm">
                  {email ? (
                    <>We've sent a verification link to <strong className="text-white">{email}</strong></>
                  ) : (
                    <>We've sent you a verification link</>
                  )}
                </p>
              </div>

              {resendSuccess && (
                <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 flex items-start gap-3">
                  <CheckCircle className="size-4 text-green-500 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-green-500">Email sent!</p>
                    <p className="text-xs text-zinc-400">
                      Check your inbox for the verification link.
                    </p>
                  </div>
                </div>
              )}

              {error && (
                <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 flex items-start gap-3">
                  <AlertCircle className="size-4 text-red-500 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-red-500">Error</p>
                    <p className="text-xs text-zinc-400">{error}</p>
                  </div>
                </div>
              )}

              <div className="bg-zinc-900/60 backdrop-blur-xl border border-zinc-700/60 rounded-lg p-4 space-y-4">
                <h3 className="font-semibold text-white text-sm">Next steps:</h3>
                <ol className="space-y-2 text-sm text-zinc-400">
                  <li className="flex items-start gap-2">
                    <span className="font-semibold text-white">1.</span>
                    <span>Open your email inbox</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="font-semibold text-white">2.</span>
                    <span>Click the verification link in the email</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="font-semibold text-white">3.</span>
                    <span>You'll be automatically redirected to login</span>
                  </li>
                </ol>

                <div className="pt-4 border-t border-zinc-700/60">
                  <div className="flex items-start gap-3 text-sm">
                    <Clock className="size-4 text-zinc-400 shrink-0 mt-0.5" />
                    <div className="space-y-1">
                      <p className="font-medium text-white text-sm">Didn't receive the email?</p>
                      <p className="text-zinc-400 text-xs">
                        Check your spam folder or request a new verification email.
                      </p>
                    </div>
                  </div>
                  
                  {email && (
                    <Button
                      onClick={handleResendEmail}
                      disabled={resending}
                      variant="outline"
                      className="w-full mt-4 cursor-pointer bg-zinc-800/50 border-zinc-700/60 text-zinc-300 hover:bg-zinc-700/50 hover:text-white"
                    >
                      {resending ? (
                        <>
                          <Loader2 className="size-4 animate-spin mr-2" />
                          Sending...
                        </>
                      ) : (
                        <>
                          <Mail className="size-4 mr-2" />
                          Resend Verification Email
                        </>
                      )}
                    </Button>
                  )}
                </div>
              </div>

              <div className="text-center space-y-2">
                <p className="text-sm text-zinc-400">
                  Already verified?
                </p>
                <Button variant="ghost" className="cursor-pointer text-zinc-400 hover:text-white" asChild>
                  <Link href="/auth/login">Go to Login</Link>
                </Button>
              </div>
            </>
          )}

          {verificationStatus === 'pending' && token && verifying && (
            <>
              <div className="text-center space-y-4">
                <div className="flex justify-center">
                  <Loader2 className="size-16 animate-spin text-blue-500" />
                </div>
                <h1 className="text-2xl font-bold text-white tracking-tight">Verifying...</h1>
                <p className="text-zinc-400 text-sm">
                  Please wait while we verify your email address.
                </p>
              </div>
            </>
          )}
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