"""
Prometheus business-event metrics for all HeyAtlas services.

Usage:
    from shared.utils.metrics import metrics
    metrics.user_signups.inc()
    metrics.ai_calls.labels(service="deepseek", status="success").inc()
    with metrics.ai_latency.labels(service="deepseek").time():
        result = await call_deepseek(...)
"""

from prometheus_client import Counter, Histogram, Gauge, Info


class HeyAtlasMetrics:
    """Central registry of business-event Prometheus metrics."""

    # ── Auth ────────────────────────────────────────────────────────────────
    user_signups = Counter(
        "heyatlas_user_signups_total",
        "Total user registrations",
    )
    user_logins = Counter(
        "heyatlas_user_logins_total",
        "Total successful user logins",
    )
    auth_failures = Counter(
        "heyatlas_auth_failures_total",
        "Total authentication failures",
        ["reason"],  # labels: invalid_password, user_not_found, token_expired
    )

    # ── Trips ────────────────────────────────────────────────────────────────
    trips_created = Counter(
        "heyatlas_trips_created_total",
        "Total trips created",
    )
    itineraries_generated = Counter(
        "heyatlas_itineraries_generated_total",
        "Total itineraries generated",
        ["source"],  # labels: deepseek, fallback
    )
    itinerary_generation_failures = Counter(
        "heyatlas_itinerary_generation_failures_total",
        "Total itinerary generation failures",
    )

    # ── AI / LLM ─────────────────────────────────────────────────────────────
    ai_calls = Counter(
        "heyatlas_ai_calls_total",
        "Total external AI API calls",
        ["provider", "status"],  # labels: deepseek/retell × success/failure
    )
    ai_latency = Histogram(
        "heyatlas_ai_call_duration_seconds",
        "Latency of external AI API calls",
        ["provider"],
        buckets=[0.5, 1, 2, 5, 10, 20, 30, 60],
    )
    ai_tokens_used = Counter(
        "heyatlas_ai_tokens_used_total",
        "Total LLM tokens consumed",
        ["provider"],
    )

    # ── Bookings ──────────────────────────────────────────────────────────────
    bookings_created = Counter(
        "heyatlas_bookings_created_total",
        "Total bookings created",
        ["booking_type"],  # restaurant, hotel, activity, transport
    )
    calls_initiated = Counter(
        "heyatlas_calls_initiated_total",
        "Total Retell AI phone calls initiated",
        ["status"],  # success, failure, simulated
    )
    calls_completed = Counter(
        "heyatlas_calls_completed_total",
        "Total phone calls completed",
        ["outcome"],  # confirmed, failed
    )
    webhooks_received = Counter(
        "heyatlas_webhooks_received_total",
        "Total webhooks received",
        ["provider", "event_type"],
    )

    # ── Infrastructure ────────────────────────────────────────────────────────
    rate_limit_hits = Counter(
        "heyatlas_rate_limit_hits_total",
        "Total rate limit rejections",
    )
    downstream_errors = Counter(
        "heyatlas_downstream_errors_total",
        "Total downstream service call failures",
        ["target_service"],  # trip-service, booking-service
    )
    cache_hits = Counter(
        "heyatlas_cache_hits_total",
        "Total Redis cache hits",
        ["resource"],  # trip, booking
    )
    cache_misses = Counter(
        "heyatlas_cache_misses_total",
        "Total Redis cache misses",
        ["resource"],
    )


# Singleton — import this everywhere
metrics = HeyAtlasMetrics()
