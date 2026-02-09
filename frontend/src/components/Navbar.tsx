"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";

export default function Navbar() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("heyatlas_token");
    const user = localStorage.getItem("heyatlas_user");
    setIsLoggedIn(!!token);
    if (user) {
      try {
        setUserName(JSON.parse(user).name || "");
      } catch {}
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("heyatlas_token");
    localStorage.removeItem("heyatlas_user");
    setIsLoggedIn(false);
    router.push("/");
  };

  return (
    <nav className="border-b border-gray-100 bg-white/80 backdrop-blur-sm sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <button
          onClick={() => router.push("/")}
          className="text-xl font-bold text-gray-900 tracking-tight"
        >
          HeyAtlas
        </button>

        <div className="flex items-center gap-6">
          {isLoggedIn ? (
            <>
              <button
                onClick={() => router.push("/dashboard")}
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                My Trips
              </button>
              <button
                onClick={() => router.push("/plan")}
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                New Trip
              </button>
              <div className="flex items-center gap-3">
                <span className="text-sm text-gray-500">{userName}</span>
                <button
                  onClick={handleLogout}
                  className="text-sm text-gray-400 hover:text-gray-600 transition-colors"
                >
                  Log out
                </button>
              </div>
            </>
          ) : (
            <>
              <button
                onClick={() => router.push("/auth")}
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                Log in
              </button>
              <button
                onClick={() => router.push("/auth?signup=true")}
                className="btn-primary text-sm px-4 py-2"
              >
                Sign up
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
