# HeyAtlas Core

AI Executive Assistant for Travel - Building the world's first autonomous travel booking system with phone-calling capabilities.

## 🎯 Vision

HeyAtlas isn't just a travel app. It's an AI that plans your entire trip AND executes every booking via phone calls - restaurants, activities, tours, transportation. No human intervention required.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   API Gateway                        │
│            (Customer-facing interface)               │
└───────────────────┬─────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
┌───────▼────────┐     ┌───────▼────────┐
│  Trip Service  │     │  Booking Service│
│   (The Brain)  │     │  (The Executor) │
└───────┬────────┘     └───────┬─────────┘
        │                      │
        └──────────┬───────────┘
                   │
        ┌──────────▼──────────┐
        │   Message Queue      │
        │      (Redis)         │
        └──────────┬──────────┘
                   │
        ┌──────────▼──────────┐
        │   Database Layer     │
        │   (Postgres + Redis) │
        └──────────────────────┘
```

## 🚀 Tech Stack

- **LLM:** DeepSeek R1/V3 (open-source, GPT-4 level reasoning)
- **Backend:** Python/FastAPI (async, native LLM integration)
- **Voice AI:** Retell AI (phone calling)
- **Queue:** Redis (async job processing)
- **Database:** PostgreSQL + Redis
- **Frontend:** Next.js (coming soon)

## 📦 Services

### 1. API Gateway (`services/gateway`)
Entry point for all requests. Handles auth, rate limiting, routing.

### 2. Trip Service (`services/trip-service`)
The planning brain. DeepSeek-powered itinerary generation and optimization.

### 3. Booking Service (`services/booking-service`)
The execution engine. Coordinates Retell AI phone agents for booking.

## 🛠️ Local Development Setup

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Git

### Quick Start

1. **Clone the repo**
```bash
git clone https://github.com/mcdanielU/heyatlas-core.git
cd heyatlas-core
```

2. **Set up environment variables**
```bash
# Copy example env files
cp services/gateway/.env.example services/gateway/.env
cp services/trip-service/.env.example services/trip-service/.env
cp services/booking-service/.env.example services/booking-service/.env

# Edit .env files with your API keys
```

3. **Start services with Docker**
```bash
docker-compose up --build
```

4. **Verify services are running**
```bash
# API Gateway
curl http://localhost:8000/health

# Trip Service
curl http://localhost:8001/health

# Booking Service
curl http://localhost:8002/health
```

## 🔑 Required API Keys

- **DeepSeek API Key:** Get from https://platform.deepseek.com
- **Retell AI API Key:** Get from https://www.retellai.com

## 📁 Project Structure

```
heyatlas-core/
├── services/
│   ├── gateway/              # API Gateway
│   ├── trip-service/         # Planning brain (DeepSeek)
│   └── booking-service/      # Execution engine (Retell AI)
├── shared/
│   ├── models/              # Shared data models
│   └── utils/               # Shared utilities
├── infrastructure/
│   ├── docker-compose.yml   # Local dev environment
│   └── postgres/            # DB initialization scripts
└── tests/                   # Integration tests
```

## 🎯 Current Phase: MVP (Weeks 1-4)

**Goal:** Prove the full cycle works end-to-end

- [x] Skeleton architecture
- [ ] Trip Service: Generate itinerary with DeepSeek
- [ ] Booking Service: Make one phone call with Retell AI
- [ ] Integration: Full loop from user input → itinerary → booking → confirmation
- [ ] Beta: Launch with 20 users

## 🚢 Deployment

Coming soon: Railway/Render for MVP → AWS for scale

## 📝 License

Private - All Rights Reserved

## 👨‍💻 Author

Uche McDaniel - Solo Founder
Targeting YC Fall 2026 / Winter 2027
