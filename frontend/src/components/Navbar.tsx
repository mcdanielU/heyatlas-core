"use client";

import { useState, useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";

export default function Navbar() {
  const router = useRouter();
  const pathname = usePathname();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("heyatlas_token");
    const user = localStorage.getItem("heyatlas_user");
    setIsLoggedIn(!!token);
    if (user) {
      try { setUserName(JSON.parse(user).name || ""); } catch {}
    }
  }, [pathname]);

  const handleLogout = () => {
    localStorage.removeItem("heyatlas_token");
    localStorage.removeItem("heyatlas_user");
    setIsLoggedIn(false);
    router.push("/");
  };

  const initials = userName.split(" ").map((n) => n[0]).join("").toUpperCase().slice(0, 2);

  return (
    <nav className="border-b border-[#e8e8e5] bg-[#fafaf9]/90 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
        <button onClick={() => router.push("/")} className="flex items-center gap-2">
          <div className="w-6 h-6 bg-[#0f0f0e] rounded-md flex items-center justify-center">
            <svg className="w-3.5 h-3.5 text-white" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
            </svg>
          </div>
          <span className="text-[15px] font-semibold text-[#0f0f0e] tracking-tight">HeyAtlas</span>
        </button>

        <div className="flex items-center gap-1">
          {isLoggedIn ? (
            <>
              <button
                onClick={() => router.push("/dashboard")}
                className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                  pathname === "/dashboard"
                    ? "text-[#0f0f0e] bg-[#e8e8e5]"
                    : "text-[#737370] hover:text-[#0f0f0e] hover:bg-[#e8e8e5]/60"
                }`}
              >
                My Trips
              </button>
              <button onClick={() => router.push("/plan")} className="btn-primary ml-2 py-1.5 px-4 text-xs">
                + New Trip
              </button>
              <button
                onClick={handleLogout}
                title={`${userName} — Log out`}
                className="ml-2 w-8 h-8 rounded-full bg-[#0f0f0e] flex items-center justify-center
                  text-white text-xs font-semibold hover:bg-[#2d2d2b] transition-colors"
              >
                {initials || "?"}
              </button>
            </>
          ) : (
            <>
              <button
                onClick={() => router.push("/auth")}
                className="px-3 py-1.5 rounded-lg text-sm text-[#737370] hover:text-[#0f0f0e] hover:bg-[#e8e8e5]/60 transition-colors"
              >
                Log in
              </button>
              <button onClick={() => router.push("/auth?signup=true")} className="btn-primary ml-2 py-1.5 px-4 text-xs">
                Sign up free
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
