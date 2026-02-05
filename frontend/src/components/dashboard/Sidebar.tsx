// src/components/dashboard/Sidebar.tsx
'use client';

import React from 'react';
import { usePathname, useRouter } from 'next/navigation';
import Link from 'next/link';
import {
  ClockIcon, SettingsIcon, IntegrationsIcon, CloudIcon, CheckCircleIcon,
  BarChartIcon, CreditCardIcon, FileTextIcon, MailIcon, EditIcon, MenuIcon,
  FolderIcon, WorkflowIcon, UsersIcon, CubeIcon
} from '@/components/ui/icons';
import { useAuth } from '@/contexts/AuthContext';

const NavItem = ({ href, icon, label, active = false }: { href: string, icon: React.ReactNode, label: string, active?: boolean }) => (
  <Link
    href={href}
    className={`flex items-center px-3 py-2 text-sm rounded-md transition-colors ${active ? 'bg-zinc-800 text-white' : 'text-zinc-400 hover:bg-zinc-800 hover:text-white'
      }`}
  >
    {icon}
    <span className="ml-3">{label}</span>
  </Link>
);

const Sidebar: React.FC = () => {
  const pathname = usePathname();
  const { user } = useAuth();

  return (
    <div className="flex flex-col h-full text-zinc-300 pt-2">
      <div className="flex items-start justify-between mb-8">
        <div>
          <p className="font-bold text-white text-sm">{user?.username || 'User'}</p>
          <p className="text-xs text-zinc-400">{user?.email || 'Loading...'}</p>
        </div>
        <div className="flex gap-2 text-zinc-400">
          <button className="hover:text-white"><EditIcon className="w-4 h-4" /></button>
          <button className="hover:text-white"><MenuIcon className="w-4 h-4" /></button>
        </div>
      </div>

      <nav className="flex-grow space-y-4">
        <div className="space-y-1">
          <NavItem
            href="/dashboard/Sessions"
            icon={<FolderIcon className="w-5 h-5" />}
            label="Sessions"
            active={pathname === '/dashboard/Sessions'}
          />
          <NavItem
            href="/dashboard/templates"
            icon={<WorkflowIcon className="w-5 h-5" />}
            label="Templates"
            active={pathname === '/dashboard/templates'}
          />
          <NavItem
            href="/dashboard/tools"
            icon={<CubeIcon className="w-5 h-5" />}
            label="Tools"
            active={pathname === '/dashboard/tools'}
          />
        </div>

        <hr className="border-zinc-800" />

        <div className="space-y-1">
          <NavItem href="#" icon={<BarChartIcon className="w-5 h-5" />} label="Usage & Analytics" />
          <NavItem href="/dashboard/settings" icon={<SettingsIcon className="w-5 h-5" />} label="Settings" />
        </div>

        <hr className="border-zinc-800" />

        <div className="space-y-1">
          <NavItem href="#" icon={<FileTextIcon className="w-5 h-5" />} label="Documentation" />
          <NavItem href="#" icon={<MailIcon className="w-5 h-5" />} label="Support" />
        </div>
      </nav>
    </div>
  );
};

export default Sidebar;