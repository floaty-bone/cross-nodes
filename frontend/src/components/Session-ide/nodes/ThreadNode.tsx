// src/components/project-ide/nodes/ThreadNode.tsx
"use client";

import React, { useState, useMemo, useCallback, useRef, useEffect, useLayoutEffect } from 'react';
import { createPortal } from 'react-dom';
import { Handle, Position, type NodeProps, useReactFlow } from 'reactflow';
import { MessageSquareIcon, CalendarIcon, EditIcon } from '@/components/ui/icons';
import type { ThreadNodeData, ScheduledAction } from '@/types';
import { apiClient } from '@/lib/api';

// --- Calendar View Components ---

type CalendarViewProps = {
  scheduledActions: ScheduledAction[];
  // onAdd accepts either a date 'YYYY-MM-DD' or a datetime 'YYYY-MM-DDTHH:MM'
  onAdd: (dateOrDateTime: string) => void;
  onUpdate: (id: string, updates: Partial<ScheduledAction>) => void;
  onRemove: (id: string) => void;
  openSlotPopover?: (slotKey: string, rect: DOMRect) => void;
};

const CalendarViewInner: React.FC<CalendarViewProps> = ({ scheduledActions, onAdd, onUpdate, onRemove, openSlotPopover }) => {
  const [viewDate, setViewDate] = useState(() => new Date());
  const [viewMode, setViewMode] = useState<'month' | 'week'>('month');

  const year = viewDate.getFullYear();
  const month = viewDate.getMonth();

  // memoize calendar cells and actions grouping to avoid recalculating on unrelated re-renders
  const { cells, daysInMonth } = useMemo(() => {
    const firstDay = new Date(year, month, 1);
    const startDay = firstDay.getDay(); // 0 (Sun) - 6
    const dim = new Date(year, month + 1, 0).getDate();
    const cs: (number | null)[] = [];
    for (let i = 0; i < startDay; i++) cs.push(null);
    for (let d = 1; d <= dim; d++) cs.push(d);
    while (cs.length % 7 !== 0) cs.push(null);
    return { cells: cs, daysInMonth: dim };
  }, [year, month]);

  const actionsByDate = useMemo(() => {
    return scheduledActions.reduce<Record<string, ScheduledAction[]>>((acc, a) => {
      acc[a.date] = acc[a.date] || [];
      acc[a.date].push(a);
      return acc;
    }, {});
  }, [scheduledActions]);

  // helper to get start of week (Sunday)
  const startOfWeek = (d: Date) => {
    const copy = new Date(d);
    copy.setHours(0, 0, 0, 0);
    const day = copy.getDay();
    copy.setDate(copy.getDate() - day);
    return copy;
  };

  // week cells (7 days) based on viewDate
  const weekDays = useMemo(() => {
    const start = startOfWeek(viewDate);
    const days: Date[] = [];
    for (let i = 0; i < 7; i++) {
      const dd = new Date(start);
      dd.setDate(start.getDate() + i);
      days.push(dd);
    }
    return days;
  }, [viewDate]);

  // hours for week view (hourly slots)
  const hours = useMemo(() => {
    return Array.from({ length: 24 }, (_, i) => `${String(i).padStart(2, '0')}:00`);
  }, []);

  const formatDate = useCallback((d: number) => {
    const mm = String(month + 1).padStart(2, '0');
    const dd = String(d).padStart(2, '0');
    return `${year}-${mm}-${dd}`;
  }, [year, month]);

  return (
    <div>
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <button className="text-xs px-2 py-1 rounded-md bg-zinc-800/40" onClick={() => {
            if (viewMode === 'month') setViewDate(new Date(year, month - 1, 1));
            else setViewDate(new Date(viewDate.getFullYear(), viewDate.getMonth(), viewDate.getDate() - 7));
          }}>{'<'}</button>
          <div className="text-sm font-medium">{viewMode === 'month' ? `${viewDate.toLocaleString(undefined, { month: 'long' })} ${year}` : viewMode === 'week' ? `Week of ${weekDays[0].toLocaleDateString()}` : `Day ${viewDate.toLocaleDateString()}`}</div>
          <button className="text-xs px-2 py-1 rounded-md bg-zinc-800/40" onClick={() => {
            if (viewMode === 'month') setViewDate(new Date(year, month + 1, 1));
            else setViewDate(new Date(viewDate.getFullYear(), viewDate.getMonth(), viewDate.getDate() + 7));
          }}>{'>'}</button>
        </div>

        <div className="flex items-center gap-2">
          <div className="text-xs text-zinc-400 mr-2">View</div>
          <div className="flex items-center gap-1 bg-zinc-800/30 rounded-md p-1">
            <button onClick={() => setViewMode('month')} className={`text-xs px-2 py-1 rounded ${viewMode === 'month' ? 'bg-zinc-700 text-white' : 'text-zinc-300'}`}>Month</button>
            <button onClick={() => setViewMode('week')} className={`text-xs px-2 py-1 rounded ${viewMode === 'week' ? 'bg-zinc-700 text-white' : 'text-zinc-300'}`}>Week</button>
          </div>
          <div className="text-xs text-zinc-400">Click a slot to add an action</div>
        </div>
      </div>

      {viewMode === 'month' && (
        <div className="grid grid-cols-7 gap-1 text-[12px]" style={{ willChange: 'transform', transform: 'translateZ(0)' }}>
          {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(d => (
            <div key={d} className="text-zinc-400 text-center py-1">{d}</div>
          ))}

          {cells.map((d, idx) => {
            if (d === null) return <div key={idx} className="h-16 bg-transparent" />;
            const dateStr = formatDate(d);
            const actions = actionsByDate[dateStr] || [];
            return (
              <div
                key={idx}
                className="h-16 p-1 bg-zinc-800/60 rounded-md flex flex-col relative cursor-pointer hover:bg-zinc-700/40 active:bg-zinc-700/60 transition-colors overflow-hidden"
                onClick={(e) => {
                  // clicking the cell (slot) shows the popover listing
                  const rect = (e.currentTarget as Element).getBoundingClientRect();
                  if (openSlotPopover) openSlotPopover(dateStr, rect);
                }}
              >
                <div className="flex items-center justify-between">
                  <div className="text-xs text-zinc-300">{d}</div>
                  <button
                    onClick={(e) => {
                      // + opens the inline add editor for this date
                      e.stopPropagation();
                      onAdd(dateStr);
                    }}
                    className="text-xs w-5 h-5 flex items-center justify-center bg-zinc-800/40 rounded hover:bg-zinc-700/40"
                    title="Add"
                  >
                    +
                  </button>
                </div>
                <div className="flex-1 mt-1">
                  {actions.slice(0, 2).map(a => (
                    <div
                      key={a.id}
                      onClick={(e) => {
                        // clicking an action opens the popover listing for that date
                        e.stopPropagation();
                        const rect = (e.currentTarget as Element).getBoundingClientRect();
                        if (openSlotPopover) openSlotPopover(dateStr, rect);
                      }}
                      className="text-[11px] bg-zinc-700/60 rounded px-1 py-0.5 mb-1 truncate cursor-pointer"
                    >
                      {a.time} {a.description}
                    </div>
                  ))}
                  {actions.length > 3 && (
                    <div className="absolute bottom-1 right-1 text-[11px] text-zinc-400 bg-zinc-900/40 px-1 rounded">
                      +{actions.length - 3} more
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {viewMode === 'week' && (
        <div className="grid grid-cols-8 gap-1 text-[12px]">
          {/* Left column: hour labels */}
          <div className="p-1 bg-transparent">
            <div className="text-xs text-zinc-400 text-center py-1">Time</div>
            <div className="space-y-1 mt-1">
              {hours.map(h => (
                <div key={h} className="h-6 px-1 flex items-center text-xs text-zinc-300">
                  <div className="w-14 text-xs text-zinc-300">{h}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Seven day columns */}
          {weekDays.map(day => {
            const dateStr = day.toISOString().split('T')[0];
            const actions = actionsByDate[dateStr] || [];
            return (
              <div key={dateStr} className="p-1 bg-zinc-800/60 rounded-md">
                <div className="text-xs text-zinc-300 mb-1 text-center">{day.getDate()}</div>
                <div className="space-y-1">
                  {hours.map(h => {
                    const slotKey = `${dateStr}T${h}`;
                    // treat slot as the hour bucket (match any minute within the hour)
                    const slotHour = h.slice(0, 2);
                    const slotActions = actions.filter(a => a.time && a.time.startsWith(slotHour));
                    return (
                      <div
                        key={slotKey}
                        className="h-6 px-1 flex items-center justify-between text-xs rounded cursor-pointer hover:bg-zinc-700/30 active:bg-zinc-700/50 transition-colors"
                        onClick={(e) => {
                          // clicking the slot opens the popover list for that hour
                          const rect = (e.currentTarget as Element).getBoundingClientRect();
                          if (openSlotPopover) openSlotPopover(slotKey, rect);
                        }}
                      >
                        <div className="text-xs text-zinc-300 w-14">{/* spacer to align with left column */}</div>
                        <div className="flex-1 ml-2">
                          {slotActions.slice(0, 1).map(a => (
                            <div key={a.id} className="text-[11px] bg-zinc-700/60 rounded px-1 py-0.5 truncate">{a.description}</div>
                          ))}
                        </div>
                        <div className="ml-2">
                          <button
                            onClick={(e) => {
                              // + opens the inline add editor for this datetime bucket
                              e.stopPropagation();
                              onAdd(slotKey);
                            }}
                            title="Add"
                            className="w-6 h-6 flex items-center justify-center text-xs bg-zinc-800/40 rounded hover:bg-zinc-700/40"
                          >
                            +
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Day view removed — week now contains hourly slots inside each day column */}
    </div>
  );
};

const CalendarView = React.memo(CalendarViewInner);

// --- Thread Node Modal ---

interface ThreadNodeModalProps {
  isOpen: boolean;
  onClose: () => void;
  data: ThreadNodeData;
  onUpdate: (data: Partial<ThreadNodeData>) => void;
}

const ThreadNodeModal: React.FC<ThreadNodeModalProps> = ({ isOpen, onClose, data, onUpdate }) => {
  const [name, setName] = useState(data.name || '');
  const [description, setDescription] = useState(data.description || '');
  const [systemPrompt, setSystemPrompt] = useState(data.systemPrompt || '');
  const [scheduledActions, setScheduledActions] = useState<ScheduledAction[]>(data.scheduledActions || []);

  // pending add state for minute-precision adds from the calendar
  const [pendingDate, setPendingDate] = useState<string | null>(null);
  const [pendingTime, setPendingTime] = useState<string>('12:00');
  const [pendingDescription, setPendingDescription] = useState<string>('');
  // recurrence state for pending add
  const [pendingRecurrence, setPendingRecurrence] = useState<{
    frequency: 'none' | 'daily' | 'weekly' | 'monthly' | 'yearly';
    interval?: number;
    weekdays?: number[];
  }>({ frequency: 'none', interval: 1, weekdays: [] });

  const [activeTab, setActiveTab] = useState<'context' | 'scheduler'>('context');
  const scrollContainerRef = useRef<HTMLDivElement | null>(null);
  // popover state for slot interactions (store the anchor rect so we can position after measuring)
  const [activeSlot, setActiveSlot] = useState<null | { key: string; rect: DOMRect }>(null);
  const [popoverMode, setPopoverMode] = useState<'list' | 'add' | 'edit'>('list');
  const [editingId, setEditingId] = useState<string | null>(null);
  const popoverDescRef = useRef<HTMLTextAreaElement | null>(null);
  const popoverRef = useRef<HTMLDivElement | null>(null);
  const [popoverPos, setPopoverPos] = useState<{ left: number; top: number } | null>(null);

  // ref to focus description textarea when the inline add form opens
  const pendingDescRef = useRef<HTMLTextAreaElement | null>(null);

  // Sync state when data changes (e.g. re-opening modal)
  useEffect(() => {
    if (isOpen) {
      setName(data.name || '');
      setDescription(data.description || '');
      setSystemPrompt(data.systemPrompt || '');
      setScheduledActions(data.scheduledActions || []);
    }
  }, [isOpen, data]);

  useEffect(() => {
    if (pendingDate && activeTab === 'scheduler') {
      // small timeout to ensure the element is mounted
      const t = setTimeout(() => pendingDescRef.current?.focus(), 50);
      return () => clearTimeout(t);
    }
    return;
  }, [pendingDate, activeTab]);

  // close popover on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (!activeSlot) return;
      const el = popoverRef.current;
      if (!el) return;
      if (e.target instanceof Node && !el.contains(e.target)) {
        closeSlotPopover();
      }
    };
    window.addEventListener('mousedown', handler);
    return () => window.removeEventListener('mousedown', handler);
  }, [activeSlot]);

  // compute popover position after it mounts so we can account for its measured size
  useLayoutEffect(() => {
    if (!activeSlot) {
      setPopoverPos(null);
      return;
    }
    const el = popoverRef.current;
    if (!el) return;
    const pr = el.getBoundingClientRect();
    const ar = activeSlot.rect;
    const margin = 8;

    // Prefer to place above the anchor and align to its right edge.
    let left = Math.min(ar.right - pr.width, window.innerWidth - pr.width - margin);
    if (left < margin) left = Math.max(ar.left, margin);

    let top = ar.top - pr.height - margin; // above
    // if not enough space above, place below the anchor
    if (top < margin) top = ar.bottom + margin;

    // final clamp to viewport
    left = Math.max(margin, Math.min(left, window.innerWidth - pr.width - margin));
    top = Math.max(margin, Math.min(top, window.innerHeight - pr.height - margin));

    setPopoverPos({ left, top });
  }, [activeSlot]);

  const handleSave = useCallback(() => {
    onUpdate({
      name,
      description,
      systemPrompt,
      scheduledActions
    });
    onClose();
  }, [onUpdate, onClose, name, description, systemPrompt, scheduledActions]);

  const addScheduledAction = useCallback(() => {
    // Open the inline add form pre-filled with today's date and current time
    const now = new Date();
    const todays = now.toISOString().split('T')[0];
    const hh = String(now.getHours()).padStart(2, '0');
    const mm = String(now.getMinutes()).padStart(2, '0');
    setPendingDate(todays);
    setPendingTime(`${hh}:${mm}`);
    setPendingDescription('');
    setPendingRecurrence({ frequency: 'none', interval: 1, weekdays: [] });
    setActiveTab('scheduler');
    // ensure the inline add block is visible when Quick Add is clicked
    setTimeout(() => {
      const el = pendingDescRef.current;
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.focus();
      } else {
        scrollContainerRef.current?.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }, 80);
  }, []);

  // open popover for a slot; rect from event.currentTarget.getBoundingClientRect()
  const openSlotPopover = useCallback((slotKey: string, rect: DOMRect) => {
    setActiveSlot({ key: slotKey, rect });
    setPopoverMode('list');
    setEditingId(null);
  }, []);

  const closeSlotPopover = useCallback(() => {
    setActiveSlot(null);
    setPopoverMode('list');
    setEditingId(null);
  }, []);

  const updateScheduledAction = useCallback((id: string, updates: Partial<ScheduledAction>) => {
    setScheduledActions(prev =>
      prev.map(action =>
        action.id === id ? { ...action, ...updates } : action
      )
    );
  }, []);

  const removeScheduledAction = useCallback((id: string) => {
    setScheduledActions(prev => prev.filter(action => action.id !== id));
  }, []);

  // Popover helpers
  // Clicking a task in the popover should open the existing inline editor block
  const startEditFromPopover = useCallback((id: string) => {
    const act = scheduledActions.find(a => a.id === id);
    if (!act) return;
    // populate the inline pending editor with the selected action
    setPendingDate(act.date);
    setPendingTime(act.time || '12:00');
    setPendingDescription(act.description || '');
    setPendingRecurrence(act.recurrence ? act.recurrence as any : { frequency: 'none', interval: 1, weekdays: [] });
    setActiveTab('scheduler');
    // focus the inline editor description after a tick
    setTimeout(() => pendingDescRef.current?.focus(), 50);
    // close the popover — editing is done in the main inline block
    closeSlotPopover();
  }, [scheduledActions]);

  const handlePopoverDelete = useCallback((id: string) => {
    removeScheduledAction(id);
    // keep popover open (it will refresh its list), or close if you prefer
  }, [removeScheduledAction]);

  // Stable handler for calendar add: open an inline minute-precision add form
  const handleCalendarAdd = useCallback((dateOrDateTime: string) => {
    // if a datetime was passed (YYYY-MM-DDTHH:MM), split into date/time
    if (dateOrDateTime.includes('T')) {
      const [d, t] = dateOrDateTime.split('T');
      setPendingDate(d);
      setPendingTime(t.slice(0, 5));
    } else {
      setPendingDate(dateOrDateTime);
      setPendingTime('12:00');
    }
    setPendingDescription('');
    // switch to scheduler tab if not already there
    setActiveTab('scheduler');
    // ensure the inline add block is visible even if pendingDate didn't change
    setTimeout(() => {
      const el = pendingDescRef.current;
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.focus();
      } else {
        scrollContainerRef.current?.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }, 80);
  }, []);

  const confirmAddPending = useCallback(() => {
    if (!pendingDate) return;
    const newAction: ScheduledAction = {
      id: Date.now().toString(),
      date: pendingDate,
      time: pendingTime,
      description: pendingDescription || 'New scheduled action'
      ,
      recurrence: pendingRecurrence && pendingRecurrence.frequency !== 'none' ? pendingRecurrence : undefined
    };
    setScheduledActions(prev => [...prev, newAction]);
    // clear pending
    setPendingDate(null);
    setPendingTime('12:00');
    setPendingDescription('');
    setPendingRecurrence({ frequency: 'none', interval: 1, weekdays: [] });
  }, [pendingDate, pendingTime, pendingDescription, pendingRecurrence]);

  const cancelPending = useCallback(() => {
    setPendingDate(null);
    setPendingTime('12:00');
    setPendingDescription('');
    setPendingRecurrence({ frequency: 'none', interval: 1, weekdays: [] });
  }, []);

  // Only render the floating panel when open
  if (!isOpen) return null;

  // compact header/footer sizes and thinner borders to match Palette
  const modalContent = (
    // container doesn't capture pointer events except the panel itself
    <div className="fixed inset-0 z-50 pointer-events-none">
      <div className="pointer-events-auto fixed left-1/2 top-1/2 transform -translate-x-1/2 -translate-y-1/2 bg-zinc-900/95 border border-zinc-700/30 rounded-xl w-[70vw] h-[70vh] max-w-none shadow-lg flex flex-col text-sm text-zinc-200">
        {/* Header - compact */}
        <div className="flex items-center justify-between px-4 py-2 border-b border-zinc-700/40">
          <div className="flex items-center gap-2">
            <MessageSquareIcon className="w-5 h-5 text-blue-400" />
            <h2 className="text-sm font-medium text-zinc-100">Agent Configuration</h2>
          </div>
          <div className="flex items-center gap-2">
            <div className="bg-zinc-800/40 rounded-md px-1 py-0.5 text-xs text-zinc-300">v1</div>
            <button
              onClick={handleSave} // Closing via X also saves, per user request
              className="text-zinc-400 hover:text-white transition-colors text-sm px-2 py-1"
            >
              ✕
            </button>
          </div>
        </div>

        {/* Tab bar */}
        <div className="flex-shrink-0 px-3 py-2 border-b border-zinc-700/30">
          <div className="flex items-center gap-2 bg-zinc-800/40 rounded-md p-1 w-full">
            <button
              onClick={() => setActiveTab('context')}
              className={`px-3 py-1 text-xs rounded-md ${activeTab === 'context' ? 'bg-zinc-700 text-white' : 'text-zinc-300 hover:bg-zinc-700/30'}`}
            >
              Context
            </button>
            <button
              onClick={() => setActiveTab('scheduler')}
              className={`px-3 py-1 text-xs rounded-md ${activeTab === 'scheduler' ? 'bg-zinc-700 text-white' : 'text-zinc-300 hover:bg-zinc-700/30'}`}
            >
              Scheduler
            </button>
          </div>
        </div>

        {/* Content - scrollable */}
        <div className="p-4 space-y-4 overflow-auto flex-1">
          {/* Common fields */}
          <div className="grid grid-cols-1 gap-4 mb-4">
            <div>
              <label className="block text-xs font-medium text-zinc-200 mb-1">Name</label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full bg-zinc-800/50 border border-zinc-700/60 rounded-md px-2 py-1.5 text-sm text-zinc-200 placeholder-zinc-400 focus:outline-none"
                placeholder="Agent Name"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-zinc-200 mb-1">Description</label>
              <input
                type="text"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full bg-zinc-800/50 border border-zinc-700/60 rounded-md px-2 py-1.5 text-sm text-zinc-200 placeholder-zinc-400 focus:outline-none"
                placeholder="Brief description of the agent's role"
              />
            </div>
          </div>

          {activeTab === 'context' && (
            <div>
              <label className="block text-xs font-medium text-zinc-200 mb-2">Context / Instructions</label>
              <textarea
                value={systemPrompt}
                onChange={(e) => setSystemPrompt(e.target.value)}
                placeholder="Write context or load text files (.txt) to populate..."
                className="w-full h-28 bg-zinc-800/50 border border-zinc-700/60 rounded-md px-2 py-2 text-sm text-zinc-200 placeholder-zinc-400 focus:outline-none resize-none"
              />

              <div className="mt-3 flex items-center gap-2">
                <input
                  id="file-input"
                  type="file"
                  accept=".txt,.md,.pdf,.doc,.docx"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (!file) return;
                    const ext = file.name.split('.').pop()?.toLowerCase();
                    if (ext === 'txt' || ext === 'md') {
                      const reader = new FileReader();
                      reader.onload = () => {
                        const text = String(reader.result || '');
                        setSystemPrompt((prev) => prev ? prev + '\n' + text : text);
                      };
                      reader.readAsText(file);
                    } else {
                      // For binary formats, just show filename as attached
                      setSystemPrompt((prev) => prev ? prev + `\n[Attached: ${file.name}]` : `[Attached: ${file.name}]`);
                    }
                    // clear input
                    e.currentTarget.value = '';
                  }}
                  className="text-xs text-zinc-300"
                />
                <span className="text-xs text-zinc-400">Load .txt/.md to paste content; other files attached as reference.</span>
              </div>
            </div>
          )}

          {activeTab === 'scheduler' && (
            <div>
              <div className="flex items-center justify-between mb-2">
                <h3 className="text-sm font-medium text-zinc-100 flex items-center gap-2"><CalendarIcon className="w-4 h-4 text-green-400" /> Calendar</h3>
                <button onClick={addScheduledAction} className="px-2 py-1 text-xs bg-blue-600 rounded-md">add task</button>
              </div>

              {/* Inline add form for minute-precision when a day is clicked */}
              {pendingDate && (
                <div className="mb-3 p-3 bg-zinc-800/50 border border-zinc-700/40 rounded-md">
                  <div className="flex flex-col gap-2">
                    <div className="flex items-center gap-3">
                      <div className="text-xs text-zinc-300">Date</div>
                      <input
                        type="date"
                        value={pendingDate}
                        onChange={(e) => setPendingDate(e.target.value)}
                        className="text-sm bg-zinc-900/60 border border-zinc-700/40 rounded px-2 py-1"
                      />

                      <div className="text-xs text-zinc-300 ml-2">Time</div>
                      <input
                        type="time"
                        step={60}
                        value={pendingTime}
                        onChange={(e) => setPendingTime(e.target.value)}
                        className="text-sm bg-zinc-900/60 border border-zinc-700/40 rounded px-2 py-1"
                      />
                    </div>

                    <div>
                      <label className="text-xs text-zinc-300">Description</label>
                      <textarea
                        ref={pendingDescRef}
                        rows={4}
                        value={pendingDescription}
                        onChange={(e) => setPendingDescription(e.target.value)}
                        placeholder="Describe the scheduled action in detail..."
                        className="w-full mt-1 bg-zinc-900/60 border border-zinc-700/40 rounded px-2 py-2 text-sm text-zinc-200 resize-vertical"
                      />
                    </div>

                    <div className="flex items-center gap-3">
                      <div className="flex items-center gap-2">
                        <label className="text-xs text-zinc-300">Repeat</label>
                        <select
                          value={pendingRecurrence.frequency}
                          onChange={(e) => setPendingRecurrence(prev => ({ ...prev, frequency: e.target.value as any }))}
                          className="text-xs bg-zinc-900/60 border border-zinc-700/40 rounded px-2 py-1"
                        >
                          <option value="none">None</option>
                          <option value="daily">Daily</option>
                          <option value="weekly">Weekly</option>
                          <option value="monthly">Monthly</option>
                          <option value="yearly">Yearly</option>
                        </select>
                        <input
                          type="number"
                          min={1}
                          value={pendingRecurrence.interval}
                          onChange={(e) => setPendingRecurrence(prev => ({ ...prev, interval: Number(e.target.value) || 1 }))}
                          className="text-xs w-16 bg-zinc-900/60 border border-zinc-700/40 rounded px-2 py-1"
                          title="Repeat every N units"
                        />
                      </div>

                      {/* If weekly, show weekday toggles */}
                      {pendingRecurrence.frequency === 'weekly' && (
                        <div className="flex items-center gap-1">
                          {['S', 'M', 'T', 'W', 'T', 'F', 'S'].map((d, i) => {
                            const active = pendingRecurrence.weekdays?.includes(i);
                            return (
                              <button
                                key={i}
                                onClick={() => setPendingRecurrence(prev => {
                                  const weekdays = new Set(prev.weekdays || []);
                                  if (weekdays.has(i)) weekdays.delete(i); else weekdays.add(i);
                                  return { ...prev, weekdays: Array.from(weekdays) };
                                })}
                                className={`text-xs w-6 h-6 rounded ${active ? 'bg-blue-600 text-white' : 'bg-zinc-800/40 text-zinc-300'}`}
                                title={['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][i]}
                              >
                                {d}
                              </button>
                            );
                          })}
                        </div>
                      )}

                      <div className="ml-auto flex items-center gap-2">
                        <button onClick={confirmAddPending} className="px-3 py-1 text-xs bg-green-600 rounded-md">Add</button>
                        <button onClick={cancelPending} className="px-3 py-1 text-xs text-zinc-300 hover:text-white">Cancel</button>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Simple calendar month view */}
              {/** pass stable handlers to avoid re-rendering CalendarView */}
              <CalendarView scheduledActions={scheduledActions} onAdd={handleCalendarAdd} onUpdate={updateScheduledAction} onRemove={removeScheduledAction} openSlotPopover={openSlotPopover} />

              {/* Slot popover — positioned near the clicked slot (bottom-right) */}
              {activeSlot && (
                <div
                  ref={popoverRef}
                  style={popoverPos ? { left: popoverPos.left, top: popoverPos.top } : { left: 0, top: 0 }}
                  className="fixed z-60 w-72 bg-zinc-900/95 border border-zinc-700/40 rounded-md p-2 shadow-lg text-sm"
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="text-xs text-zinc-300">Slot: {activeSlot.key}</div>
                    <button onClick={closeSlotPopover} className="text-xs text-zinc-400 hover:text-white">✕</button>
                  </div>

                  {/* compute and show actions for the slot (read-only list). Clicking a task opens the inline editor. */}
                  {(() => {
                    if (!activeSlot) return null;
                    const k = activeSlot.key;
                    let listed: ScheduledAction[] = [];
                    if (k.includes('T')) {
                      const [d, t] = k.split('T');
                      const hour = t.slice(0, 2);
                      listed = scheduledActions.filter(a => a.date === d && a.time && a.time.startsWith(hour));
                    } else {
                      listed = scheduledActions.filter(a => a.date === k);
                    }

                    return (
                      <div>
                        <div className="text-xs text-zinc-300 mb-2">{listed.length} task(s)</div>
                        <div className="space-y-1 max-h-40 overflow-auto">
                          {listed.length === 0 && <div className="text-xs text-zinc-500">No tasks in this slot</div>}
                          {listed.map(a => (
                            <div
                              key={a.id}
                              className="p-1 bg-zinc-800/50 rounded flex items-start justify-between cursor-pointer hover:bg-zinc-700/30 transition-colors"
                              onClick={() => startEditFromPopover(a.id)}
                            >
                              <div className="flex-1">
                                <div className="text-[12px] text-zinc-200 hover:text-white truncate">{a.time} — {a.description}</div>
                              </div>
                              <div className="ml-2 flex items-center gap-1">
                                <button
                                  onClick={(e) => { e.stopPropagation(); handlePopoverDelete(a.id); }}
                                  className="text-xs text-red-500 px-2 py-0.5 rounded hover:bg-red-600 hover:text-white transition-colors"
                                  title="Delete"
                                >
                                  Delete
                                </button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    );
                  })()}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer - compact */}
        <div className="flex justify-end gap-2 px-3 py-2 border-t border-zinc-700/40">
          <button
            onClick={onClose}
            className="px-3 py-1 text-xs text-zinc-300 hover:text-white transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-xs font-medium transition-colors"
          >
            Save
          </button>
        </div>
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
};

// --- Main ThreadNode Component ---

const ThreadNode: React.FC<NodeProps<ThreadNodeData>> = ({ id, data, selected }) => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { setNodes } = useReactFlow();

  // Fetch data on mount to ensure freshness
  useEffect(() => {
    const fetchData = async () => {
      if (!data.threadId) return;
      try {
        const [threadData, tasks] = await Promise.all([
          apiClient.getThread(data.threadId),
          apiClient.listScheduledTasks(data.threadId)
        ]);

        const mappedTasks: ScheduledAction[] = tasks.map((t: any) => {
          const dateObj = new Date(t.scheduled_at);
          const date = dateObj.toISOString().split('T')[0];
          const time = dateObj.toTimeString().slice(0, 5);
          return {
            id: t.id,
            date,
            time,
            description: t.description,
            recurrence: t.recurrence
          };
        });

        setNodes((nodes) => nodes.map((node) => {
          if (node.id === id) {
            return {
              ...node,
              data: {
                ...node.data,
                name: threadData.name,
                description: threadData.description,
                systemPrompt: threadData.instructions,
                scheduledActions: mappedTasks
              }
            };
          }
          return node;
        }));
      } catch (error) {
        console.error('Failed to fetch thread data:', error);
      }
    };

    fetchData();
  }, [data.threadId, id, setNodes]);

  return (
    <>
      <div
        className={`px-4 py-3 shadow-lg rounded-lg border-2 min-w-[200px] transition-all cursor-pointer ${selected
          ? 'border-blue-500 bg-blue-500/10'
          : 'border-zinc-600 bg-zinc-800 hover:border-zinc-500'
          }`}
        onDoubleClick={() => setIsModalOpen(true)}
      >
        {/* Top Port - Unlabeled */}
        <Handle
          type="target"
          position={Position.Top}
          className="w-3 h-3 bg-blue-400 border-2 border-white"
        />

        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 bg-blue-500/20 rounded-lg">
            <MessageSquareIcon className="w-5 h-5 text-blue-400" />
          </div>
          <div className="flex-1">
            <h3 className="font-semibold text-white text-sm">{data.name}</h3>
            <p className="text-xs text-zinc-400">{data.description}</p>
          </div>
          {/* Make the pen icon clickable to open the modal */}
          <button
            onClick={() => setIsModalOpen(true)}
            aria-label="Edit agent"
            title="Edit agent"
            className="p-1 rounded hover:bg-zinc-700/30 transition-colors"
          >
            <EditIcon className="w-4 h-4 text-zinc-400 hover:text-white" />
          </button>
        </div>

        <div className="flex items-center justify-between text-xs">
          <span className="text-zinc-400">AI Agent</span>
          {data.scheduledActions && data.scheduledActions.length > 0 && (
            <span className="text-green-400 flex items-center gap-1">
              <CalendarIcon className="w-3 h-3" />
              {data.scheduledActions.length} scheduled
            </span>
          )}
        </div>

        {/* Bottom Port - Labeled "tools" */}
        <Handle
          type="source"
          position={Position.Bottom}
          className="w-3 h-3 bg-purple-400 border-2 border-white relative"
        >
          <div className="absolute -top-6 left-1/2 transform -translate-x-1/2 text-xs text-purple-300 whitespace-nowrap">
            tools
          </div>
        </Handle>
      </div>

      <ThreadNodeModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        data={data}
        onUpdate={async (updatedData) => {
          try {
            // 1. Update Thread Details (Name, Description, Instructions)
            if (data.threadId) {
              await apiClient.updateThread(data.threadId, {
                name: updatedData.name,
                description: updatedData.description,
                instructions: updatedData.systemPrompt
              });
            }

            // 2. Handle Scheduled Tasks
            if (data.threadId && updatedData.scheduledActions) {
              const originalTasks = data.scheduledActions || [];
              const newTasks = updatedData.scheduledActions;

              // Identify Created Tasks (IDs that are not UUIDs, assuming UUID length > 30)
              const toCreate = newTasks.filter(t => t.id.length < 30);

              // Identify Updated Tasks (IDs that are UUIDs and have changed)
              const toUpdate = newTasks.filter(t => {
                if (t.id.length < 30) return false; // New task
                const original = originalTasks.find(o => o.id === t.id);
                if (!original) return false; // Should not happen if logic is correct
                return JSON.stringify(original) !== JSON.stringify(t);
              });

              // Identify Deleted Tasks (IDs in original but not in new)
              const toDelete = originalTasks.filter(o => !newTasks.find(n => n.id === o.id));

              // Execute API Calls
              // Create
              for (const task of toCreate) {
                // Convert frontend date/time to backend scheduled_at
                const scheduledAt = new Date(`${task.date}T${task.time || '00:00'}:00`).toISOString();
                await apiClient.createScheduledTask(data.threadId, {
                  scheduled_at: scheduledAt,
                  description: task.description,
                  recurrence: task.recurrence
                });
              }

              // Update
              for (const task of toUpdate) {
                const scheduledAt = new Date(`${task.date}T${task.time || '00:00'}:00`).toISOString();
                await apiClient.updateScheduledTask(task.id, {
                  scheduled_at: scheduledAt,
                  description: task.description,
                  recurrence: task.recurrence
                });
              }

              // Delete
              for (const task of toDelete) {
                await apiClient.deleteScheduledTask(task.id);
              }

              // Refresh tasks from backend to get real UUIDs and ensure sync
              const refreshedTasks = await apiClient.listScheduledTasks(data.threadId);

              // Map backend tasks back to frontend format
              const mappedTasks: ScheduledAction[] = refreshedTasks.map((t: any) => {
                const dateObj = new Date(t.scheduled_at);
                const date = dateObj.toISOString().split('T')[0];
                const time = dateObj.toTimeString().slice(0, 5);
                return {
                  id: t.id,
                  date,
                  time,
                  description: t.description,
                  recurrence: t.recurrence
                };
              });

              // Update local node state with refreshed tasks
              setNodes((nodes) => nodes.map((node) => {
                if (node.id === id) {
                  return {
                    ...node,
                    data: {
                      ...node.data,
                      ...updatedData,
                      scheduledActions: mappedTasks
                    }
                  };
                }
                return node;
              }));

            } else {
              // Just update local node state if no tasks involved (fallback)
              setNodes((nodes) => nodes.map((node) => {
                if (node.id === id) {
                  return {
                    ...node,
                    data: {
                      ...node.data,
                      ...updatedData
                    }
                  };
                }
                return node;
              }));
            }

          } catch (error) {
            console.error('Failed to update thread or tasks:', error);
            // Optionally show an error toast here
          }
        }}
      />
    </>
  );
};

export default ThreadNode;