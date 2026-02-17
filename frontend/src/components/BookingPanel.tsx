"use client";

import { useEffect, useRef, useState } from "react";
import { getBooking } from "@/lib/api";

export type BookingRecord = {
  bookingId: string;
  venueName: string;
  venuePhone: string;
  date: string;
  time?: string;
  numPeople: number;
  status: string;
  confirmationNumber?: string;
  callId?: string;
  callRecordingUrl?: string;
};

type Props = {
  booking: BookingRecord | null;
  onClose: () => void;
  onUpdate: (updated: Partial<BookingRecord>) => void;
};

const STEPS = [
  { key: "pending", label: "Booking requested", sub: "We've queued your reservation" },
  { key: "calling", label: "AI agent calling", sub: "Connecting to the venue now..." },
  { key: "done", label: "Reservation complete", sub: "" },
];

const TERMINAL = ["confirmed", "failed", "cancelled", "simulated"];

function currentStep(status: string) {
  if (status === "pending") return 0;
  if (status === "calling") return 1;
  return 2;
}

export default function BookingPanel({ booking, onClose, onUpdate }: Props) {
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const [hangingUp, setHangingUp] = useState(false);

  const handleHangup = async () => {
    if (!booking?.bookingId) return;
    setHangingUp(true);
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/bookings/${booking.bookingId}/hangup`,
        { method: "POST" }
      );
      const data = await response.json();
      console.log("Hang-up response:", response.status, data);
      if (response.ok) {
        onUpdate({ status: data.status });
        // Force immediate poll for updated status
        setTimeout(async () => {
          const updated = await getBooking(booking.bookingId);
          onUpdate({
            status: updated.status,
            confirmationNumber: updated.confirmation_number,
          });
        }, 1000);
      } else {
        console.error("Hang-up failed:", data);
      }
    } catch (error) {
      console.error("Failed to hang up call:", error);
    } finally {
      setHangingUp(false);
    }
  };

  useEffect(() => {
    if (!booking) return;
    if (TERMINAL.includes(booking.status)) return;

    intervalRef.current = setInterval(async () => {
      try {
        const data = await getBooking(booking.bookingId);
        onUpdate({
          status: data.status,
          confirmationNumber: data.confirmation_number,
          callId: data.call_id,
          callRecordingUrl: data.call_recording_url,
        });
        if (TERMINAL.includes(data.status)) {
          clearInterval(intervalRef.current!);
        }
      } catch {}
    }, 3000);

    return () => clearInterval(intervalRef.current!);
  }, [booking?.bookingId, booking?.status]);

  const isVisible = !!booking;
  const step = booking ? currentStep(booking.status) : 0;
  const isConfirmed = booking?.status === "confirmed" || booking?.status === "simulated";
  const isFailed = booking?.status === "failed" || booking?.status === "cancelled";
  const isCalling = booking?.status === "calling";

  return (
    <>
      {/* Backdrop */}
      <div
        onClick={onClose}
        className={`fixed inset-0 bg-black/30 backdrop-blur-sm z-40 transition-opacity duration-300 ${
          isVisible ? "opacity-100" : "opacity-0 pointer-events-none"
        }`}
      />

      {/* Panel */}
      <div
        className={`fixed top-0 right-0 h-full w-full max-w-md bg-white z-50 shadow-2xl
          transform transition-transform duration-300 ease-out flex flex-col
          ${isVisible ? "translate-x-0" : "translate-x-full"}`}
      >
        {/* Header */}
        <div className="px-6 py-5 border-b border-gray-100 flex items-center justify-between">
          <div>
            <p className="text-xs text-gray-400 uppercase tracking-widest font-medium mb-1">
              Reservation
            </p>
            <h2 className="text-lg font-semibold text-gray-900 leading-tight">
              {booking?.venueName}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center
              hover:bg-gray-200 transition-colors text-gray-500"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Booking details */}
        <div className="px-6 py-4 bg-gray-50 border-b border-gray-100">
          <div className="flex gap-6 text-sm text-gray-600">
            <div>
              <p className="text-xs text-gray-400 mb-0.5">Date</p>
              <p className="font-medium text-gray-900">{booking?.date}</p>
            </div>
            {booking?.time && (
              <div>
                <p className="text-xs text-gray-400 mb-0.5">Time</p>
                <p className="font-medium text-gray-900">{booking?.time}</p>
              </div>
            )}
            <div>
              <p className="text-xs text-gray-400 mb-0.5">Guests</p>
              <p className="font-medium text-gray-900">{booking?.numPeople}</p>
            </div>
          </div>
        </div>

        {/* Status content */}
        <div className="flex-1 px-6 py-8 overflow-y-auto">
          {/* Status badge */}
          <div className="flex items-center gap-3 mb-8">
            <span
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium ${
                isConfirmed
                  ? "bg-green-50 text-green-700"
                  : isFailed
                  ? "bg-red-50 text-red-700"
                  : "bg-blue-50 text-blue-700"
              }`}
            >
              {isCalling && (
                <span className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-ping inline-block" />
              )}
              {isConfirmed ? "Confirmed" : isFailed ? "Failed" : booking?.status ?? "Pending"}
            </span>
          </div>

          {/* Timeline */}
          <div className="space-y-0">
            {STEPS.map((s, i) => {
              const isDone = i < step || (i === 2 && (isConfirmed || isFailed));
              const isActive = i === step && !TERMINAL.includes(booking?.status ?? "");
              const isFinalStep = i === 2;

              return (
                <div key={s.key} className="flex gap-4">
                  {/* Line + Circle */}
                  <div className="flex flex-col items-center">
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 border-2 transition-all duration-500 ${
                        isDone || (isFinalStep && isConfirmed)
                          ? "bg-gray-900 border-gray-900"
                          : isActive
                          ? "border-blue-500 bg-white"
                          : "border-gray-200 bg-white"
                      }`}
                    >
                      {isDone || (isFinalStep && isConfirmed) ? (
                        <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                        </svg>
                      ) : isFinalStep && isFailed ? (
                        <svg className="w-4 h-4 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      ) : isActive ? (
                        <span className="w-2.5 h-2.5 rounded-full bg-blue-500 animate-pulse" />
                      ) : (
                        <span className="w-2 h-2 rounded-full bg-gray-200" />
                      )}
                    </div>
                    {i < STEPS.length - 1 && (
                      <div
                        className={`w-0.5 h-12 transition-all duration-500 ${
                          isDone ? "bg-gray-900" : "bg-gray-100"
                        }`}
                      />
                    )}
                  </div>

                  {/* Label */}
                  <div className="pb-12">
                    <p
                      className={`font-medium text-sm mt-1.5 ${
                        isDone || isActive ? "text-gray-900" : "text-gray-400"
                      }`}
                    >
                      {isFinalStep && isFailed ? "Reservation failed" : s.label}
                    </p>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {isFinalStep
                        ? isConfirmed
                          ? "Your table is reserved"
                          : isFailed
                          ? "We couldn't complete this booking"
                          : ""
                        : isActive
                        ? s.sub
                        : ""}
                    </p>

                    {/* Phone calling animation */}
                    {i === 1 && isActive && (
                      <div className="mt-4 space-y-3">
                        <div className="flex items-center gap-2 text-xs text-blue-600">
                          <svg className="w-4 h-4 animate-bounce" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1-9.4 0-17-7.6-17-17 0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1L6.6 10.8z" />
                          </svg>
                          Calling {booking?.venuePhone}...
                        </div>
                        <div className="p-3 bg-blue-50 rounded-lg border border-blue-100">
                          <p className="text-xs text-blue-700 font-medium">Calling number:</p>
                          <p className="text-sm font-mono text-blue-900 mt-1">{booking?.venuePhone}</p>
                          <p className="text-xs text-blue-600 mt-2">Waiting for restaurant to pick up...</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Confirmation number */}
          {isConfirmed && booking?.confirmationNumber && (
            <div className="mt-2 p-4 bg-green-50 rounded-xl border border-green-100">
              <p className="text-xs text-green-600 font-medium uppercase tracking-wide mb-1">
                Confirmation #
              </p>
              <p className="text-2xl font-bold text-green-700 tracking-wider">
                {booking.confirmationNumber}
              </p>
            </div>
          )}

          {/* Call ended - no answer */}
          {booking?.status === "calling" && !isCalling && (
            <div className="mt-4 p-4 bg-orange-50 rounded-xl border border-orange-200">
              <p className="text-xs text-orange-700 font-medium mb-1">⏱️ Call ended</p>
              <p className="text-sm text-orange-700">
                The restaurant didn't answer. They may be busy, closed, or the number may be incorrect.
              </p>
              <p className="text-xs text-orange-600 mt-2">
                You can try again or contact them directly at {booking?.venuePhone}
              </p>
            </div>
          )}

          {/* Simulated notice */}
          {booking?.status === "simulated" && (
            <div className="mt-2 p-4 bg-amber-50 rounded-xl border border-amber-100">
              <p className="text-xs text-amber-700 font-medium mb-1">Demo mode</p>
              <p className="text-sm text-amber-600">
                Retell AI is not configured. In production this would make a real phone call.
              </p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-gray-100 space-y-3">
          {isCalling && (
            <button
              onClick={handleHangup}
              disabled={hangingUp}
              className="w-full py-3 px-4 rounded-xl bg-red-600 text-white text-sm font-bold
                shadow-lg hover:bg-red-700 active:scale-95 transition-all
                disabled:opacity-60 disabled:cursor-not-allowed disabled:shadow-none
                border-2 border-red-700"
            >
              {hangingUp ? "Hanging up..." : "🔴 Hang up call"}
            </button>
          )}
          <button
            onClick={onClose}
            className="w-full py-3 rounded-xl bg-gray-900 text-white text-sm font-medium
              hover:bg-gray-800 transition-colors"
          >
            {isConfirmed ? "Done" : isFailed ? "Close" : "Continue planning"}
          </button>
        </div>
      </div>
    </>
  );
}
