const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getHeaders(): HeadersInit {
  const headers: HeadersInit = { "Content-Type": "application/json" };
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("heyatlas_token");
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }
  return headers;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: getHeaders(),
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

// Auth
export async function signup(email: string, name: string, password: string) {
  return request<{ access_token: string; user: any }>("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ email, name, password }),
  });
}

export async function login(email: string, password: string) {
  return request<{ access_token: string; user: any }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function getMe() {
  return request<any>("/auth/me");
}

// Trips
export async function createTrip(data: {
  destination: string;
  start_date: string;
  end_date: string;
  num_travelers: number;
  preferences?: any;
}) {
  return request<any>("/trips", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getTrip(tripId: string) {
  return request<any>(`/trips/${tripId}`);
}

export async function listTrips(userId?: string) {
  const params = userId ? `?user_id=${userId}` : "";
  return request<any[]>(`/trips${params}`);
}

export async function deleteTrip(tripId: string) {
  return request<any>(`/trips/${tripId}`, {
    method: "DELETE",
  });
}

// Bookings
export async function createBooking(data: {
  trip_id: string;
  booking_type: string;
  venue_name: string;
  venue_phone: string;
  booking_date: string;
  booking_time?: string;
  num_people: number;
  notes?: string;
}) {
  return request<any>("/bookings", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getBooking(bookingId: string) {
  return request<any>(`/bookings/${bookingId}`);
}

export async function listBookings(tripId?: string) {
  const params = tripId ? `?trip_id=${tripId}` : "";
  return request<any[]>(`/bookings${params}`);
}

// Health
export async function healthCheck() {
  return request<any>("/health/all");
}
