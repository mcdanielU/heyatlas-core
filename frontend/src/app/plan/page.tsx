"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createTrip } from "@/lib/api";
import Navbar from "@/components/Navbar";

const INTEREST_OPTIONS = [
  "Food & Dining",
  "Culture & History",
  "Architecture",
  "Nature & Outdoors",
  "Nightlife",
  "Shopping",
  "Art & Museums",
  "Beach & Water",
  "Adventure & Sports",
  "Local Experiences",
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

  const toggleInterest = (interest: string) => {
    setInterests((prev) =>
      prev.includes(interest)
        ? prev.filter((i) => i !== interest)
        : [...prev, interest]
    );
  };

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
          dietary_restrictions: dietary
            ? dietary.split(",").map((d) => d.trim())
            : [],
        },
      });
      router.push(`/trip/${result.trip_id}`);
    } catch (err: any) {
      setError(err.message || "Failed to create trip");
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <div className="max-w-2xl mx-auto px-6 pt-12 pb-20">
        <div className="mb-10">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Plan your trip
          </h1>
          <p className="text-gray-500">
            Tell us about your dream trip and we&apos;ll create the perfect itinerary.
          </p>
        </div>

        {/* Progress */}
        <div className="flex gap-2 mb-10">
          {[1, 2, 3].map((s) => (
            <div
              key={s}
              className={`h-1 flex-1 rounded-full transition-colors duration-300 ${
                s <= step ? "bg-gray-900" : "bg-gray-200"
              }`}
            />
          ))}
        </div>

        {/* Step 1: Destination & Dates */}
        {step === 1 && (
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Where do you want to go?
              </label>
              <input
                type="text"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
                className="input-field text-lg"
                placeholder="Paris, Tokyo, New York..."
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Start date
                </label>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="input-field"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  End date
                </label>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="input-field"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Number of travelers
              </label>
              <div className="flex items-center gap-4">
                <button
                  onClick={() => setNumTravelers(Math.max(1, numTravelers - 1))}
                  className="w-10 h-10 rounded-lg border border-gray-200 flex items-center justify-center
                             text-gray-600 hover:bg-gray-50 transition-colors"
                >
                  -
                </button>
                <span className="text-xl font-medium text-gray-900 w-8 text-center">
                  {numTravelers}
                </span>
                <button
                  onClick={() =>
                    setNumTravelers(Math.min(20, numTravelers + 1))
                  }
                  className="w-10 h-10 rounded-lg border border-gray-200 flex items-center justify-center
                             text-gray-600 hover:bg-gray-50 transition-colors"
                >
                  +
                </button>
              </div>
            </div>

            <button
              onClick={() => setStep(2)}
              disabled={!destination || !startDate || !endDate}
              className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Continue
            </button>
          </div>
        )}

        {/* Step 2: Preferences */}
        {step === 2 && (
          <div className="space-y-8">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-3">
                What are you interested in?
              </label>
              <div className="flex flex-wrap gap-2">
                {INTEREST_OPTIONS.map((interest) => (
                  <button
                    key={interest}
                    onClick={() => toggleInterest(interest)}
                    className={`px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 ${
                      interests.includes(interest)
                        ? "bg-gray-900 text-white"
                        : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                    }`}
                  >
                    {interest}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-3">
                Budget level
              </label>
              <div className="grid grid-cols-3 gap-3">
                {[
                  { value: "budget", label: "Budget", desc: "Save where possible" },
                  { value: "moderate", label: "Moderate", desc: "Best value" },
                  { value: "luxury", label: "Luxury", desc: "Spare no expense" },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setBudget(opt.value)}
                    className={`p-4 rounded-lg border text-left transition-all duration-200 ${
                      budget === opt.value
                        ? "border-gray-900 bg-gray-50"
                        : "border-gray-200 hover:border-gray-300"
                    }`}
                  >
                    <span className="block font-medium text-gray-900">
                      {opt.label}
                    </span>
                    <span className="text-sm text-gray-500">{opt.desc}</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-3">
                Trip pace
              </label>
              <div className="grid grid-cols-3 gap-3">
                {[
                  { value: "relaxed", label: "Relaxed", desc: "Take it easy" },
                  { value: "moderate", label: "Balanced", desc: "Mix of both" },
                  { value: "packed", label: "Action-packed", desc: "See it all" },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setPace(opt.value)}
                    className={`p-4 rounded-lg border text-left transition-all duration-200 ${
                      pace === opt.value
                        ? "border-gray-900 bg-gray-50"
                        : "border-gray-200 hover:border-gray-300"
                    }`}
                  >
                    <span className="block font-medium text-gray-900">
                      {opt.label}
                    </span>
                    <span className="text-sm text-gray-500">{opt.desc}</span>
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-3">
              <button onClick={() => setStep(1)} className="btn-secondary flex-1">
                Back
              </button>
              <button onClick={() => setStep(3)} className="btn-primary flex-1">
                Continue
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Review & Submit */}
        {step === 3 && (
          <div className="space-y-6">
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Trip Summary</h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">Destination</span>
                  <span className="text-gray-900 font-medium">{destination}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Dates</span>
                  <span className="text-gray-900">{startDate} to {endDate}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Travelers</span>
                  <span className="text-gray-900">{numTravelers}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Budget</span>
                  <span className="text-gray-900 capitalize">{budget}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Pace</span>
                  <span className="text-gray-900 capitalize">{pace}</span>
                </div>
                {interests.length > 0 && (
                  <div className="pt-2">
                    <span className="text-gray-500 block mb-2">Interests</span>
                    <div className="flex flex-wrap gap-1">
                      {interests.map((i) => (
                        <span
                          key={i}
                          className="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs"
                        >
                          {i}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Dietary restrictions (optional)
              </label>
              <input
                type="text"
                value={dietary}
                onChange={(e) => setDietary(e.target.value)}
                className="input-field"
                placeholder="e.g. vegetarian, gluten-free"
              />
            </div>

            {error && (
              <div className="bg-red-50 border border-red-100 text-red-600 text-sm p-3 rounded-lg">
                {error}
              </div>
            )}

            <div className="flex gap-3">
              <button onClick={() => setStep(2)} className="btn-secondary flex-1">
                Back
              </button>
              <button
                onClick={handleSubmit}
                disabled={loading}
                className="btn-primary flex-1 disabled:opacity-50"
              >
                {loading ? "Creating trip..." : "Generate Itinerary"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
