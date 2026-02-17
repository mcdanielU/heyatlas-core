"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Navbar from "@/components/Navbar";

const POSTCARDS = [
  {
    img: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=480&q=85",
    city: "Paris", country: "France", rotate: "-rotate-3",
  },
  {
    img: "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=480&q=85",
    city: "Tokyo", country: "Japan", rotate: "rotate-2",
  },
  {
    img: "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=480&q=85",
    city: "Amalfi", country: "Italy", rotate: "-rotate-1",
  },
];

const DESTINATIONS = [
  { img: "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=600&q=80", city: "Paris", tag: "Most booked" },
  { img: "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=600&q=80", city: "Tokyo", tag: "Trending" },
  { img: "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=600&q=80", city: "New York", tag: "Popular" },
  { img: "https://images.unsplash.com/photo-1523906834658-6e24ef2386f9?w=600&q=80", city: "Venice", tag: "Romantic" },
  { img: "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?w=600&q=80", city: "Barcelona", tag: "Foodie" },
  { img: "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600&q=80", city: "Bali", tag: "Escape" },
];

const TESTIMONIALS = [
  {
    avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=80&q=80",
    name: "Sarah K.", location: "New York",
    quote: "I planned a 10-day Italy trip, clicked Book on 6 restaurants, and got all 6 confirmation numbers within 20 minutes. This is magic.",
  },
  {
    avatar: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=80&q=80",
    name: "Marcus T.", location: "Toronto",
    quote: "Used it for a Tokyo trip. The AI knew about every neighborhood, suggested amazing hidden ramen spots and booked them too.",
  },
  {
    avatar: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=80&q=80",
    name: "Priya M.", location: "San Francisco",
    quote: "As someone who dreads making phone calls, this is a game changer. My Paris anniversary dinner was flawlessly booked.",
  },
];

export default function Home() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    setIsLoggedIn(!!localStorage.getItem("heyatlas_token"));
  }, []);

  const cta = () => router.push(isLoggedIn ? "/plan" : "/auth?signup=true");

  return (
    <div className="min-h-screen bg-[#fafaf9]">
      <Navbar />

      {/* ── Hero ── */}
      <section className="max-w-6xl mx-auto px-6 pt-16 pb-12">
        <div className="grid lg:grid-cols-2 gap-12 items-center">

          {/* Left — copy */}
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-white border border-[#e8e8e5]
              rounded-full text-xs text-[#737370] mb-8 shadow-sm">
              <span className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse" />
              AI-powered travel concierge
            </div>

            <h1 className="text-5xl sm:text-6xl font-bold text-[#0f0f0e] leading-[1.06] tracking-tight mb-5">
              Plan your trip.
              <br />
              <span className="text-[#b0b0ac]">We make the calls.</span>
            </h1>

            <p className="text-lg text-[#737370] mb-8 leading-relaxed max-w-md">
              Tell us your destination and preferences. Our AI builds your
              itinerary, then actually calls restaurants and venues to book
              everything — confirmation numbers included.
            </p>

            <div className="flex flex-wrap gap-3 mb-10">
              <button onClick={cta} className="btn-primary px-7 py-3 text-[15px] rounded-2xl">
                Start planning free
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
                </svg>
              </button>
              <button
                onClick={() => document.getElementById("how-it-works")?.scrollIntoView({ behavior: "smooth" })}
                className="btn-secondary px-7 py-3 text-[15px] rounded-2xl"
              >
                See how it works
              </button>
            </div>

            {/* Trust bar */}
            <div className="flex items-center gap-6 text-sm text-[#737370]">
              {[
                { n: "2,400+", l: "trips planned" },
                { n: "96%", l: "booking success" },
                { n: "4 hrs", l: "avg. saved" },
              ].map((s) => (
                <div key={s.l}>
                  <span className="font-semibold text-[#0f0f0e]">{s.n}</span>
                  <span className="text-[#b0b0ac] ml-1.5">{s.l}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Right — postcard stack */}
          <div className="relative h-[420px] hidden lg:block">
            {POSTCARDS.map((p, i) => (
              <div
                key={p.city}
                className={`absolute bg-white rounded-2xl shadow-[0_8px_32px_rgba(0,0,0,0.12)]
                  overflow-hidden transform transition-transform hover:scale-105 hover:z-10
                  ${p.rotate}`}
                style={{
                  width: 240,
                  top: i === 0 ? 40 : i === 1 ? 20 : 80,
                  left: i === 0 ? 20 : i === 1 ? 160 : 90,
                  zIndex: i === 2 ? 3 : i === 1 ? 2 : 1,
                }}
              >
                <img
                  src={p.img}
                  alt={p.city}
                  className="w-full object-cover"
                  style={{ height: 180 }}
                />
                <div className="px-4 py-3">
                  <p className="text-sm font-semibold text-[#0f0f0e]">{p.city}</p>
                  <p className="text-xs text-[#737370]">{p.country}</p>
                </div>
              </div>
            ))}

            {/* Confirmation bubble */}
            <div className="absolute bottom-6 right-0 bg-white border border-green-100 rounded-2xl
              px-4 py-3 shadow-lg z-10 max-w-[200px]">
              <div className="flex items-center gap-2 mb-1">
                <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                  </svg>
                </div>
                <p className="text-xs font-semibold text-green-700">Booking confirmed!</p>
              </div>
              <p className="text-xs text-[#737370]">Le Petit Bistro · Paris</p>
              <p className="text-xs font-mono text-green-600 mt-0.5">#RES-2847</p>
            </div>
          </div>
        </div>
      </section>

      {/* ── Destination strip ── */}
      <section className="border-t border-[#e8e8e5] py-16 overflow-hidden">
        <div className="max-w-6xl mx-auto px-6">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-xl font-bold text-[#0f0f0e] tracking-tight">Popular destinations</h2>
            <button onClick={cta} className="text-sm text-[#737370] hover:text-[#0f0f0e] transition-colors">
              Plan any city →
            </button>
          </div>
          <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-hide" style={{ scrollbarWidth: "none" }}>
            {DESTINATIONS.map((d) => (
              <button
                key={d.city}
                onClick={cta}
                className="flex-shrink-0 group relative overflow-hidden rounded-2xl bg-white border
                  border-[#e8e8e5] hover:border-[#d4d4d0] transition-all hover:shadow-[0_4px_20px_rgba(0,0,0,0.1)]
                  active:scale-[0.97]"
                style={{ width: 160 }}
              >
                <div className="relative overflow-hidden" style={{ height: 140 }}>
                  <img
                    src={d.img}
                    alt={d.city}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent" />
                  <span className="absolute top-2.5 right-2.5 bg-white/90 backdrop-blur-sm text-[10px]
                    font-medium text-[#737370] px-2 py-0.5 rounded-full">
                    {d.tag}
                  </span>
                </div>
                <div className="px-3.5 py-3">
                  <p className="text-sm font-semibold text-[#0f0f0e]">{d.city}</p>
                </div>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* ── How it works ── */}
      <section id="how-it-works" className="border-t border-[#e8e8e5] py-24">
        <div className="max-w-6xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-[#0f0f0e] tracking-tight mb-3">
              Three steps to your perfect trip
            </h2>
            <p className="text-[#737370] max-w-md mx-auto">
              No more hours of research or waiting on hold. We handle everything.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                num: "01",
                title: "Tell us your plans",
                body: "Share your destination, dates, and what you love — food, culture, adventure. We tailor everything to you.",
                img: "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=600&q=80",
              },
              {
                num: "02",
                title: "AI builds your itinerary",
                body: "A day-by-day plan with hand-picked activities, restaurants, and experiences matched to your interests.",
                img: "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=600&q=80",
              },
              {
                num: "03",
                title: "We book for you",
                body: "Our AI calls restaurants and venues to make real reservations. You just show up and enjoy.",
                img: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&q=80",
              },
            ].map((s) => (
              <div key={s.num} className="card group hover:shadow-[0_4px_20px_rgba(0,0,0,0.08)] transition-all overflow-hidden p-0">
                <div className="overflow-hidden h-48">
                  <img
                    src={s.img}
                    alt={s.title}
                    className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                  />
                </div>
                <div className="p-6">
                  <span className="text-3xl font-bold text-[#e8e8e5] block mb-3">{s.num}</span>
                  <h3 className="text-base font-semibold text-[#0f0f0e] mb-2">{s.title}</h3>
                  <p className="text-sm text-[#737370] leading-relaxed">{s.body}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Testimonials ── */}
      <section className="border-t border-[#e8e8e5] bg-[#0f0f0e] py-24">
        <div className="max-w-6xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-white tracking-tight mb-3">
              Travelers love HeyAtlas
            </h2>
            <p className="text-[#737370]">Real stories from real trips</p>
          </div>

          <div className="grid md:grid-cols-3 gap-5">
            {TESTIMONIALS.map((t) => (
              <div
                key={t.name}
                className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:bg-white/8 transition-colors"
              >
                <div className="flex items-center gap-3 mb-4">
                  <img
                    src={t.avatar}
                    alt={t.name}
                    className="w-10 h-10 rounded-full object-cover border-2 border-white/20"
                  />
                  <div>
                    <p className="text-sm font-semibold text-white">{t.name}</p>
                    <p className="text-xs text-[#737370]">{t.location}</p>
                  </div>
                  <div className="ml-auto flex gap-0.5">
                    {[...Array(5)].map((_, i) => (
                      <svg key={i} className="w-3.5 h-3.5 text-amber-400" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                    ))}
                  </div>
                </div>
                <p className="text-sm text-white/70 leading-relaxed">"{t.quote}"</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Final CTA ── */}
      <section className="border-t border-[#e8e8e5] py-24 relative overflow-hidden">
        <div
          className="absolute inset-0 bg-cover bg-center opacity-15"
          style={{ backgroundImage: "url(https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1600&q=80)" }}
        />
        <div className="relative max-w-2xl mx-auto px-6 text-center">
          <h2 className="text-4xl sm:text-5xl font-bold text-[#0f0f0e] tracking-tight mb-4">
            Your next adventure<br />starts here.
          </h2>
          <p className="text-[#737370] mb-8 text-lg">
            Free to start. AI plans. We book. You explore.
          </p>
          <button
            onClick={cta}
            className="btn-primary px-10 py-4 rounded-2xl text-base"
          >
            Plan your trip now
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
            </svg>
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#e8e8e5] py-6">
        <div className="max-w-6xl mx-auto px-6 flex justify-between items-center text-xs text-[#b0b0ac]">
          <div className="flex items-center gap-2">
            <div className="w-5 h-5 bg-[#0f0f0e] rounded-md flex items-center justify-center">
              <svg className="w-3 h-3 text-white" fill="currentColor" viewBox="0 0 24 24">
                <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
              </svg>
            </div>
            <span className="font-medium text-[#737370]">HeyAtlas</span>
          </div>
          <span>AI Travel Concierge · US &amp; Canada · 2026</span>
        </div>
      </footer>
    </div>
  );
}
