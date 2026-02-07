# HeyAtlas Core - Quick Start Guide

Get your development environment running in 5 minutes.

## Prerequisites

1. **Docker Desktop** installed and running
   - Download: https://www.docker.com/products/docker-desktop
   - Make sure Docker daemon is running

2. **Git** installed
   - Already have it if you cloned this repo

3. **API Keys** (get these free):
   - DeepSeek: https://platform.deepseek.com
   - Retell AI: https://www.retellai.com

---

## 🚀 Quick Setup (Automated)

```bash
# 1. Run the setup script
./setup.sh

# That's it! The script will:
# - Create environment files
# - Build Docker containers
# - Start all services
# - Verify everything is working
```

---

## 📝 Manual Setup (If Automated Fails)

### Step 1: Environment Variables

```bash
# Copy the environment template
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use your favorite editor
```

Required keys:
- `DEEPSEEK_API_KEY` - Get from https://platform.deepseek.com
- `RETELL_API_KEY` - Get from https://www.retellai.com

### Step 2: Start Services

```bash
# Build and start all containers
docker-compose up --build -d

# View logs
docker-compose logs -f
```

### Step 3: Verify Services

```bash
# Check API Gateway
curl http://localhost:8000/health

# Check Trip Service
curl http://localhost:8001/health

# Check Booking Service
curl http://localhost:8002/health

# Check all services at once
curl http://localhost:8000/health/all
```

---

## 🎯 What Just Happened?

The setup created:

1. **API Gateway** (Port 8000) - Entry point for all requests
2. **Trip Service** (Port 8001) - AI planning brain
3. **Booking Service** (Port 8002) - Phone booking executor
4. **PostgreSQL** (Port 5432) - Primary database
5. **Redis** (Port 6379) - Cache and message queue

---

## 📊 Explore the API

Open your browser to:
- **API Docs**: http://localhost:8000/docs
- **Interactive testing**: Try out endpoints directly in the browser

---

## 🧪 Test the System

### Test 1: Create a Trip

```bash
curl -X POST http://localhost:8000/trips \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Tokyo",
    "start_date": "2026-06-15",
    "end_date": "2026-06-20",
    "num_travelers": 2,
    "preferences": {
      "interests": ["food", "culture", "architecture"],
      "budget": "moderate"
    }
  }'
```

### Test 2: Create a Booking

```bash
curl -X POST http://localhost:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "trip_id": "<trip-id-from-above>",
    "booking_type": "restaurant",
    "venue_name": "Sukiyabashi Jiro",
    "venue_phone": "+81-3-3535-3600",
    "booking_date": "2026-06-16",
    "booking_time": "19:00:00",
    "num_people": 2
  }'
```

---

## 🛠️ Development Workflow

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f trip-service
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart trip-service
```

### Stop Everything

```bash
docker-compose down
```

### Rebuild After Code Changes

```bash
docker-compose up --build
```

---

## 🔍 Database Access

### Using psql

```bash
# Connect to database
docker exec -it heyatlas-postgres psql -U heyatlas_user -d heyatlas

# View tables
\dt

# Query trips
SELECT * FROM trips;

# Exit
\q
```

### Using Redis CLI

```bash
# Connect to Redis
docker exec -it heyatlas-redis redis-cli

# View keys
KEYS *

# Exit
exit
```

---

## 🐛 Troubleshooting

### Services Won't Start

```bash
# Check if ports are in use
lsof -i :8000
lsof -i :8001
lsof -i :8002
lsof -i :5432
lsof -i :6379

# Kill processes using these ports or change ports in docker-compose.yml
```

### Docker Errors

```bash
# Clean up everything and start fresh
docker-compose down -v
docker system prune -a
./setup.sh
```

### Can't Connect to Database

```bash
# Wait for database to be ready (takes 10-15 seconds)
docker-compose logs postgres

# Look for: "database system is ready to accept connections"
```

---

## 📁 Project Structure

```
heyatlas-core/
├── services/
│   ├── gateway/          # API Gateway (Port 8000)
│   ├── trip-service/     # Planning brain (Port 8001)
│   └── booking-service/  # Booking executor (Port 8002)
├── shared/
│   ├── models/          # Shared data models
│   └── utils/           # Database, Redis utilities
├── infrastructure/
│   └── postgres/        # Database initialization
├── docker-compose.yml   # Docker orchestration
└── setup.sh            # Automated setup script
```

---

## 🎯 Next Steps

Now that your skeleton is running:

1. **Phase 2**: Implement DeepSeek integration in Trip Service
   - Generate actual itineraries
   - Parse responses
   - Store in database

2. **Phase 3**: Implement Retell AI integration in Booking Service
   - Make real phone calls
   - Handle callbacks
   - Track status

3. **Phase 4**: Connect them together
   - Trip → Bookings flow
   - Real-time status updates
   - Full end-to-end testing

---

## 💡 Tips

- **API Docs**: http://localhost:8000/docs - Interactive testing
- **Code changes**: Auto-reload enabled, no restart needed
- **Database**: Resets on `docker-compose down -v`
- **Logs**: Always check logs first when debugging

---

## 🆘 Need Help?

- Check logs: `docker-compose logs -f [service-name]`
- Verify health: `curl http://localhost:8000/health/all`
- Restart service: `docker-compose restart [service-name]`

---

**You're all set! Time to build the billion-dollar AI travel concierge. 🚀**
