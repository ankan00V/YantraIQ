# YantraIQ

**Created and developed by Ankan Ghosh**

© 2026 Ankan Ghosh. All rights reserved.

This repository is published for portfolio review, educational
evaluation, and technical demonstration.

Viewing this project does not grant permission to:
- Claim this project or its implementation as your own.
- Reproduce or redistribute its source code without permission.
- Use substantial portions of the implementation in another
  project without authorization.

Original authorship and development history are documented
through this repository's Git commit history.

For permissions, contact the author.

# YantraIQ

**Enterprise Asset & Resource Management System**

Yantra (यंत्र) — Sanskrit/Hindi for machine, instrument, device. YantraIQ is a comprehensive system for managing physical assets and shared resources with predictive maintenance capabilities.

```
┌─────────────────────────────────────────────────────────────┐
│                         YantraIQ                            │
│                                                             │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────┐ │
│  │   Next.js    │◄────►│   FastAPI    │◄────►│PostgreSQL│ │
│  │   Frontend   │      │   Backend    │      │ Database │ │
│  │  (Port 3000) │      │  (Port 8000) │      │(Port 5432│ │
│  └──────────────┘      └──────────────┘      └──────────┘ │
│         │                      │                           │
│         │                      │                           │
│         ▼                      ▼                           │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  • Asset Registry & Tracking                         │ │
│  │  • Predictive Maintenance Engine                     │ │
│  │  • Resource Booking System                           │ │
│  │  • Real-time Dashboard & Analytics                   │ │
│  │  • QR Code Asset Management                          │ │
│  └──────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Problem Statement

Organizations struggle with:
- **No visibility** into asset condition until failure
- **Reactive maintenance** instead of predictive
- **Scattered data** across spreadsheets and tools
- **Resource conflicts** from manual booking
- **No single source of truth** for asset lifecycle

## Solution

YantraIQ provides:
1. **Unified Asset Registry** — Complete lifecycle tracking from purchase to retirement
2. **Predictive Maintenance** — ML-driven risk scoring and failure prediction
3. **Smart Resource Booking** — Conflict-free scheduling with approval workflows
4. **Real-time Insights** — Live dashboard with fleet health and utilization metrics
5. **Mobile-First QR** — Instant asset lookup and check-in/out via QR codes

## Quick Start

### Prerequisites
- Docker & Docker Compose
- 4GB RAM minimum
- Ports 3000, 8000, 5432 available

### Run the Application

```bash
# Clone and navigate to project
cd yantraIQ

# Start all services
docker-compose up --build

# In a new terminal, seed the database
docker-compose exec backend python -m app.seed

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Test Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@yantraiq.com | admin123 |
| Manager | manager@yantraiq.com | manager123 |
| Technician | tech1@yantraiq.com | tech123 |
| Employee | employee@yantraiq.com | employee123 |

## Demo Walkthrough

### 1. Admin Dashboard (admin@yantraiq.com)
- View fleet-wide health overview
- Monitor high-risk assets requiring attention
- Track upcoming maintenance schedule
- Analyze utilization by category
- Manage all assets and users

### 2. Manager View (manager@yantraiq.com)
- Review and approve resource bookings
- Schedule maintenance for assets
- Monitor department-specific metrics
- Create and assign work orders

### 3. Technician View (tech1@yantraiq.com)
- View assigned maintenance tasks
- Update maintenance records
- Access asset history and usage logs
- Scan QR codes for quick asset lookup

### 4. Employee View (employee@yantraiq.com)
- Book meeting rooms and vehicles
- View booking calendar
- Check resource availability
- Receive booking confirmations

## Key Features

### Phase 1: Foundation ✅
- **Asset Registry**: Full CRUD with categories, locations, departments
- **Resource Booking**: Calendar view with hard conflict prevention
- **Role-Based Access**: Admin, Manager, Technician, Employee views
- **RESTful API**: Complete FastAPI backend with Pydantic validation

### Phase 2: Differentiation (In Progress)
- **Usage Telemetry**: Runtime hours, cycles, temperature, vibration tracking
- **Predictive Scoring**: Risk assessment (Low/Medium/High) with failure prediction
- **Auto-Suggested Maintenance**: ML-driven maintenance scheduling
- **QR Code System**: Per-asset QR generation and mobile scanning

### Phase 3: Polish (Planned)
- **Live Dashboard**: WebSocket-powered real-time updates
- **Notification Feed**: Overdue maintenance, high-risk alerts
- **Natural Language Search**: "Show high-risk assets in Building 2"
- **Advanced Analytics**: Cost tracking, trend analysis

## Technology Stack

### Backend
- **FastAPI** — Modern Python web framework
- **PostgreSQL** — Production-grade relational database
- **SQLAlchemy** — ORM with Alembic migrations
- **Pydantic** — Data validation and serialization
- **scikit-learn** — Predictive maintenance models
- **qrcode** — QR code generation

### Frontend
- **Next.js 14** — React framework with App Router
- **TypeScript** — Type-safe development
- **Tailwind CSS** — Utility-first styling
- **shadcn/ui** — Accessible component library
- **Recharts** — Data visualization
- **Zustand** — State management

### Infrastructure
- **Docker Compose** — Multi-container orchestration
- **Uvicorn** — ASGI server
- **Axios** — HTTP client

## Project Structure

```
yantraIQ/
├── backend/
│   ├── app/
│   │   ├── routers/          # API endpoints
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── auth.py           # Authentication
│   │   ├── database.py       # DB connection
│   │   ├── seed.py           # Demo data generator
│   │   └── main.py           # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js pages
│   │   ├── components/       # React components
│   │   └── lib/              # Utils, API, types
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API Documentation

Once running, visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

### Key Endpoints

**Authentication**
- `POST /api/auth/login` — Login with credentials
- `GET /api/auth/me` — Get current user

**Assets**
- `GET /api/assets` — List assets (with filters)
- `POST /api/assets` — Create asset
- `GET /api/assets/{id}` — Get asset details
- `PUT /api/assets/{id}` — Update asset
- `DELETE /api/assets/{id}` — Delete asset

**Maintenance**
- `GET /api/maintenance` — List maintenance records
- `POST /api/maintenance` — Schedule maintenance
- `PUT /api/maintenance/{id}` — Update record

**Bookings**
- `GET /api/bookings` — List bookings
- `POST /api/bookings` — Create booking
- `POST /api/bookings/{id}/approve` — Approve booking

**Dashboard**
- `GET /api/dashboard/stats` — Fleet statistics
- `GET /api/dashboard/health-overview` — Risk distribution
- `GET /api/dashboard/utilization` — Category utilization

## Development

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

### Database Migrations
```bash
# Create migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
docker-compose exec backend alembic upgrade head
```

## Design Philosophy

**Industrial Precision** — The UI reflects the subject matter: managing physical machines and instruments. Deep graphite base, precise cool accents, functional color coding for risk states.

**Data Density** — Monospace for IDs and metrics, humanist sans for navigation. Information architecture prioritizes actionable insights over decoration.

**Intentional Motion** — One orchestrated animation (live dashboard pulse) beats scattered micro-interactions. Restraint signals intentionality.

**Active Voice** — "Schedule maintenance" not "Submit". "Maintenance scheduled" not "Success". Copy is from the user's perspective.

## Hackathon Judging Criteria

✅ **Real Enterprise Pain Point** — Addresses actual asset management challenges  
✅ **Coherent Data Model** — Production-ready schema with proper relationships  
✅ **Explainable Predictive Layer** — Risk scoring based on usage patterns, not black box  
✅ **Product-Ready UI** — Designed system, not prototype  
✅ **Live Demo Ready** — Seeded data, no empty states, boots with one command  

## Roadmap

**Immediate (Post-Hackathon)**
- WebSocket live updates
- Advanced search with NLP
- Mobile app for QR scanning
- Export/reporting features

**Future**
- Multi-tenant support
- IoT sensor integration
- Compliance audit trails
- Predictive parts inventory

## License

Built for Odoo Hackathon 2026 — Enterprise Asset & Resource Management

---

**YantraIQ** — Intelligent Asset Management for Modern Enterprises