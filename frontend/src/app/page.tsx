"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Navbar from "@/components/Navbar";

export default function Home() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("heyatlas_token");
    setIsLoggedIn(!!token);
  }, []);

  return (
    <div className="min-h-screen bg-white">
      <Navbar />

      {/* Hero Section */}
      <section className="max-w-6xl mx-auto px-6 pt-20 pb-32">
        <div className="text-center max-w-3xl mx-auto">
          <div className="inline-flex items-center px-4 py-2 bg-gray-50 rounded-full text-sm text-gray-600 mb-8">
            <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
            AI-Powered Travel Planning
          </div>

          <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 leading-tight mb-6">
            Your personal travel
            <br />
            <span className="text-gray-400">concierge</span>
          </h1>

          <p className="text-xl text-gray-500 mb-10 max-w-2xl mx-auto leading-relaxed">
            Tell us where you want to go. Our AI creates your perfect itinerary,
            then calls restaurants and venues to book everything for you.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <button
              onClick={() => router.push(isLoggedIn ? "/plan" : "/auth")}
              className="btn-primary text-lg px-8 py-4"
            >
              Plan Your Trip
            </button>
            <button
              onClick={() => {
                document.getElementById("how-it-works")?.scrollIntoView({ behavior: "smooth" });
              }}
              className="btn-secondary text-lg px-8 py-4"
            >
              How It Works
            </button>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-gray-50 py-24">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-4">
            Three steps to your perfect trip
          </h2>
          <p className="text-gray-500 text-center mb-16 max-w-xl mx-auto">
            No more hours of research. No more calling venues. We handle everything.
          </p>

          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                step: "01",
                title: "Tell us your plans",
                description:
                  "Share your destination, dates, and preferences. Like food? Culture? Adventure? We tailor everything to you.",
              },
              {
                step: "02",
                title: "AI builds your itinerary",
                description:
                  "Our AI creates a day-by-day plan with activities, restaurants, and experiences matched to your interests.",
              },
              {
                step: "03",
                title: "We book for you",
                description:
                  "Our AI agent calls restaurants and venues to make real reservations. You just show up and enjoy.",
              },
            ].map((item) => (
              <div key={item.step} className="card">
                <span className="text-4xl font-bold text-gray-200 block mb-4">
                  {item.step}
                </span>
                <h3 className="text-xl font-semibold text-gray-900 mb-3">
                  {item.title}
                </h3>
                <p className="text-gray-500 leading-relaxed">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24">
        <div className="max-w-6xl mx-auto px-6">
          <div className="grid md:grid-cols-2 gap-16 items-center">
            <div>
              <h2 className="text-3xl font-bold text-gray-900 mb-6">
                AI that actually calls and books
              </h2>
              <p className="text-gray-500 mb-8 text-lg leading-relaxed">
                Most travel apps stop at recommendations. HeyAtlas goes further
                &mdash; our AI agent picks up the phone, calls the restaurant,
                and books a table for you. Real reservations, zero effort.
              </p>
              <div className="space-y-4">
                {[
                  "Personalized day-by-day itineraries",
                  "Real phone calls to book venues",
                  "Call recordings and confirmations",
                  "Dietary and accessibility aware",
                ].map((feature) => (
                  <div key={feature} className="flex items-center gap-3">
                    <div className="w-5 h-5 rounded-full bg-gray-900 flex items-center justify-center flex-shrink-0">
                      <svg
                        className="w-3 h-3 text-white"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={3}
                          d="M5 13l4 4L19 7"
                        />
                      </svg>
                    </div>
                    <span className="text-gray-700">{feature}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="bg-gray-50 rounded-2xl p-8 border border-gray-100">
              <div className="space-y-4">
                <div className="flex items-center gap-3 text-sm text-gray-400">
                  <div className="w-2 h-2 bg-green-400 rounded-full"></div>
                  Live booking in progress
                </div>
                <div className="bg-white rounded-lg p-4 border border-gray-100">
                  <p className="text-sm text-gray-500 mb-1">Calling</p>
                  <p className="font-medium text-gray-900">
                    Le Petit Bistro, Paris
                  </p>
                  <p className="text-sm text-gray-400 mt-1">
                    +33 1 42 86 87 88
                  </p>
                </div>
                <div className="bg-white rounded-lg p-4 border border-gray-100">
                  <p className="text-sm text-gray-500 mb-1">Reservation</p>
                  <p className="text-gray-700">2 guests, June 16 at 7:30 PM</p>
                </div>
                <div className="bg-green-50 rounded-lg p-4 border border-green-100">
                  <p className="text-sm text-green-600 font-medium">
                    Confirmed
                  </p>
                  <p className="text-sm text-green-500 mt-1">
                    Confirmation #RES-2847
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-gray-900 py-20">
        <div className="max-w-3xl mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to plan your next trip?
          </h2>
          <p className="text-gray-400 mb-8 text-lg">
            Join HeyAtlas and let AI handle the planning and booking.
          </p>
          <button
            onClick={() => router.push(isLoggedIn ? "/plan" : "/auth")}
            className="bg-white text-gray-900 px-8 py-4 rounded-lg font-medium text-lg
                       hover:bg-gray-100 transition-colors duration-200"
          >
            Get Started Free
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-100 py-8">
        <div className="max-w-6xl mx-auto px-6 flex justify-between items-center text-sm text-gray-400">
          <span>HeyAtlas</span>
          <span>AI Travel Concierge</span>
        </div>
      </footer>
    </div>
  );
}
