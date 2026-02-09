"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { getTrip, createBooking } from "@/lib/api";
import Navbar from "@/components/Navbar";

export default function TripDetailPage() {
  const params = useParams();
  const router = useRouter();
  const tripId = params.id as string;

  const [trip, setTrip] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [bookingLoading, setBookingLoading] = useState<string | null>(null);
  const [error, setError] = useState("");

  const fetchTrip = async () => {
    try {
      const data = await getTrip(tripId);
      setTrip(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrip();
    // Poll for updates while planning
    const interval = setInterval(() => {
      fetchTrip();
    }, 5000);
    return () => clearInterval(interval);
  }, [tripId]);

  const handleBook = async (venue: any, dayDate: string) => {
    const key = `${venue.restaurant || venue.name}-${dayDate}`;
    setBookingLoading(key);
    try {
      await createBooking({
        trip_id: tripId,
        booking_type: venue.restaurant ? "restaurant" : "activity",
        venue_name: venue.restaurant || venue.name,
        venue_phone: venue.phone || "+10000000000",
        booking_date: dayDate,
        booking_time: venue.time,
        num_people: trip?.num_travelers || 2,
        notes: venue.cuisine ? `Cuisine: ${venue.cuisine}` : undefined,
      });
      alert(`Booking initiated for ${venue.restaurant || venue.name}!`);
    } catch (err: any) {
      alert(`Booking failed: ${err.message}`);
    } finally {
      setBookingLoading(null);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-white">
        <Navbar />
        <div className="max-w-4xl mx-auto px-6 pt-20 text-center">
          <div className="animate-pulse">
            <div className="h-8 bg-gray-200 rounded w-64 mx-auto mb-4"></div>
            <div className="h-4 bg-gray-100 rounded w-96 mx-auto"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-white">
        <Navbar />
        <div className="max-w-4xl mx-auto px-6 pt-20 text-center">
          <p className="text-red-600">{error}</p>
          <button onClick={() => router.push("/dashboard")} className="btn-primary mt-4">
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const itinerary = trip?.itinerary;
  const isGenerating = trip?.status === "planning" && !itinerary;

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <div className="max-w-4xl mx-auto px-6 pt-12 pb-20">
        {/* Header */}
        <div className="mb-10">
          <div className="flex items-center gap-3 mb-4">
            <span
              className={`px-3 py-1 rounded-full text-xs font-medium ${
                trip?.status === "confirmed"
                  ? "bg-green-50 text-green-700"
                  : trip?.status === "booking"
                  ? "bg-blue-50 text-blue-700"
                  : "bg-gray-100 text-gray-600"
              }`}
            >
              {trip?.status}
            </span>
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            {trip?.destination}
          </h1>
          <p className="text-gray-500">
            {trip?.start_date} to {trip?.end_date} &middot; {trip?.num_travelers}{" "}
            traveler{trip?.num_travelers > 1 ? "s" : ""}
          </p>
        </div>

        {/* Generating State */}
        {isGenerating && (
          <div className="card text-center py-12">
            <div className="inline-flex items-center gap-2 text-gray-500 mb-4">
              <svg
                className="animate-spin w-5 h-5"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
                />
              </svg>
              Generating your itinerary...
            </div>
            <p className="text-sm text-gray-400">
              Our AI is crafting the perfect trip for you. This usually takes 10-30 seconds.
            </p>
          </div>
        )}

        {/* Itinerary */}
        {itinerary && (
          <>
            {/* Summary */}
            {itinerary.summary && (
              <div className="card mb-8">
                <p className="text-gray-700 leading-relaxed">
                  {itinerary.summary}
                </p>
                {itinerary.highlights && (
                  <div className="flex flex-wrap gap-2 mt-4">
                    {itinerary.highlights.map((h: string, i: number) => (
                      <span
                        key={i}
                        className="px-3 py-1 bg-gray-50 text-gray-600 rounded-full text-sm"
                      >
                        {h}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Days */}
            <div className="space-y-8">
              {(itinerary.days || []).map((day: any) => (
                <div key={day.day_number} className="card">
                  <div className="flex items-center justify-between mb-6">
                    <div>
                      <h2 className="text-xl font-semibold text-gray-900">
                        Day {day.day_number}
                        {day.title ? ` — ${day.title}` : ""}
                      </h2>
                      <p className="text-sm text-gray-400">{day.date}</p>
                    </div>
                  </div>

                  {/* Activities */}
                  {day.activities?.length > 0 && (
                    <div className="mb-6">
                      <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wide mb-3">
                        Activities
                      </h3>
                      <div className="space-y-3">
                        {day.activities.map((act: any, i: number) => (
                          <div
                            key={i}
                            className="flex items-start gap-4 p-3 rounded-lg bg-gray-50"
                          >
                            <span className="text-sm text-gray-400 font-mono mt-0.5 w-14 flex-shrink-0">
                              {act.time}
                            </span>
                            <div className="flex-1">
                              <p className="font-medium text-gray-900">
                                {act.name}
                              </p>
                              <p className="text-sm text-gray-500">
                                {act.description}
                              </p>
                              {act.location && (
                                <p className="text-xs text-gray-400 mt-1">
                                  {act.location}
                                </p>
                              )}
                            </div>
                            {act.estimated_cost && (
                              <span className="text-sm text-gray-400">
                                {act.estimated_cost}
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Meals */}
                  {day.meals?.length > 0 && (
                    <div>
                      <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wide mb-3">
                        Dining
                      </h3>
                      <div className="space-y-3">
                        {day.meals.map((meal: any, i: number) => (
                          <div
                            key={i}
                            className="flex items-start gap-4 p-3 rounded-lg border border-gray-100"
                          >
                            <span className="text-sm text-gray-400 font-mono mt-0.5 w-14 flex-shrink-0">
                              {meal.time}
                            </span>
                            <div className="flex-1">
                              <p className="font-medium text-gray-900">
                                {meal.restaurant || meal.name}
                              </p>
                              {meal.cuisine && (
                                <p className="text-sm text-gray-500">
                                  {meal.cuisine}
                                </p>
                              )}
                              {meal.location && (
                                <p className="text-xs text-gray-400 mt-1">
                                  {meal.location}
                                </p>
                              )}
                            </div>
                            <div className="flex items-center gap-3">
                              {meal.estimated_cost && (
                                <span className="text-sm text-gray-400">
                                  {meal.estimated_cost}
                                </span>
                              )}
                              {meal.bookable && meal.phone && (
                                <button
                                  onClick={() => handleBook(meal, day.date)}
                                  disabled={bookingLoading !== null}
                                  className="px-3 py-1.5 bg-gray-900 text-white text-xs rounded-lg
                                           hover:bg-gray-800 transition-colors disabled:opacity-50"
                                >
                                  {bookingLoading ===
                                  `${meal.restaurant || meal.name}-${day.date}`
                                    ? "Booking..."
                                    : "Book"}
                                </button>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {day.notes && (
                    <p className="text-sm text-gray-400 mt-4 italic">
                      {day.notes}
                    </p>
                  )}
                </div>
              ))}
            </div>

            {/* Tips */}
            {(itinerary.travel_tips || itinerary.packing_tips) && (
              <div className="grid md:grid-cols-2 gap-6 mt-8">
                {itinerary.travel_tips && (
                  <div className="card">
                    <h3 className="font-semibold text-gray-900 mb-3">
                      Travel Tips
                    </h3>
                    <ul className="space-y-2">
                      {itinerary.travel_tips.map((tip: string, i: number) => (
                        <li key={i} className="text-sm text-gray-600 flex gap-2">
                          <span className="text-gray-300">&#8226;</span>
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {itinerary.packing_tips && (
                  <div className="card">
                    <h3 className="font-semibold text-gray-900 mb-3">
                      Packing Tips
                    </h3>
                    <ul className="space-y-2">
                      {itinerary.packing_tips.map((tip: string, i: number) => (
                        <li key={i} className="text-sm text-gray-600 flex gap-2">
                          <span className="text-gray-300">&#8226;</span>
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
