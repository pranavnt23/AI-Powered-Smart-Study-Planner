"use client";

import { useState, useEffect } from "react";
import {
  getLearningProfile,
  updateLearningProfile,
  LearningProfile,
  LearningProfileUpdate,
} from "../../services/profile.service";

interface ProfilePanelProps {
  onLogout?: () => void;
}

export function ProfilePanel({ onLogout }: ProfilePanelProps) {
  const [profile, setProfile] = useState<LearningProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [statusMessage, setStatusMessage] = useState<{
    type: "success" | "error";
    text: string;
  } | null>(null);

  // Form field states
  const [availableHours, setAvailableHours] = useState<number>(4.0);
  const [preferredTime, setPreferredTime] = useState<
    "early_morning" | "morning" | "afternoon" | "evening" | "late_night"
  >("evening");
  const [learningSpeed, setLearningSpeed] = useState<"slow" | "medium" | "fast">("medium");
  const [difficultyPref, setDifficultyPref] = useState<"gradual" | "balanced" | "challenging">("balanced");
  const [revisionFreq, setRevisionFreq] = useState<"low" | "standard" | "high">("standard");
  const [sessionMins, setSessionMins] = useState<number>(45);
  const [breakMins, setBreakMins] = useState<number>(15);

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    setIsLoading(true);
    setStatusMessage(null);
    try {
      const data = await getLearningProfile();
      setProfile(data);
      setAvailableHours(data.available_hours_per_day);
      setPreferredTime(data.preferred_study_time);
      setLearningSpeed(data.learning_speed);
      setDifficultyPref(data.difficulty_preference);
      setRevisionFreq(data.revision_frequency);
      setSessionMins(data.session_duration_minutes);
      setBreakMins(data.break_duration_minutes);
    } catch (err: any) {
      console.error("Failed to load learning profile:", err);
      setStatusMessage({
        type: "error",
        text: "Could not load learning profile. Please check connection or sign in.",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setStatusMessage(null);

    const updatePayload: LearningProfileUpdate = {
      available_hours_per_day: Number(availableHours),
      preferred_study_time: preferredTime,
      learning_speed: learningSpeed,
      difficulty_preference: difficultyPref,
      revision_frequency: revisionFreq,
      session_duration_minutes: Number(sessionMins),
      break_duration_minutes: Number(breakMins),
      daily_focus_capacity: Math.round(Number(availableHours) * 60),
    };

    try {
      const updated = await updateLearningProfile(updatePayload);
      setProfile(updated);
      setStatusMessage({
        type: "success",
        text: "Learning profile successfully updated. AI Scheduler constraints calibrated.",
      });
    } catch (err: any) {
      console.error("Failed to save profile:", err);
      setStatusMessage({
        type: "error",
        text: err?.response?.data?.detail || "Failed to update profile. Please try again.",
      });
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) {
    return (
      <div className="mx-auto max-w-4xl rounded-lg border border-slate-800 bg-slate-900 p-8 text-center text-slate-400">
        <div className="inline-block h-6 w-6 animate-spin rounded-full border-2 border-blue-500 border-t-transparent" />
        <p className="mt-3 text-sm">Loading your personalized learning profile...</p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      {/* HEADER CARD */}
      <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Personalized Learning Intelligence
            </p>
            <h2 className="mt-1 text-2xl font-bold text-white">Student Learning Profile</h2>
            <p className="mt-1 text-sm text-slate-400">
              Configure your study constraints, speed baseline, and revision pacing for the AI Scheduler.
            </p>
          </div>
          {onLogout && (
            <button
              type="button"
              onClick={onLogout}
              className="self-start rounded border border-red-900/30 bg-red-900/10 px-3 py-1.5 text-xs font-medium text-red-400 hover:bg-red-900/20 transition"
            >
              Sign out
            </button>
          )}
        </div>
      </div>

      {/* FEEDBACK BANNERS */}
      {statusMessage && (
        <div
          className={`rounded-lg border p-4 text-sm font-medium ${
            statusMessage.type === "success"
              ? "border-emerald-800/40 bg-emerald-950/20 text-emerald-400"
              : "border-red-800/40 bg-red-950/20 text-red-400"
          }`}
        >
          {statusMessage.text}
        </div>
      )}

      {/* EDIT FORM */}
      <form onSubmit={handleSave} className="space-y-6">
        <div className="grid gap-6 md:grid-cols-2">
          {/* AVAILABLE HOURS */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <label htmlFor="available-hours" className="text-sm font-semibold text-white">
                Daily Study Budget (Hours/Day)
              </label>
              <p className="text-xs text-slate-400 mt-0.5">
                Maximum hours you can realistically dedicate per day.
              </p>
            </div>
            <div className="flex items-center gap-4">
              <input
                id="available-hours"
                type="range"
                min="0.5"
                max="12.0"
                step="0.5"
                value={availableHours}
                onChange={(e) => setAvailableHours(parseFloat(e.target.value))}
                className="w-full accent-blue-600 bg-slate-950"
              />
              <span className="w-16 rounded border border-slate-800 bg-slate-950 px-2 py-1 text-center font-mono text-sm font-bold text-blue-400">
                {availableHours}h
              </span>
            </div>
          </div>

          {/* PREFERRED STUDY TIME */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <label htmlFor="preferred-time" className="text-sm font-semibold text-white">
                Productivity Window
              </label>
              <p className="text-xs text-slate-400 mt-0.5">
                Time of day when your focus and retention are highest.
              </p>
            </div>
            <select
              id="preferred-time"
              value={preferredTime}
              onChange={(e) => setPreferredTime(e.target.value as any)}
              className="w-full rounded border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-blue-600 focus:outline-none"
            >
              <option value="early_morning">Early Morning (05:00 - 08:00)</option>
              <option value="morning">Morning (08:00 - 12:00)</option>
              <option value="afternoon">Afternoon (12:00 - 17:00)</option>
              <option value="evening">Evening (17:00 - 21:00)</option>
              <option value="late_night">Late Night (21:00 - 01:00)</option>
            </select>
          </div>

          {/* LEARNING SPEED */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <label htmlFor="learning-speed" className="text-sm font-semibold text-white">
                Learning Speed Baseline
              </label>
              <p className="text-xs text-slate-400 mt-0.5">
                Calibrates time multipliers for textbook & syllabus estimates.
              </p>
            </div>
            <select
              id="learning-speed"
              value={learningSpeed}
              onChange={(e) => setLearningSpeed(e.target.value as any)}
              className="w-full rounded border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-blue-600 focus:outline-none"
            >
              <option value="slow">Slow / Thorough (1.35x time buffer)</option>
              <option value="medium">Medium / Standard (1.0x baseline pace)</option>
              <option value="fast">Fast / Rapid Absorption (0.75x pace)</option>
            </select>
          </div>

          {/* DIFFICULTY PREFERENCE */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <label htmlFor="difficulty-pref" className="text-sm font-semibold text-white">
                Curriculum Pacing Strategy
              </label>
              <p className="text-xs text-slate-400 mt-0.5">
                How the AI scheduler orders topics by difficulty.
              </p>
            </div>
            <select
              id="difficulty-pref"
              value={difficultyPref}
              onChange={(e) => setDifficultyPref(e.target.value as any)}
              className="w-full rounded border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-blue-600 focus:outline-none"
            >
              <option value="gradual">Gradual (Foundational prerequisites first)</option>
              <option value="balanced">Balanced (Interleaved progression)</option>
              <option value="challenging">Challenging (High-importance deep dives early)</option>
            </select>
          </div>

          {/* REVISION FREQUENCY */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <label htmlFor="revision-freq" className="text-sm font-semibold text-white">
                Spaced Revision Cadence
              </label>
              <p className="text-xs text-slate-400 mt-0.5">
                Controls the frequency of active recall intervals.
              </p>
            </div>
            <select
              id="revision-freq"
              value={revisionFreq}
              onChange={(e) => setRevisionFreq(e.target.value as any)}
              className="w-full rounded border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-blue-600 focus:outline-none"
            >
              <option value="low">Low (Weekly summary review)</option>
              <option value="standard">Standard (1-3-7 day spaced repetition)</option>
              <option value="high">High (Intensive daily recall checkpoints)</option>
            </select>
          </div>

          {/* POMODORO SESSION SIZING */}
          <div className="rounded-lg border border-slate-800 bg-slate-900 p-6 space-y-4">
            <div>
              <p className="text-sm font-semibold text-white">Session Sizing (Minutes)</p>
              <p className="text-xs text-slate-400 mt-0.5">
                Target study block length and rest intervals.
              </p>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label htmlFor="session-block-mins" className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Study Block
                </label>
                <input
                  id="session-block-mins"
                  type="number"
                  min="15"
                  max="120"
                  step="5"
                  value={sessionMins}
                  onChange={(e) => setSessionMins(parseInt(e.target.value) || 45)}
                  className="mt-1 w-full rounded border border-slate-800 bg-slate-950 px-3 py-1.5 font-mono text-sm text-white focus:border-blue-600 focus:outline-none"
                />
              </div>
              <div>
                <label htmlFor="break-mins" className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Rest Break
                </label>
                <input
                  id="break-mins"
                  type="number"
                  min="5"
                  max="45"
                  step="5"
                  value={breakMins}
                  onChange={(e) => setBreakMins(parseInt(e.target.value) || 15)}
                  className="mt-1 w-full rounded border border-slate-800 bg-slate-950 px-3 py-1.5 font-mono text-sm text-white focus:border-blue-600 focus:outline-none"
                />
              </div>
            </div>
          </div>
        </div>

        {/* SUBMIT BUTTON */}
        <div className="flex items-center justify-between border-t border-slate-800 pt-6">
          <p className="text-xs text-slate-400">
            Changes automatically adjust future study schedules and revision plans.
          </p>
          <button
            type="submit"
            disabled={isSaving}
            className="rounded bg-blue-600 px-5 py-2 text-xs font-semibold text-white hover:bg-blue-500 disabled:opacity-50 transition"
          >
            {isSaving ? "Saving Preferences..." : "Save Learning Profile"}
          </button>
        </div>
      </form>
    </div>
  );
}
