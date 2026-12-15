import React, { useEffect, useState } from "react";
import { Calendar as CalendarIcon, CheckCircle2, Loader2, Plus, Trash2 } from "lucide-react";
import { api } from "../lib/api";
import type { CalendarEvent } from "../types";

const TYPE_COLORS: Record<CalendarEvent["event_type"], string> = {
  schedule: "#7865F5",
  deadline: "#FFB86B",
  mock_test: "#35D6C0",
  milestone: "#35D6C0",
  exam: "#FFB86B",
};

export default function CalendarPage() {
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [view, setView] = useState<"daily" | "weekly" | "monthly">("weekly");
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().slice(0, 10));
  const [loading, setLoading] = useState(true);
  const [draggedId, setDraggedId] = useState<number | null>(null);

  // Add form
  const [title, setTitle] = useState("");
  const [eventType, setEventType] = useState<CalendarEvent["event_type"]>("schedule");
  const [subject, setSubject] = useState("DSA");
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [startTime, setStartTime] = useState("09:00");
  const [endTime, setEndTime] = useState("10:30");

  useEffect(() => {
    api
      .get<CalendarEvent[]>("/api/calendar")
      .then(setEvents)
      .finally(() => setLoading(false));
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    const created = await api.post<CalendarEvent>("/api/calendar", {
      title,
      event_type: eventType,
      subject,
      date,
      start_time: startTime,
      end_time: endTime,
    });
    setEvents((prev) => [...prev, created]);
    setTitle("");
  };

  const handleDropOnDate = async (targetDate: string) => {
    if (draggedId === null) return;
    const updated = await api.patch<CalendarEvent>(`/api/calendar/${draggedId}`, { date: targetDate });
    setEvents((prev) => prev.map((ev) => (ev.id === updated.id ? updated : ev)));
    setDraggedId(null);
  };

  const toggleComplete = async (ev: CalendarEvent) => {
    const updated = await api.patch<CalendarEvent>(`/api/calendar/${ev.id}`, { completed: !ev.completed });
    setEvents((prev) => prev.map((item) => (item.id === updated.id ? updated : item)));
  };

  const deleteEvent = async (id: number) => {
    await api.delete(`/api/calendar/${id}`);
    setEvents((prev) => prev.filter((e) => e.id !== id));
  };

  // Build week or month date cells
  const baseDate = new Date(selectedDate + "T00:00:00");
  const weekDays = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(baseDate);
    d.setDate(baseDate.getDate() - baseDate.getDay() + i);
    return d.toISOString().slice(0, 10);
  });

  const year = baseDate.getFullYear();
  const month = baseDate.getMonth();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const monthDates = Array.from({ length: daysInMonth }, (_, i) => {
    const d = new Date(year, month, i + 1);
    return d.toISOString().slice(0, 10);
  });

  if (loading) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-7 w-7 animate-spin text-[#7865F5]" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <h1 className="font-display text-2xl font-bold sm:text-3xl">Learning Calendar</h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Drag and drop events across dates to reschedule study blocks, mock tests, deadlines, and exams.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="input-field w-auto py-1.5 text-xs"
          />
          {(["daily", "weekly", "monthly"] as const).map((v) => (
            <button
              key={v}
              onClick={() => setView(v)}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold capitalize ${
                view === v
                  ? "bg-[#7865F5] text-white"
                  : "border border-[var(--border-subtle)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
              }`}
            >
              {v}
            </button>
          ))}
        </div>
      </div>

      {/* Add Event Bar */}
      <form onSubmit={handleAdd} className="aurora-card grid gap-3 p-4 sm:grid-cols-6">
        <input
          required
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Event title (e.g. GATE Mock #3)"
          className="input-field text-xs sm:col-span-2"
        />
        <select value={eventType} onChange={(e) => setEventType(e.target.value as CalendarEvent["event_type"])} className="input-field text-xs">
          <option value="schedule">Study Schedule</option>
          <option value="deadline">Assignment Deadline</option>
          <option value="mock_test">Mock Test</option>
          <option value="milestone">Project Milestone</option>
          <option value="exam">Examination Date</option>
        </select>
        <input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="input-field text-xs" />
        <div className="flex gap-1.5">
          <input type="time" value={startTime} onChange={(e) => setStartTime(e.target.value)} className="input-field text-xs" />
          <input type="time" value={endTime} onChange={(e) => setEndTime(e.target.value)} className="input-field text-xs" />
        </div>
        <button type="submit" className="btn-primary inline-flex items-center justify-center gap-1.5 py-2 text-xs">
          <Plus className="h-3.5 w-3.5" /> Add Event
        </button>
      </form>

      {/* Daily View */}
      {view === "daily" && (
        <div className="aurora-card p-6">
          <h2 className="mb-4 flex items-center gap-2 font-display text-lg font-bold">
            <CalendarIcon className="h-5 w-5 text-[#7865F5]" /> Schedule for {selectedDate}
          </h2>
          <div className="space-y-3">
            {events.filter((e) => e.date === selectedDate).length === 0 ? (
              <p className="text-sm text-[var(--text-secondary)]">No events on {selectedDate}.</p>
            ) : (
              events
                .filter((e) => e.date === selectedDate)
                .map((ev) => (
                  <div key={ev.id} className="flex items-center justify-between rounded-xl bg-[var(--bg-elevated)] p-4 text-xs">
                    <div>
                      <span className="font-mono text-[11px]" style={{ color: TYPE_COLORS[ev.event_type] }}>
                        {ev.event_type.replace("_", " ").toUpperCase()} · {ev.start_time}–{ev.end_time}
                      </span>
                      <div className={`mt-1 text-sm font-semibold ${ev.completed ? "line-through opacity-60" : ""}`}>{ev.title}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <button onClick={() => toggleComplete(ev)} className="text-[#35D6C0]">
                        <CheckCircle2 className="h-4 w-4" />
                      </button>
                      <button onClick={() => deleteEvent(ev.id)} className="text-red-400">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                ))
            )}
          </div>
        </div>
      )}

      {/* Weekly Drag-and-Drop View */}
      {view === "weekly" && (
        <div className="grid gap-3 md:grid-cols-7">
          {weekDays.map((d) => {
            const dayEvents = events.filter((e) => e.date === d);
            return (
              <div
                key={d}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => handleDropOnDate(d)}
                className="aurora-card min-h-[240px] p-3"
              >
                <div className="mb-2 border-b border-[var(--border-subtle)] pb-2 font-mono text-xs font-semibold">
                  {d}
                </div>
                <div className="space-y-2">
                  {dayEvents.map((ev) => (
                    <div
                      key={ev.id}
                      draggable
                      onDragStart={() => setDraggedId(ev.id)}
                      className="cursor-grab rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-elevated)] p-2.5 text-xs active:cursor-grabbing"
                      style={{ borderLeftWidth: 3, borderLeftColor: TYPE_COLORS[ev.event_type] }}
                    >
                      <div className="flex items-center justify-between text-[10px] font-mono text-[var(--text-secondary)]">
                        <span>{ev.start_time}</span>
                        <button onClick={() => deleteEvent(ev.id)} className="hover:text-red-400">
                          ×
                        </button>
                      </div>
                      <div className={`mt-1 font-medium ${ev.completed ? "line-through opacity-60" : ""}`}>{ev.title}</div>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Monthly Drag-and-Drop View */}
      {view === "monthly" && (
        <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4 lg:grid-cols-7">
          {monthDates.map((d) => {
            const dayEvents = events.filter((e) => e.date === d);
            return (
              <div
                key={d}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => handleDropOnDate(d)}
                className="aurora-card min-h-[120px] p-2.5"
              >
                <div className="font-mono text-[11px] text-[var(--text-secondary)]">{d.slice(8)}</div>
                <div className="mt-1.5 space-y-1">
                  {dayEvents.map((ev) => (
                    <div
                      key={ev.id}
                      draggable
                      onDragStart={() => setDraggedId(ev.id)}
                      className="cursor-grab truncate rounded bg-[#7865F5]/20 px-1.5 py-0.5 text-[10px]"
                      title={ev.title}
                    >
                      {ev.title}
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
