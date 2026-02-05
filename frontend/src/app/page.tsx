"use client";

import { Button } from "@/components/ui/button";
import { ArrowRight, Workflow, Zap, Shield, GitBranch, Activity, Lock, CheckCircle } from "lucide-react";
import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#111217] text-gray-200">
      {/* Navigation */}
      <nav className="border-b border-gray-800/60 sticky top-0 z-50 bg-[#111217]/50 backdrop-blur-sm">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link href="/" className="flex items-center gap-2">
              <Workflow className="size-8 text-blue-400" />
              <span className="text-2xl font-bold text-white">Syntra</span>
            </Link>
            <div className="hidden md:flex items-center gap-8">
              <a href="#features" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">Features</a>
              <a href="#how-it-works" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">How It Works</a>
              <a href="#security" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">Security</a>
            </div>
            <div className="flex items-center gap-3">
              <Button variant="ghost" size="sm" asChild className="text-zinc-400 hover:text-white hover:bg-zinc-800">
                <Link href="/auth/signup">Sign In</Link>
              </Button>
              <Button size="sm" asChild className="bg-blue-600 hover:bg-blue-700 text-white">
                <Link href="/auth/login">
                  Login
                  <ArrowRight className="size-4" />
                </Link>
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="container mx-auto px-6 py-20 md:py-32">
        <div className="max-w-4xl mx-auto text-center space-y-8">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/20 text-sm text-blue-400">
            <Zap className="size-4 text-blue-400" />
            <span>Premier Workflow Orchestration Platform</span>
          </div>
          
          <h1 className="text-5xl md:text-7xl font-bold tracking-tight text-white">
            Orchestrate Your
            <span className="block text-blue-400 mt-2">Workflows Visually</span>
          </h1>
          
          <p className="text-xl text-zinc-400 max-w-2xl mx-auto">
            Build, deploy, and monitor complex workflow automations with an intuitive drag-and-drop interface. Real-time feedback at every step.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Button size="lg" className="text-base bg-blue-600 hover:bg-blue-700 text-white" asChild>
              <Link href="/auth/signup">
                Start Building Free
                <ArrowRight className="size-5" />
              </Link>
            </Button>
            <Button size="lg" variant="outline" className="text-base border-zinc-600 text-zinc-400 hover:bg-zinc-800 hover:text-white">
              View Demo
            </Button>
          </div>

          <div className="pt-8 text-sm text-zinc-500">
            No credit card required · 14-day trial · Deploy in minutes
          </div>
        </div>

        {/* Hero Visual */}
        <div className="max-w-6xl mx-auto mt-16 relative">
          <div className="absolute inset-0 bg-gradient-to-r from-blue-500/10 to-purple-500/10 blur-3xl" />
          <div className="relative bg-[#1a1b21] border border-zinc-800/80 rounded-lg p-4">
            <div className="bg-[#0C0D10] rounded aspect-video flex items-center justify-center">
              <div className="flex items-center gap-8">
                <div className="flex flex-col items-center gap-2">
                  <div className="size-16 rounded-full bg-blue-500/20 border-2 border-blue-500 flex items-center justify-center">
                    <Workflow className="size-8 text-blue-400" />
                  </div>
                  <span className="text-xs text-zinc-400">Start</span>
                </div>
                <ArrowRight className="size-8 text-zinc-500" />
                <div className="flex flex-col items-center gap-2">
                  <div className="size-16 rounded-full bg-blue-500/20 border-2 border-blue-500 flex items-center justify-center animate-pulse">
                    <Activity className="size-8 text-blue-400" />
                  </div>
                  <span className="text-xs text-zinc-400">Process</span>
                </div>
                <ArrowRight className="size-8 text-zinc-500" />
                <div className="flex flex-col items-center gap-2">
                  <div className="size-16 rounded-full bg-green-500/20 border-2 border-green-500 flex items-center justify-center">
                    <CheckCircle className="size-8 text-green-400" />
                  </div>
                  <span className="text-xs text-zinc-400">Complete</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="container mx-auto px-6 py-20 border-t border-gray-800/60">
        <div className="max-w-6xl mx-auto">
          <div className="text-center space-y-4 mb-16">
            <h2 className="text-4xl font-bold text-white">Everything You Need</h2>
            <p className="text-xl text-zinc-400 max-w-2xl mx-auto">
              Powerful features designed for modern workflow automation
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-blue-500/10 flex items-center justify-center">
                <GitBranch className="size-6 text-blue-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">Visual Workflow Builder</h3>
              <p className="text-zinc-400">
                Drag, drop, and connect nodes to create complex workflows without writing code. Design mode makes it intuitive.
              </p>
            </div>

            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-blue-500/10 flex items-center justify-center">
                <Activity className="size-6 text-blue-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">Real-Time Monitoring</h3>
              <p className="text-zinc-400">
                Watch your workflows execute live with real-time status updates, logs, and error tracking via WebSocket streams.
              </p>
            </div>

            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-green-500/10 flex items-center justify-center">
                <Zap className="size-6 text-green-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">Lightning Fast</h3>
              <p className="text-zinc-400">
                Built on FastAPI and React Flow for maximum performance. Execute thousands of workflow steps per second.
              </p>
            </div>

            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-purple-500/10 flex items-center justify-center">
                <Shield className="size-6 text-purple-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">Enterprise Security</h3>
              <p className="text-zinc-400">
                OAuth2 authentication, role-based access control, and encrypted data transmission keep your workflows secure.
              </p>
            </div>

            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-orange-500/10 flex items-center justify-center">
                <Lock className="size-6 text-orange-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">State Management</h3>
              <p className="text-zinc-400">
                Robust state handling with React Context and Zustand. Your workflow data is always synchronized and reliable.
              </p>
            </div>

            <div className="space-y-4 p-6 rounded-lg border border-zinc-800/80 bg-[#1a1b21] hover:border-blue-500/50 transition-colors">
              <div className="size-12 rounded-lg bg-pink-500/10 flex items-center justify-center">
                <CheckCircle className="size-6 text-pink-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">Production Ready</h3>
              <p className="text-zinc-400">
                Professional-grade architecture with TypeScript, comprehensive error handling, and battle-tested components.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="container mx-auto px-6 py-20 border-t border-gray-800/60">
        <div className="max-w-6xl mx-auto">
          <div className="text-center space-y-4 mb-16">
            <h2 className="text-4xl font-bold text-white">How It Works</h2>
            <p className="text-xl text-zinc-400 max-w-2xl mx-auto">
              From design to execution in three simple steps
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 relative">
            <div className="hidden md:block absolute top-1/3 left-0 right-0 h-0.5 bg-gradient-to-r from-blue-500 via-blue-400 to-green-500 opacity-20" />
            
            <div className="relative space-y-4 text-center">
              <div className="size-16 rounded-full bg-blue-500/20 border-4 border-[#111217] flex items-center justify-center mx-auto relative z-10">
                <span className="text-2xl font-bold text-blue-400">1</span>
              </div>
              <h3 className="text-xl font-semibold text-white">Design</h3>
              <p className="text-zinc-400">
                Build your workflow visually using our intuitive drag-and-drop canvas. Connect nodes and define logic.
              </p>
            </div>

            <div className="relative space-y-4 text-center">
              <div className="size-16 rounded-full bg-blue-500/20 border-4 border-[#111217] flex items-center justify-center mx-auto relative z-10">
                <span className="text-2xl font-bold text-blue-400">2</span>
              </div>
              <h3 className="text-xl font-semibold text-white">Deploy</h3>
              <p className="text-zinc-400">
                Save your workflow with one click. Our backend validates and stores your graph ready for execution.
              </p>
            </div>

            <div className="relative space-y-4 text-center">
              <div className="size-16 rounded-full bg-green-500/20 border-4 border-[#111217] flex items-center justify-center mx-auto relative z-10">
                <span className="text-2xl font-bold text-green-400">3</span>
              </div>
              <h3 className="text-xl font-semibold text-white">Monitor</h3>
              <p className="text-zinc-400">
                Watch your workflow execute in real-time with live logs and status updates via WebSocket connection.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-6 py-20 border-t border-gray-800/60">
        <div className="max-w-4xl mx-auto text-center space-y-8 p-12 rounded-2xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/20">
          <h2 className="text-4xl md:text-5xl font-bold text-white">
            Ready to Transform Your Workflows?
          </h2>
          <p className="text-xl text-zinc-400 max-w-2xl mx-auto">
            Join teams already using Syntra to automate and orchestrate their most critical processes.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Button size="lg" className="text-base bg-blue-600 hover:bg-blue-700 text-white" asChild>
              <Link href="/auth/login">
                Start Free Trial
                <ArrowRight className="size-5" />
              </Link>
            </Button>
            <Button size="lg" variant="outline" className="text-base border-zinc-600 text-zinc-400 hover:bg-zinc-800 hover:text-white">
              Schedule Demo
            </Button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-800/60 mt-20">
        <div className="container mx-auto px-6 py-12">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <Workflow className="size-6 text-blue-400" />
              <span className="text-lg font-bold text-white">Syntra</span>
            </div>
            <p className="text-sm text-zinc-400">
              © 2025 Syntra. All rights reserved.
            </p>
            <div className="flex items-center gap-6">
              <a href="#" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">Privacy</a>
              <a href="#" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">Terms</a>
              <a href="#" className="text-sm text-zinc-400 hover:text-blue-400 transition-colors">Docs</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}