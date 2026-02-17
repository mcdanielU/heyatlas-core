"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createTrip } from "@/lib/api";
import Navbar from "@/components/Navbar";

const INTERESTS = [
  { label: "Food & Dining", icon: "🍽️" },
  { label: "Culture & History", icon: "🏛️" },
  { label: "Architecture", icon: "🏙️" },
  { label: "Nature & Outdoors", icon: "🌿" },
  { label: "Nightlife", icon: "🎶" },
  { label: "Shopping", icon: "🛍️" },
  { label: "Art & Museums", icon: "🎨" },
  { label: "Beach & Water", icon: "🏖️" },
  { label: "Adventure & Sports", icon: "⛷️" },
  { label: "Local Experiences", icon: "🗺️" },
];

export default function PlanPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [destination, setDestination] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [numTravelers, setNumTravelers] = useState(2);
  const [interests, setInterests] = useState<string[]>([]);
  const [budget, setBudget] = useState("moderate");
  const [pace, setPace] = useState("moderate");
  const [dietary, setDietary] = useState("");

  const toggleInterest = (i: string) =>
    setInterests((prev) => prev.includes(i) ? prev.filter((x) => x !== i) : [...prev, i]);

  const handleSubmit = async () => {
    setError("");
    setLoading(true);
    try {
      const result = await createTrip({
        destination,
        start_date: startDate,
        end_date: endDate,
        num_travelers: numTravelers,
        preferences: {
          interests,
          budget,
          pace,
          dietary_restrictions: dietary ? dietary.split(",").map((d) => d.trim()) : [],
        },
      });
      router.push(`/trip/${result.trip_id}`);
    } catch (err: any) {
      setError(err.message || "Failed to create trip");
      setLoading(false);
    }
  };

  const days = startDate && endDate
    ? Math.round((new Date(endDate).getTime() - new Date(startDate).getTime()) / 86400000) + 1
    : null;

  return (
    <div className="min-h-screen bg-[#fafaf9]">
      <Navbar />
      <div className="max-w-xl mx-auto px-6 pt-12 pb-24">

        {/* Header */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-[#0f0f0e] tracking-tight mb-1">Plan your trip</h1>
          <p className="text-sm text-[#737370]">
            Tell us about your dream trip and we'll create the perfect itinerary.
          </p>
        </div>

        {/* Progress bar */}
        <div className="flex gap-1.5 mb-10">
          {[1, 2, 3].map((s) => (
            <div
              key={s}
              className={`h-1 flex-1 rounded-full transition-all duration-300 ${
                s <= step ? "bg-[#0f0f0e]" : "bg-[#e8e8e5]"
              }`}
            />
          ))}
        </div>

        {/* Step 1 */}
        {step === 1 && (
          <div className="space-y-5">
            <div>
              <label className="block text-xs font-medium text-[#737370] mb-1.5 uppercase tracking-widest">
                Where to?
              </label>
              <input
                type="text"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="input-field text-base"
                placeholder="Paris, Tokyo, New York..."
                autoFocus
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-[#737370] mb-1.5 uppercase tracking-widest">
                  From
                </label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#737370] mb-1.5 uppercase tracking-widest">
                  To
                </label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="input-field"
                />
              </div>
            </div>

            {days && days > 0 && (
              <p className="text-xs text-[#737370] text-center">
                {days} {days === 1 ? "day" : "days"}
              </p>
            )}

            <div>
              <label className="block text-xs font-medium text-[#737370] mb-3 uppercase tracking-widest">
                Travelers
              </label>
              <div className="flex items-center gap-4">
                <button
                  onClick={() => setNumTravelers(Math.max(1, numTravelers - 1))}
                  className="w-9 h-9 rounded-xl border border-[#e8e8e5] bg-white flex items-center justify-center
                    text-[#737370] hover:bg-[#fafaf9] hover:border-[#d4d4d0] transition-all text-lg font-light"
                >
                  −
                </button>
                <span className="text-xl font-semibold text-[#0f0f0e] w-6 text-center">{numTravelers}</span>
                <button
                  onClick={() => setNumTravelers(Math.min(20, numTravelers + 1))}
                  className="w-9 h-9 rounded-xl border border-[#e8e8e5] bg-white flex items-center justify-center
                    text-[#737370] hover:bg-[#fafaf9] hover:border-[#d4d4d0] transition-all text-lg font-light"
                >
                  +
                </button>
                <span className="text-sm text-[#737370]">
                  {numTravelers === 1 ? "person" : "people"}
                </span>
              </div>
            </div>

            <button
              onClick={() => setStep(2)}
              disabled={!destination || !startDate || !endDate}
              className="btn-primary w-full py-3 rounded-xl"
            >
              Continue
            </button>
          </div>
        )}

        {/* Step 2 */}
        {step === 2 && (
          <div className="space-y-8">
            <div>
              <label className="block text-xs font-medium text-[#737370] mb-3 uppercase tracking-widest">
                What are you into?
              </label>
              <div className="flex flex-wrap gap-2">
                {INTERESTS.map(({ label, icon }) => (
                  <button
                    key={label}
                    onClick={() => toggleInterest(label)}
                    className={`flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-sm font-medium
                      transition-all duration-150 border ${
                      interests.includes(label)
                        ? "bg-[#0f0f0e] text-white border-[#0f0f0e]"
                        : "bg-white text-[#737370] border-[#e8e8e5] hover:border-[#d4d4d0] hover:text-[#0f0f0e]"
                    }`}
                  >
                    <span>{icon}</span>
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-[#737370] mb-3 uppercase tracking-widest">Budget</label>
              <div className="grid grid-cols-3 gap-2.5">
                {[
                  { v: "budget", l: "Budget", d: "Save where possible" },
                  { v: "moderate", l: "Moderate", d: "Best value" },
                  { v: "luxury", l: "Luxury", d: "Spare no expense" },
                ].map((o) => (
                  <button
                    key={o.v}
                    onClick={() => setBudget(o.v)}
                    className={`p-4 rounded-xl border text-left transition-all duration-150 ${
                      budget === o.v
                        ? "border-[#0f0f0e] bg-[#0f0f0e] text-white"
                        : "border-[#e8e8e5] bg-white hover:border-[#d4d4d0]"
                    }`}
                  >
                    <span className={`block text-sm font-semibold mb-0.5 ${budget === o.v ? "text-white" : "text-[#0f0f0e]"}`}>
                      {o.l}
                    </span>
                    <span className={`text-xs ${budget === o.v ? "text-white/70" : "text-[#737370]"}`}>{o.d}</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-[#737370] mb-3 uppercase tracking-widest">Pace</label>
              <div className="grid grid-cols-3 gap-2.5">
                {[
                  { v: "relaxed", l: "Relaxed", d: "Take it easy" },
                  { v: "moderate", l: "Balanced", d: "Mix of both" },
                  { v: "packed", l: "Action-packed", d: "See it all" },
                ].map((o) => (
                  <button
                    key={o.v}
                    onClick={() => setPace(o.v)}
                    className={`p-4 rounded-xl border text-left transition-all duration-150 ${
                      pace === o.v
                        ? "border-[#0f0f0e] bg-[#0f0f0e] text-white"
                        : "border-[#e8e8e5] bg-white hover:border-[#d4d4d0]"
                    }`}
                  >
                    <span className={`block text-sm font-semibold mb-0.5 ${pace === o.v ? "text-white" : "text-[#0f0f0e]"}`}>
                      {o.l}
                    </span>
                    <span className={`text-xs ${pace === o.v ? "text-white/70" : "text-[#737370]"}`}>{o.d}</span>
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-3">
              <button onClick={() => setStep(1)} className="btn-secondary flex-1">Back</button>
              <button onClick={() => setStep(3)} className="btn-primary flex-1">Continue</button>
            </div>
          </div>
        )}

        {/* Step 3 */}
        {step === 3 && (
          <div className="space-y-5">
            <div className="card">
              <h3 className="text-xs font-medium text-[#737370] uppercase tracking-widest mb-4">Trip Summary</h3>
              <div className="space-y-3">
                {[
                  { l: "Destination", v: destination },
                  { l: "Dates", v: `${startDate} → ${endDate}${days ? ` (${days} days)` : ""}` },
                  { l: "Travelers", v: `${numTravelers} ${numTravelers === 1 ? "person" : "people"}` },
                  { l: "Budget", v: budget.charAt(0).toUpperCase() + budget.slice(1) },
                  { l: "Pace", v: pace === "moderate" ? "Balanced" : pace.charAt(0).toUpperCase() + pace.slice(1) },
                ].map((r) => (
                  <div key={r.l} className="flex justify-between items-center py-2 border-b border-[#e8e8e5] last:border-0">
                    <span className="text-xs text-[#737370]">{r.l}</span>
                    <span className="text-sm font-medium text-[#0f0f0e]">{r.v}</span>
                  </div>
                ))}
                {interests.length > 0 && (
                  <div className="pt-1">
                    <p className="text-xs text-[#737370] mb-2">Interests</p>
                    <div className="flex flex-wrap gap-1.5">
                      {interests.map((i) => (
                        <span key={i} className="px-2.5 py-1 bg-[#fafaf9] border border-[#e8e8e5] text-[#737370] rounded-lg text-xs">
                          {i}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-[#737370] mb-1.5 uppercase tracking-widest">
                Dietary restrictions
                <span className="normal-case ml-1 text-[#b0b0ac]">(optional)</span>
              </label>
              <input
                type="text"
                value={dietary}
                onChange={(e) => setDietary(e.target.value)}
                className="input-field"
                placeholder="e.g. vegetarian, nut allergy"
              />
            </div>

            {error && (
              <div className="flex items-center gap-2 bg-red-50 border border-red-100 text-red-600 text-xs p-3 rounded-xl">
                <svg className="w-3.5 h-3.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                {error}
              </div>
            )}

            <div className="flex gap-3">
              <button onClick={() => setStep(2)} className="btn-secondary flex-1" disabled={loading}>Back</button>
              <button onClick={handleSubmit} disabled={loading} className="btn-primary flex-1 py-3">
                {loading ? (
                  <span className="flex items-center gap-2">
                    <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/>
                    </svg>
                    Generating...
                  </span>
                ) : "Generate Itinerary ✦"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
