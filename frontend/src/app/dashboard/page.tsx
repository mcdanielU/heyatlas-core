"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { listTrips } from "@/lib/api";
import Navbar from "@/components/Navbar";

const STATUS_CONFIG: Record<string, { label: string; dot: string; pill: string }> = {
  confirmed:  { label: "Confirmed",  dot: "bg-green-400",  pill: "bg-green-500/15 text-green-400 border-green-500/20" },
  booking:    { label: "Booking",    dot: "bg-blue-400",   pill: "bg-blue-500/15 text-blue-300 border-blue-500/20" },
  planning:   { label: "Planning",   dot: "bg-amber-400",  pill: "bg-amber-500/15 text-amber-300 border-amber-500/20" },
  completed:  { label: "Completed",  dot: "bg-white/30",   pill: "bg-white/10 text-white/50 border-white/10" },
  cancelled:  { label: "Cancelled",  dot: "bg-red-400",    pill: "bg-red-500/15 text-red-400 border-red-500/20" },
};

const CITY_IMAGES: Record<string, string> = {
  paris:       "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=900&q=85",
  tokyo:       "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=900&q=85",
  "new york":  "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=900&q=85",
  nyc:         "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=900&q=85",
  venice:      "https://images.unsplash.com/photo-1523906834658-6e24ef2386f9?w=900&q=85",
  barcelona:   "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?w=900&q=85",
  bali:        "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=900&q=85",
  london:      "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=900&q=85",
  rome:        "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=900&q=85",
  dubai:       "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=900&q=85",
  amsterdam:   "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=900&q=85",
  santorini:   "https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?w=900&q=85",
  istanbul:    "https://images.unsplash.com/photo-1527838832700-5059252407fa?w=900&q=85",
  bangkok:     "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=900&q=85",
  singapore:   "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=900&q=85",
  sydney:      "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=900&q=85",
  lisbon:      "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=900&q=85",
  prague:      "https://images.unsplash.com/photo-1516550893923-42d28e5677af?w=900&q=85",
  kyoto:       "https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=900&q=85",
  maldives:    "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=900&q=85",
  hawaii:      "https://images.unsplash.com/photo-1542259009477-d625272157b7?w=900&q=85",
  miami:       "https://images.unsplash.com/photo-1506458083443-5ef7b0f05895?w=900&q=85",
  "los angeles": "https://images.unsplash.com/photo-1534190760961-74e8c1c5c3da?w=900&q=85",
  chicago:     "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=900&q=85",
  toronto:     "https://images.unsplash.com/photo-1517090504586-fde19ea6066f?w=900&q=85",
  vancouver:   "https://images.unsplash.com/photo-1559511260-66a654ae982a?w=900&q=85",
};

const FALLBACK_IMAGES = [
  "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=900&q=85",
  "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=900&q=85",
  "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=900&q=85",
  "https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=900&q=85",
];

function getTripImage(destination: string): string {
  const lower = destination.toLowerCase();
  for (const [key, url] of Object.entries(CITY_IMAGES)) {
    if (lower.includes(key)) return url;
  }
  const hash = destination.split("").reduce((a, c) => a + c.charCodeAt(0), 0);
  return FALLBACK_IMAGES[hash % FALLBACK_IMAGES.length];
}

function daysBetween(start: string, end: string) {
  return Math.round((new Date(end).getTime() - new Date(start).getTime()) / 86400000) + 1;
}

function formatDateRange(start: string, end: string) {
  const s = new Date(start);
  const e = new Date(end);
  const sMonth = s.toLocaleDateString("en-US", { month: "short" });
  const eMonth = e.toLocaleDateString("en-US", { month: "short" });
  const sDay = s.getDate();
  const eDay = e.getDate();
  const year = e.getFullYear();
  if (sMonth === eMonth) return `${sMonth} ${sDay}–${eDay}, ${year}`;
  return `${sMonth} ${sDay} – ${eMonth} ${eDay}, ${year}`;
}

function getDaysLabel(start: string): string {
  const now = new Date();
  const s = new Date(start);
  const diff = Math.round((s.getTime() - now.getTime()) / 86400000);
  if (diff > 0) return `in ${diff} day${diff === 1 ? "" : "s"}`;
  if (diff === 0) return "Today";
  return `${Math.abs(diff)} day${Math.abs(diff) === 1 ? "" : "s"} ago`;
}

function getGreeting(name: string) {
  const h = new Date().getHours();
  const greeting = h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
  return name ? `${greeting}, ${name}` : greeting;
}

type Tab = "all" | "upcoming" | "past";

export default function DashboardPage() {
  const router = useRouter();
  const [trips, setTrips] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [userName, setUserName] = useState("");
  const [tab, setTab] = useState<Tab>("all");
  const [navigatingId, setNavigatingId] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("heyatlas_token");
    if (!token) { router.push("/auth"); return; }
    const user = localStorage.getItem("heyatlas_user");
    const parsed = user ? JSON.parse(user) : null;
    setUserName(parsed?.name?.split(" ")[0] || "");
    listTrips(parsed?.id)
      .then(setTrips)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const now = new Date();
  const upcoming = trips.filter((t) => new Date(t.start_date) >= now);
  const past     = trips.filter((t) => new Date(t.start_date) < now);
  const totalDays = trips.reduce((a, t) => a + daysBetween(t.start_date, t.end_date), 0);

  const visible = tab === "upcoming" ? upcoming : tab === "past" ? past : trips;

  return (
    <div className="min-h-screen bg-[#fafaf9]">
      <Navbar />

      {/* ── Hero header ── */}
      <div className="bg-[#0f0f0e] px-6 pt-10 pb-8">
        <div className="max-w-5xl mx-auto">
          <div className="flex items-end justify-between gap-4 mb-8">
            <div>
              <p className="text-[#737370] text-sm mb-1">{getGreeting(userName)}</p>
              <h1 className="text-3xl font-bold text-white tracking-tight">
                {trips.length === 0 ? "No trips yet" : `${trips.length} trip${trips.length === 1 ? "" : "s"} planned`}
              </h1>
            </div>
            <button
              onClick={() => router.push("/plan")}
              className="flex-shrink-0 flex items-center gap-2 bg-white text-[#0f0f0e] text-sm font-semibold
                px-4 py-2.5 rounded-xl hover:bg-[#f0f0ee] transition-colors active:scale-[0.97]"
            >
              <span className="text-base leading-none">+</span>
              New Trip
            </button>
          </div>

          {/* Stats strip */}
          {!loading && trips.length > 0 && (
            <div className="flex gap-6 flex-wrap">
              {[
                { n: trips.length,        l: "Trips planned" },
                { n: upcoming.length,     l: "Upcoming" },
                { n: totalDays,           l: "Days traveled" },
                { n: past.length,         l: "Completed" },
              ].map((s) => (
                <div key={s.l} className="border-l-2 border-white/10 pl-4 first:border-0 first:pl-0">
                  <p className="text-2xl font-bold text-white">{s.n}</p>
                  <p className="text-xs text-[#737370] mt-0.5">{s.l}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-6 pb-24">

        {/* ── Tabs ── */}
        {!loading && trips.length > 0 && (
          <div className="flex gap-1 pt-6 pb-4 border-b border-[#e8e8e5] mb-6">
            {(["all", "upcoming", "past"] as Tab[]).map((t) => (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all capitalize
                  ${tab === t
                    ? "bg-[#0f0f0e] text-white"
                    : "text-[#737370] hover:text-[#0f0f0e] hover:bg-[#e8e8e5]/60"
                  }`}
              >
                {t}
                {t === "upcoming" && upcoming.length > 0 && (
                  <span className={`ml-1.5 text-[10px] px-1.5 py-0.5 rounded-full
                    ${tab === "upcoming" ? "bg-white/20 text-white" : "bg-[#e8e8e5] text-[#737370]"}`}>
                    {upcoming.length}
                  </span>
                )}
              </button>
            ))}
          </div>
        )}

        {/* ── Skeleton loading ── */}
        {loading && (
          <div className="grid sm:grid-cols-2 gap-4 pt-6">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="rounded-2xl overflow-hidden animate-pulse">
                <div className="bg-[#e8e8e5] h-48" />
                <div className="bg-white border border-[#e8e8e5] p-4 space-y-2">
                  <div className="h-4 bg-[#e8e8e5] rounded w-2/3" />
                  <div className="h-3 bg-[#e8e8e5] rounded w-1/2" />
                </div>
              </div>
            ))}
          </div>
        )}

        {/* ── Empty state ── */}
        {!loading && trips.length === 0 && (
          <div className="mt-8 relative rounded-3xl overflow-hidden">
            <img
              src="https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1200&q=80"
              alt="Travel"
              className="w-full h-72 object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/30 to-transparent" />
            <div className="absolute inset-0 flex flex-col items-center justify-end pb-10 text-center px-6">
              <h2 className="text-2xl font-bold text-white mb-2">Your adventure awaits</h2>
              <p className="text-white/60 text-sm mb-6 max-w-xs">
                Plan your first trip and let AI handle the itinerary and bookings.
              </p>
              <button
                onClick={() => router.push("/plan")}
                className="bg-white text-[#0f0f0e] font-semibold text-sm px-6 py-3
                  rounded-xl hover:bg-[#f0f0ee] transition-colors active:scale-[0.97]"
              >
                Plan your first trip
              </button>
            </div>
          </div>
        )}

        {/* ── No results for tab ── */}
        {!loading && trips.length > 0 && visible.length === 0 && (
          <div className="text-center py-20 text-[#737370] text-sm">
            No {tab} trips yet.{" "}
            {tab === "upcoming" && (
              <button onClick={() => router.push("/plan")} className="text-[#0f0f0e] font-medium hover:underline">
                Plan one →
              </button>
            )}
          </div>
        )}

        {/* ── Trip cards grid ── */}
        {!loading && visible.length > 0 && (
          <div className="grid sm:grid-cols-2 gap-4">
            {visible.map((trip) => {
              const status = STATUS_CONFIG[trip.status] || STATUS_CONFIG.planning;
              const days   = daysBetween(trip.start_date, trip.end_date);
              const img    = getTripImage(trip.destination);
              const isUpcoming = new Date(trip.start_date) >= now;

              return (
                <button
                  key={trip.id}
                  onClick={() => { setNavigatingId(trip.id); router.push(`/trip/${trip.id}`); }}
                  className="group relative text-left rounded-2xl overflow-hidden border border-[#e8e8e5]
                    bg-white hover:shadow-[0_8px_32px_rgba(0,0,0,0.12)] hover:border-[#d4d4d0]
                    transition-all duration-200 active:scale-[0.98]"
                >
                  {/* Photo */}
                  <div className="relative overflow-hidden" style={{ height: 200 }}>
                    <img
                      src={img}
                      alt={trip.destination}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-black/10 to-transparent" />

                    {/* Click-to-navigate spinner overlay */}
                    {navigatingId === trip.id && (
                      <div className="absolute inset-0 bg-black/40 backdrop-blur-[2px] flex items-center justify-center z-20
                        animate-in fade-in duration-150">
                        <div className="w-10 h-10 rounded-full border-[3px] border-white/30 border-t-white animate-spin" />
                      </div>
                    )}

                    {/* Status badge — top right */}
                    <div className={`absolute top-3 right-3 flex items-center gap-1.5 border
                      backdrop-blur-sm px-2.5 py-1 rounded-full text-[11px] font-medium ${status.pill}`}>
                      <span className={`w-1.5 h-1.5 rounded-full ${status.dot}`} />
                      {status.label}
                    </div>

                    {/* Days countdown — top left */}
                    {isUpcoming && (
                      <div className="absolute top-3 left-3 bg-black/40 backdrop-blur-sm
                        text-white text-[11px] font-medium px-2.5 py-1 rounded-full border border-white/10">
                        {getDaysLabel(trip.start_date)}
                      </div>
                    )}

                    {/* Destination name over photo */}
                    <div className="absolute bottom-0 left-0 right-0 p-4">
                      <h2 className="text-xl font-bold text-white tracking-tight leading-tight">
                        {trip.destination}
                      </h2>
                      <p className="text-white/60 text-xs mt-0.5">
                        {formatDateRange(trip.start_date, trip.end_date)}
                      </p>
                    </div>
                  </div>

                  {/* Card footer */}
                  <div className="flex items-center justify-between px-4 py-3 bg-white">
                    <div className="flex items-center gap-4 text-xs text-[#737370]">
                      <span className="flex items-center gap-1">
                        <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8}
                            d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                        {days} {days === 1 ? "day" : "days"}
                      </span>
                      <span className="flex items-center gap-1">
                        <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8}
                            d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
                        </svg>
                        {trip.num_travelers} {trip.num_travelers === 1 ? "traveler" : "travelers"}
                      </span>
                    </div>
                    <span className="text-[#b0b0ac] group-hover:text-[#0f0f0e] transition-colors text-sm font-medium">
                      View →
                    </span>
                  </div>
                </button>
              );
            })}

            {/* New trip card */}
            <button
              onClick={() => router.push("/plan")}
              className="group text-left rounded-2xl border-2 border-dashed border-[#e8e8e5]
                hover:border-[#0f0f0e] transition-all duration-200 active:scale-[0.98]
                flex flex-col items-center justify-center py-16 gap-3"
            >
              <div className="w-12 h-12 rounded-2xl border-2 border-dashed border-[#d4d4d0]
                group-hover:border-[#0f0f0e] flex items-center justify-center transition-colors">
                <svg className="w-5 h-5 text-[#b0b0ac] group-hover:text-[#0f0f0e] transition-colors"
                  fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              </div>
              <div className="text-center">
                <p className="text-sm font-semibold text-[#737370] group-hover:text-[#0f0f0e] transition-colors">
                  Plan a new trip
                </p>
                <p className="text-xs text-[#b0b0ac] mt-0.5">AI builds your itinerary</p>
              </div>
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
