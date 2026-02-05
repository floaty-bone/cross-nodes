'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LogoIcon } from '../ui/icons';

const Toolbar: React.FC = () => {
  const pathname = usePathname();

  return (
    <header className="flex items-center justify-between px-6 h-14 border-b border-gray-800/60 bg-[#111217] flex-shrink-0">
      <div className="flex items-center gap-8">
        <LogoIcon className="w-7 h-7 text-white" />
        <nav className="flex items-center gap-6 text-sm">
          <Link href="/agents" className={pathname === '/agents' ? 'text-white font-medium' : 'text-zinc-400 hover:text-white transition-colors'}>
            Agents
          </Link>
          <Link href="/" className={pathname === '/' ? 'text-white font-medium' : 'text-zinc-400 hover:text-white transition-colors'}>
            Dashboard
          </Link>
        </nav>
      </div>
      <div className="flex items-center">
        <div className="w-8 h-8 rounded-full bg-zinc-700 flex items-center justify-center text-sm font-bold text-zinc-300">
          AA
        </div>
      </div>
    </header>
  );
};

export default Toolbar;
