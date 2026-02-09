"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { listTrips } from "@/lib/api";
import Navbar from "@/components/Navbar";

export default function DashboardPage() {
  const router = useRouter();
  const [trips, setTrips] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("heyatlas_token");
    if (!token) {
      router.push("/auth");
      return;
    }

    const user = localStorage.getItem("heyatlas_user");
    const userId = user ? JSON.parse(user).id : undefined;

    listTrips(userId)
      .then(setTrips)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const statusColor = (status: string) => {
    switch (status) {
      case "confirmed":
        return "bg-green-50 text-green-700";
      case "booking":
        return "bg-blue-50 text-blue-700";
      case "completed":
        return "bg-gray-100 text-gray-600";
      case "cancelled":
        return "bg-red-50 text-red-600";
      default:
        return "bg-yellow-50 text-yellow-700";
    }
  };

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <div className="max-w-4xl mx-auto px-6 pt-12 pb-20">
        <div className="flex items-center justify-between mb-10">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">My Trips</h1>
            <p className="text-gray-500 mt-1">
              View and manage your travel plans
            </p>
          </div>
          <button
            onClick={() => router.push("/plan")}
            className="btn-primary"
          >
            New Trip
          </button>
        </div>

        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="card animate-pulse">
                <div className="h-6 bg-gray-200 rounded w-48 mb-3"></div>
                <div className="h-4 bg-gray-100 rounded w-32"></div>
              </div>
            ))}
          </div>
        ) : trips.length === 0 ? (
          <div className="text-center py-20">
            <div className="text-6xl mb-4 text-gray-200">
              <svg className="w-16 h-16 mx-auto text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h2 className="text-xl font-semibold text-gray-900 mb-2">
              No trips yet
            </h2>
            <p className="text-gray-500 mb-6">
              Plan your first trip and let AI handle the rest.
            </p>
            <button
              onClick={() => router.push("/plan")}
              className="btn-primary"
            >
              Plan Your First Trip
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {trips.map((trip) => (
              <button
                key={trip.id}
                onClick={() => router.push(`/trip/${trip.id}`)}
                className="card w-full text-left hover:border-gray-200 transition-all"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-lg font-semibold text-gray-900">
                      {trip.destination}
                    </h2>
                    <p className="text-sm text-gray-500 mt-1">
                      {trip.start_date} to {trip.end_date} &middot;{" "}
                      {trip.num_travelers} traveler
                      {trip.num_travelers > 1 ? "s" : ""}
                    </p>
                  </div>
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-medium ${statusColor(
                      trip.status
                    )}`}
                  >
                    {trip.status}
                  </span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
