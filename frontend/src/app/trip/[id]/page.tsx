"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { getTrip, createBooking, deleteTrip } from "@/lib/api";
import Navbar from "@/components/Navbar";
import BookingPanel, { BookingRecord } from "@/components/BookingPanel";

/* ── city → photo lookup (same as dashboard) ── */
const CITY_IMAGES: Record<string, string> = {
  paris:         "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=1200&q=85",
  tokyo:         "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200&q=85",
  "new york":    "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200&q=85",
  nyc:           "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200&q=85",
  venice:        "https://images.unsplash.com/photo-1523906834658-6e24ef2386f9?w=1200&q=85",
  barcelona:     "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?w=1200&q=85",
  bali:          "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&q=85",
  london:        "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200&q=85",
  rome:          "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=85",
  dubai:         "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=1200&q=85",
  amsterdam:     "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=1200&q=85",
  santorini:     "https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?w=1200&q=85",
  istanbul:      "https://images.unsplash.com/photo-1527838832700-5059252407fa?w=1200&q=85",
  bangkok:       "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=1200&q=85",
  singapore:     "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=1200&q=85",
  sydney:        "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=1200&q=85",
  lisbon:        "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=1200&q=85",
  prague:        "https://images.unsplash.com/photo-1516550893923-42d28e5677af?w=1200&q=85",
  kyoto:         "https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=1200&q=85",
  maldives:      "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=1200&q=85",
  hawaii:        "https://images.unsplash.com/photo-1542259009477-d625272157b7?w=1200&q=85",
  miami:         "https://images.unsplash.com/photo-1506458083443-5ef7b0f05895?w=1200&q=85",
  "los angeles": "https://images.unsplash.com/photo-1534190760961-74e8c1c5c3da?w=1200&q=85",
  chicago:       "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=1200&q=85",
  toronto:       "https://images.unsplash.com/photo-1517090504586-fde19ea6066f?w=1200&q=85",
  vancouver:     "https://images.unsplash.com/photo-1559511260-66a654ae982a?w=1200&q=85",
  seattle:       "https://images.unsplash.com/photo-1574482620811-1aa16ffe3c82?w=1200&q=85",
  berlin:        "https://images.unsplash.com/photo-1552833646-c1f9c6f0d6d9?w=1200&q=85",
  madrid:        "https://images.unsplash.com/photo-1570202999850-aa8f4202aaf2?w=1200&q=85",
  "san francisco": "https://images.unsplash.com/photo-1484589065579-248aad0d8b13?w=1200&q=85",
  "san fran":    "https://images.unsplash.com/photo-1484589065579-248aad0d8b13?w=1200&q=85",
  sf:            "https://images.unsplash.com/photo-1484589065579-248aad0d8b13?w=1200&q=85",
  boston:        "https://images.unsplash.com/photo-1571388208497-71bedc66e932?w=1200&q=85",
  denver:        "https://images.unsplash.com/photo-1564395579844-58ba2f57a1f3?w=1200&q=85",
  austin:        "https://images.unsplash.com/photo-1575362270441-9c55ef8a0c0c?w=1200&q=85",
  vegas:         "https://images.unsplash.com/photo-1530003387789-4be1d1dc4fc9?w=1200&q=85",
  "las vegas":   "https://images.unsplash.com/photo-1530003387789-4be1d1dc4fc9?w=1200&q=85",
  dubai:         "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=1200&q=85",
  taipei:        "https://images.unsplash.com/photo-1588571507819-d3e71c5e5b8d?w=1200&q=85",
  hong:          "https://images.unsplash.com/photo-1517457373614-b7152f80f0c8?w=1200&q=85",
  seoul:         "https://images.unsplash.com/photo-1551632786-de41ec8ec385?w=1200&q=85",
  mexico:        "https://images.unsplash.com/photo-1552707881-20b2c9c81c89?w=1200&q=85",
  cancun:        "https://images.unsplash.com/photo-1552707881-20b2c9c81c89?w=1200&q=85",
  costa:         "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=85",
};
const FALLBACK_IMAGES = [
  "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1200&q=85",
  "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=1200&q=85",
  "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1200&q=85",
];
function getTripImage(destination: string): string {
  const lower = (destination || "").toLowerCase();
  for (const [key, url] of Object.entries(CITY_IMAGES)) {
    if (lower.includes(key)) return url;
  }
  // Fallback: Use a random generic travel image instead of dynamic query
  // (Dynamic Unsplash queries sometimes fail for uncommon city names)
  const hash = destination.split("").reduce((a, c) => a + c.charCodeAt(0), 0);
  return FALLBACK_IMAGES[hash % FALLBACK_IMAGES.length];
}

const STATUS_PILL: Record<string, string> = {
  confirmed: "bg-green-500/20 text-green-300 border-green-500/30",
  booking:   "bg-blue-500/20 text-blue-300 border-blue-500/30",
  planning:  "bg-amber-500/20 text-amber-300 border-amber-500/30",
  completed: "bg-white/10 text-white/50 border-white/10",
  cancelled: "bg-red-500/20 text-red-300 border-red-500/30",
};

function formatDayDate(d: string) {
  return new Date(d).toLocaleDateString("en-US", {
    weekday: "long", month: "long", day: "numeric",
  });
}
function formatShortDate(d: string) {
  return new Date(d).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
}

/* ── Spinner component ── */
function Spinner({ size = 5 }: { size?: number }) {
  return (
    <svg
      className={`animate-spin w-${size} h-${size}`}
      fill="none" viewBox="0 0 24 24"
    >
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
    </svg>
  );
}

export default function TripDetailPage() {
  const params = useParams();
  const router = useRouter();
  const tripId = params.id as string;

  const [trip, setTrip] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bookingInProgress, setBookingInProgress] = useState<string | null>(null);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const [activeBookings, setActiveBookings] = useState<Record<string, BookingRecord>>({});
  const [openPanel, setOpenPanel] = useState<BookingRecord | null>(null);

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
    const interval = setInterval(fetchTrip, 5000);
    return () => clearInterval(interval);
  }, [tripId]);

  const venueKey = (venueName: string, date: string) => `${venueName}__${date}`;

  const handleBook = async (venue: any, dayDate: string) => {
    const key = venueKey(venue.restaurant || venue.name, dayDate);
    setBookingInProgress(key);
    try {
      const data = await createBooking({
        trip_id: tripId,
        booking_type: venue.restaurant ? "restaurant" : "activity",
        venue_name: venue.restaurant || venue.name,
        venue_phone: venue.phone || "+10000000000",
        booking_date: dayDate,
        booking_time: venue.time,
        num_people: trip?.num_travelers || 2,
        notes: venue.cuisine ? `Cuisine: ${venue.cuisine}` : undefined,
      });
      const record: BookingRecord = {
        bookingId: data.booking_id,
        venueName: venue.restaurant || venue.name,
        venuePhone: venue.phone || "",
        date: dayDate,
        time: venue.time,
        numPeople: trip?.num_travelers || 2,
        status: "pending",
      };
      setActiveBookings((prev) => ({ ...prev, [key]: record }));
      setOpenPanel(record);
    } catch (err: any) {
      alert(`Booking failed: ${err.message}`);
    } finally {
      setBookingInProgress(null);
    }
  };

  const handlePanelUpdate = (bookingId: string, key: string, updates: Partial<BookingRecord>) => {
    setActiveBookings((prev) => {
      const updated = { ...prev[key], ...updates };
      if (openPanel?.bookingId === bookingId) setOpenPanel(updated);
      return { ...prev, [key]: updated };
    });
  };

  const handleDeleteTrip = async () => {
    setIsDeleting(true);
    try {
      await deleteTrip(tripId);
      router.push("/dashboard");
    } catch (err: any) {
      alert(`Failed to delete trip: ${err.message}`);
      setIsDeleting(false);
      setShowDeleteConfirm(false);
    }
  };

  /* ── Loading skeleton ── */
  if (loading) {
    return (
      <div className="min-h-screen bg-[#fafaf9]">
        <Navbar />
        <div className="h-72 bg-[#e8e8e5] animate-pulse" />
        <div className="max-w-3xl mx-auto px-6 pt-8 space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white border border-[#e8e8e5] rounded-2xl p-6 animate-pulse space-y-3">
              <div className="h-5 bg-[#e8e8e5] rounded w-1/3" />
              <div className="h-3 bg-[#e8e8e5] rounded w-1/4" />
              <div className="space-y-2 pt-2">
                <div className="h-3 bg-[#e8e8e5] rounded w-full" />
                <div className="h-3 bg-[#e8e8e5] rounded w-5/6" />
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  /* ── Error ── */
  if (error) {
    return (
      <div className="min-h-screen bg-[#fafaf9]">
        <Navbar />
        <div className="max-w-xl mx-auto px-6 pt-24 text-center">
          <div className="w-12 h-12 bg-red-50 border border-red-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
            <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <p className="text-[#0f0f0e] font-semibold mb-1">Something went wrong</p>
          <p className="text-sm text-[#737370] mb-6">{error}</p>
          <button onClick={() => router.push("/dashboard")} className="btn-primary">← Back to trips</button>
        </div>
      </div>
    );
  }

  const itinerary = trip?.itinerary;
  const isGenerating = trip?.status === "planning" && !itinerary;
  const heroImg = getTripImage(trip?.destination || "");
  const statusPill = STATUS_PILL[trip?.status] || STATUS_PILL.planning;

  return (
    <div className="min-h-screen bg-[#fafaf9]">
      <Navbar />

      {/* ── Hero ── */}
      <div className="relative h-72 overflow-hidden">
        <img src={heroImg} alt={trip?.destination} className="w-full h-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-black/10" />

        {/* Back button */}
        <button
          onClick={() => router.push("/dashboard")}
          className="absolute top-4 left-4 sm:left-6 flex items-center gap-1.5
            bg-white/10 hover:bg-white/20 backdrop-blur-sm border border-white/20
            text-white text-xs font-medium px-3 py-1.5 rounded-full transition-all"
        >
          <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          My Trips
        </button>

        {/* Delete button */}
        <button
          onClick={() => setShowDeleteConfirm(true)}
          className="absolute top-4 right-4 sm:right-6 flex items-center gap-1.5
            bg-red-500/20 hover:bg-red-500/30 backdrop-blur-sm border border-red-500/30
            text-red-200 text-xs font-medium px-3 py-1.5 rounded-full transition-all"
          title="Delete this trip"
        >
          <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>

        {/* Status badge */}
        <div className={`absolute bottom-6 right-4 sm:right-6 flex items-center gap-1.5 border
          backdrop-blur-sm px-3 py-1.5 rounded-full text-xs font-medium capitalize ${statusPill}`}>
          <span className="w-1.5 h-1.5 rounded-full bg-current opacity-70" />
          {trip?.status}
        </div>

        {/* Title block */}
        <div className="absolute bottom-0 left-0 right-0 px-4 sm:px-6 pb-6">
          <div className="max-w-3xl mx-auto">
            <h1 className="text-3xl sm:text-4xl font-bold text-white tracking-tight leading-tight mb-1">
              {trip?.destination}
            </h1>
            <p className="text-white/60 text-sm">
              {formatShortDate(trip?.start_date)} – {formatShortDate(trip?.end_date)}
              <span className="mx-2 text-white/30">·</span>
              {trip?.num_travelers} traveler{trip?.num_travelers > 1 ? "s" : ""}
            </p>
          </div>
        </div>
      </div>

      {/* ── Content ── */}
      <div className="max-w-3xl mx-auto px-4 sm:px-6 pt-8 pb-24">

        {/* Generating state */}
        {isGenerating && (
          <div className="card text-center py-20 mb-8">
            <div className="flex flex-col items-center gap-5">
              {/* Orbital spinner */}
              <div className="relative w-16 h-16">
                <div className="absolute inset-0 rounded-full border-2 border-[#e8e8e5]" />
                <div className="absolute inset-0 rounded-full border-2 border-[#0f0f0e] border-t-transparent animate-spin" />
                <div className="absolute inset-2 rounded-full border border-[#e8e8e5] border-t-transparent animate-spin"
                  style={{ animationDirection: "reverse", animationDuration: "0.7s" }} />
              </div>
              <div>
                <p className="text-base font-semibold text-[#0f0f0e] mb-1">Crafting your itinerary</p>
                <p className="text-sm text-[#737370] max-w-xs mx-auto leading-relaxed">
                  Our AI is building the perfect day-by-day plan. Usually takes 15–30 seconds.
                </p>
              </div>
              {/* Pulsing dots */}
              <div className="flex gap-1.5">
                {[0, 1, 2].map((i) => (
                  <span
                    key={i}
                    className="w-1.5 h-1.5 rounded-full bg-[#0f0f0e] animate-bounce"
                    style={{ animationDelay: `${i * 150}ms` }}
                  />
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Itinerary */}
        {itinerary && (
          <>
            {/* Summary */}
            {itinerary.summary && (
              <div className="card mb-6">
                <p className="text-[#0f0f0e] leading-relaxed italic text-[15px]">{itinerary.summary}</p>
                {itinerary.highlights && itinerary.highlights.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-4 pt-4 border-t border-[#e8e8e5]">
                    {itinerary.highlights.map((h: string, i: number) => (
                      <span key={i}
                        className="px-3 py-1 bg-[#fafaf9] border border-[#e8e8e5] text-[#737370] rounded-full text-xs font-medium">
                        ✦ {h}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Day cards */}
            <div className="space-y-5">
              {(itinerary.days || []).map((day: any) => (
                <div
                  key={day.day_number}
                  className="card overflow-hidden p-0 animate-fade-in-up"
                  style={{
                    animationDelay: `${(day.day_number - 1) * 150}ms`,
                    opacity: 0,
                    animation: `fadeInUp 0.6s ease-out forwards`
                  }}>

                  {/* Day header */}
                  <div className="flex items-center justify-between px-5 py-4 border-b border-[#e8e8e5]">
                    <div className="flex items-center gap-3">
                      <span className="w-9 h-9 rounded-xl bg-[#0f0f0e] text-white text-sm font-bold
                        flex items-center justify-center flex-shrink-0">
                        {day.day_number}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-[#0f0f0e] leading-tight">
                          {day.title || `Day ${day.day_number}`}
                        </p>
                        <p className="text-xs text-[#737370] mt-0.5">{formatDayDate(day.date)}</p>
                      </div>
                    </div>
                  </div>

                  <div className="px-5 py-4 space-y-5">

                    {/* Activities */}
                    {day.activities?.length > 0 && (
                      <div>
                        <p className="text-[10px] font-semibold text-[#b0b0ac] uppercase tracking-[0.1em] mb-3 flex items-center gap-2">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                              d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                          </svg>
                          Activities
                        </p>
                        <div className="space-y-2">
                          {day.activities.map((act: any, i: number) => (
                            <div key={i} className="flex gap-3 p-3 rounded-xl bg-[#fafaf9] border border-[#e8e8e5]
                              hover:border-[#d4d4d0] transition-colors">
                              {act.time && (
                                <span className="flex-shrink-0 text-[10px] font-semibold text-[#737370]
                                  bg-white border border-[#e8e8e5] px-2 py-1 rounded-lg h-fit mt-0.5 tabular-nums">
                                  {act.time}
                                </span>
                              )}
                              <div className="flex-1 min-w-0">
                                <p className="text-sm font-semibold text-[#0f0f0e]">{act.name}</p>
                                {act.description && (
                                  <p className="text-xs text-[#737370] mt-0.5 leading-relaxed">{act.description}</p>
                                )}
                                {act.location && (
                                  <p className="text-xs text-[#b0b0ac] mt-1 flex items-center gap-1">
                                    <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                                        d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                                    </svg>
                                    {act.location}
                                  </p>
                                )}
                              </div>
                              {act.estimated_cost && (
                                <span className="flex-shrink-0 text-xs font-medium text-[#737370] self-start mt-0.5">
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
                        <p className="text-[10px] font-semibold text-[#b0b0ac] uppercase tracking-[0.1em] mb-3 flex items-center gap-2">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                              d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
                          </svg>
                          Dining
                        </p>
                        <div className="space-y-2">
                          {day.meals.map((meal: any, i: number) => {
                            const key = venueKey(meal.restaurant || meal.name, day.date);
                            const booking = activeBookings[key];
                            const isBooked    = !!booking;
                            const isConfirmed = booking?.status === "confirmed" || booking?.status === "simulated";
                            const isCalling   = booking?.status === "calling";
                            const isPending   = booking?.status === "pending";

                            return (
                              <div
                                key={i}
                                className={`flex gap-3 p-3 rounded-xl border transition-all duration-300 ${
                                  isConfirmed
                                    ? "border-green-200 bg-green-50/60"
                                    : isCalling || isPending
                                    ? "border-blue-200 bg-blue-50/40"
                                    : "border-[#e8e8e5] bg-[#fafaf9] hover:border-[#d4d4d0]"
                                }`}
                              >
                                {meal.time && (
                                  <span className={`flex-shrink-0 text-[10px] font-semibold px-2 py-1 rounded-lg h-fit mt-0.5 tabular-nums border ${
                                    isConfirmed ? "bg-green-100 text-green-700 border-green-200"
                                    : isCalling || isPending ? "bg-blue-100 text-blue-700 border-blue-200"
                                    : "bg-white text-[#737370] border-[#e8e8e5]"
                                  }`}>
                                    {meal.time}
                                  </span>
                                )}
                                <div className="flex-1 min-w-0">
                                  <p className="text-sm font-semibold text-[#0f0f0e]">
                                    {meal.restaurant || meal.name}
                                  </p>
                                  {meal.cuisine && (
                                    <p className="text-xs text-[#737370] mt-0.5">{meal.cuisine}</p>
                                  )}
                                  {meal.location && (
                                    <p className="text-xs text-[#b0b0ac] mt-1 flex items-center gap-1">
                                      <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                                          d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                                      </svg>
                                      {meal.location}
                                    </p>
                                  )}
                                  {isConfirmed && booking?.confirmationNumber && (
                                    <p className="text-xs text-green-600 font-semibold mt-1 flex items-center gap-1">
                                      <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                                      </svg>
                                      Confirmed #{booking.confirmationNumber}
                                    </p>
                                  )}
                                </div>

                                <div className="flex flex-col items-end gap-2 flex-shrink-0">
                                  {meal.estimated_cost && (
                                    <span className="text-xs text-[#737370]">{meal.estimated_cost}</span>
                                  )}

                                  {meal.bookable && meal.phone && (
                                    <>
                                      {!isBooked && (
                                        <button
                                          onClick={() => handleBook(meal, day.date)}
                                          disabled={bookingInProgress !== null}
                                          className="flex items-center gap-1.5 px-3 py-1.5 bg-[#0f0f0e] text-white
                                            text-xs rounded-lg hover:bg-[#2d2d2b] transition-all
                                            disabled:opacity-40 font-medium active:scale-[0.96]"
                                        >
                                          {bookingInProgress === key ? (
                                            <><Spinner size={3} /> Booking…</>
                                          ) : (
                                            <>
                                              <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 24 24">
                                                <path d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1-9.4 0-17-7.6-17-17 0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1L6.6 10.8z" />
                                              </svg>
                                              Book
                                            </>
                                          )}
                                        </button>
                                      )}
                                      {(isPending || isCalling) && (
                                        <button
                                          onClick={() => setOpenPanel(booking)}
                                          className="flex items-center gap-1.5 px-3 py-1.5 bg-blue-50 text-blue-700
                                            text-xs rounded-lg border border-blue-200 font-medium
                                            hover:bg-blue-100 transition-colors"
                                        >
                                          <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-ping flex-shrink-0" />
                                          {isCalling ? "Calling…" : "Pending"}
                                        </button>
                                      )}
                                      {isConfirmed && (
                                        <button
                                          onClick={() => setOpenPanel(booking)}
                                          className="flex items-center gap-1.5 px-3 py-1.5 bg-green-50 text-green-700
                                            text-xs rounded-lg border border-green-200 font-medium
                                            hover:bg-green-100 transition-colors"
                                        >
                                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                                          </svg>
                                          Booked
                                        </button>
                                      )}
                                    </>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {day.notes && (
                      <p className="text-xs text-[#b0b0ac] italic border-t border-[#e8e8e5] pt-3 mt-1">
                        💡 {day.notes}
                      </p>
                    )}
                  </div>
                </div>
              ))}
            </div>

            {/* Tips */}
            {(itinerary.travel_tips || itinerary.packing_tips) && (
              <div className="grid md:grid-cols-2 gap-4 mt-6">
                {itinerary.travel_tips && (
                  <div className="card">
                    <h3 className="text-xs font-semibold text-[#737370] uppercase tracking-widest mb-4 flex items-center gap-2">
                      <span>💡</span> Travel Tips
                    </h3>
                    <ul className="space-y-2.5">
                      {itinerary.travel_tips.map((tip: string, i: number) => (
                        <li key={i} className="flex gap-2.5 text-sm text-[#737370] leading-relaxed">
                          <span className="text-[#b0b0ac] mt-0.5 flex-shrink-0">→</span>
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {itinerary.packing_tips && (
                  <div className="card">
                    <h3 className="text-xs font-semibold text-[#737370] uppercase tracking-widest mb-4 flex items-center gap-2">
                      <span>🎒</span> Packing Tips
                    </h3>
                    <ul className="space-y-2.5">
                      {itinerary.packing_tips.map((tip: string, i: number) => (
                        <li key={i} className="flex gap-2.5 text-sm text-[#737370] leading-relaxed">
                          <span className="text-[#b0b0ac] mt-0.5 flex-shrink-0">→</span>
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

      {/* Booking Panel */}
      <BookingPanel
        booking={openPanel}
        onClose={() => setOpenPanel(null)}
        onUpdate={(updates) => {
          if (!openPanel) return;
          const key = venueKey(openPanel.venueName, openPanel.date);
          handlePanelUpdate(openPanel.bookingId, key, updates);
        }}
      />

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <>
          {/* Backdrop */}
          <div
            onClick={() => !isDeleting && setShowDeleteConfirm(false)}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 transition-opacity"
          />

          {/* Modal */}
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            <div className="bg-white rounded-3xl shadow-2xl max-w-sm w-full overflow-hidden
              animate-scale-in"
              style={{
                animation: "scaleIn 0.3s ease-out"
              }}
            >
              {/* Icon */}
              <div className="flex justify-center pt-8">
                <div className="w-16 h-16 rounded-full bg-red-50 flex items-center justify-center">
                  <svg className="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                      d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </div>
              </div>

              {/* Content */}
              <div className="px-6 pt-5 pb-6 text-center">
                <h2 className="text-xl font-bold text-[#0f0f0e] mb-2">Delete {trip?.destination}?</h2>
                <p className="text-sm text-[#737370] mb-6 leading-relaxed">
                  This will permanently delete this trip and all its bookings. This action cannot be undone.
                </p>

                {/* Buttons */}
                <div className="space-y-2">
                  <button
                    onClick={handleDeleteTrip}
                    disabled={isDeleting}
                    className="w-full py-3 px-4 rounded-xl bg-red-600 text-white text-sm font-semibold
                      hover:bg-red-700 active:scale-95 transition-all
                      disabled:opacity-60 disabled:cursor-not-allowed disabled:active:scale-100"
                  >
                    {isDeleting ? "Deleting…" : "Delete trip"}
                  </button>
                  <button
                    onClick={() => setShowDeleteConfirm(false)}
                    disabled={isDeleting}
                    className="w-full py-3 px-4 rounded-xl bg-[#fafaf9] text-[#0f0f0e] text-sm font-medium
                      border border-[#e8e8e5] hover:bg-[#f5f5f2] transition-all
                      disabled:opacity-60 disabled:cursor-not-allowed"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Add scale-in animation */}
          <style>{`
            @keyframes scaleIn {
              from {
                opacity: 0;
                transform: scale(0.95);
              }
              to {
                opacity: 1;
                transform: scale(1);
              }
            }
          `}</style>
        </>
      )}
    </div>
  );
}
