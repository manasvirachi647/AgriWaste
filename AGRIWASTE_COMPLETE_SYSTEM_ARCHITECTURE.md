# AgriWaste Exchange — Complete End-to-End Project Documentation

**Agricultural Residue Monetization, Smart Matching & Logistics Platform**  
**Live Web App:** https://manasvirachi647.github.io/AgriWaste/  
**Live Cloud API:** https://agriwaste-exchange-api.onrender.com  
**Android APK:** `AgriWaste.apk` (Capacitor + Gradle Android build)

---

## 1. Project Overview

**AgriWaste Exchange** is a full-stack web and Android mobile platform that connects **Farmers**, **Industrial Buyers**, **Transporters / Aggregators**, and **Admins** to convert surplus agricultural crop residue (Rice Husk, Wheat Straw, Cotton Stalks, Sugarcane Bagasse, Groundnut Shells, Maize Stover) into verified industrial supply instead of open-field burning.

### Core User Roles
1. **Farmer (`farmer`):** Lists crop residue with quantity, price, moisture, storage, and photo; uses the multilingual AI Voice Assistant (Gujarati, Hindi, English); browses Buyer Needs & Best Matches; accepts/declines offers; views Pickup OTP; tracks live truck movement; tracks income & receipts; raises support tickets.
2. **Industrial Buyer (`buyer`):** Posts procurement requirements; browses the open **Market** (all available listings) and **Best Matches** (strictly matched listings); builds multi-farmer bulk orders (**Multi-Farmer Order Builder**); negotiates via Order Chat; views Delivery OTP; tracks live GPS shipments; pays via Razorpay Checkout; downloads receipts.
3. **Transporter / Aggregator (`aggregator` / `transporter`):** Claims auto-dispatched or admin-assigned transport jobs; starts/pauses/resumes live GPS tracking; verifies Pickup & Delivery handovers via 2-stage OTP; records actual collected weight; coordinates in 3-party Order Chat.
4. **Admin (`admin`):** Monitors platform KPIs, manages users, listings, orders, transporter assignments, and resolves disputes.

---

## 2. Technology Stack & Architecture

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend UI** | HTML5, Tailwind CSS, Vanilla JS (`docs/index.html`) | Responsive mobile-first SPA with role-based dashboards & modals |
| **Localization (i18n)** | `docs/i18n/i18n.js`, `en.json`, `hi.json`, `gu.json` | Full-DOM dynamic translation (English, Hindi, Gujarati — 352+ UI phrases) |
| **Maps & Geolocation** | Leaflet (`1.9.4`) + OpenStreetMap + Google Maps API support + `navigator.geolocation` | Live truck markers, pickup/drop pins, route polyline, ETA |
| **Voice I/O** | Web Speech API (`SpeechRecognition` + `speechSynthesis`) | Gujarati (`gu-IN`), Hindi (`hi-IN`), English (`en-IN`) speech-to-text & TTS |
| **Mobile Wrapper** | Capacitor Android (`capacitor_app/`) + Gradle `8.11.1` | Builds `AgriWaste.apk` with `INTERNET`, `RECORD_AUDIO`, `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION` |
| **Backend API** | Python FastAPI (`backend/app/main.py`) + Uvicorn | REST APIs, WebSockets, JWT auth, RBAC, validation |
| **Database ORM** | SQLAlchemy (`backend/app/database.py`) + `migrations.py` | SQLite (`agriwaste.db`) locally, PostgreSQL (`psycopg`) in production |
| **Cloud Hosting** | Render Free Web Service (`https://agriwaste-exchange-api.onrender.com`) + GitHub Pages (`docs/`) | Live multi-device cloud deployment |

---

## 3. Repository Structure

```text
AgriWaste/
├── AgriWaste.apk                         # Built Android APK (synced with latest docs/)
├── AGRIWASTE_COMPLETE_SYSTEM_ARCHITECTURE.md
├── README.md
├── render.yaml                           # Render Blueprint config
├── docs/                                 # GitHub Pages & Capacitor Web Bundle
│   ├── index.html                        # Full SPA (Auth, Farmer, Buyer, Transporter, Admin, Modals)
│   └── i18n/
│       ├── i18n.js                       # TreeWalker + MutationObserver localization engine
│       ├── en.json / hi.json / gu.json   # Separate language dictionaries
├── capacitor_app/                        # Capacitor Android project
│   ├── dist/                             # Synced web assets
│   └── android/app/src/main/
│       ├── AndroidManifest.xml           # Internet, Mic & GPS permissions
│       └── assets/public/                # Bundled web assets inside APK
└── backend/
    ├── Dockerfile                        # Container definition (port 7860)
    ├── Procfile                          # Process command for cloud hosts
    ├── requirements.txt                  # FastAPI, SQLAlchemy, psycopg, pyjwt, bcrypt, python-multipart
    ├── .env.example                      # Environment variable template
    ├── app/
    │   ├── main.py                       # FastAPI app, lifespan migrations, CORS, router registration
    │   ├── database.py                   # SQLite & PostgreSQL URL normalization + SessionLocal
    │   ├── migrations.py                 # Idempotent ALTER TABLE column migrations
    │   ├── core/
    │   │   ├── config.py                 # Settings & API key environment variables
    │   │   └── security.py               # Bcrypt password hashing & JWT token utilities
    │   ├── data/
    │   │   └── gujarat_locations.py      # Structured Gujarat District -> Taluka -> Village & Industry data
    │   ├── models/                       # SQLAlchemy ORM tables
    │   ├── schemas/                      # Pydantic request/response schemas
    │   ├── services/                     # Business logic & external service adapters
    │   └── routers/                      # FastAPI route handlers
    └── tests/                            # Automated end-to-end verification suites
```

---

## 4. Database Schema (SQLAlchemy Models & Safe Migrations)

1. **`users`, `farmer_profiles`, `buyer_profiles`, `aggregator_profiles`** (`backend/app/models/user.py`):
   - `users`: `username`, `email`, `hashed_password`, `full_name`, `phone_number`, `role`, `preferred_language` (`en`/`hi`/`gu`), `is_active`.
   - `farmer_profiles`: `farm_village`, `taluka`, `district`, `state`, `pincode`, `complete_address`, `land_size_acres`, `primary_crops`, `upi_id`.
   - `buyer_profiles`: `company_name`, `industry_type`, `district`, `taluka`, `pincode`, `facility_address`, `gst_number`.
   - `aggregator_profiles`: `vehicle_type`, `vehicle_number`, `capacity_tonnes`, `operating_district`, `service_radius_km`.
2. **`waste_listings`** (`backend/app/models/listing.py`):
   - `material_name`, `estimated_quantity`, `available_quantity`, `verified_quantity`, `unit`, `price_per_unit`, `location_name`, `storage_type`, `moisture_condition`, `photo_urls`, `status`.
3. **`buyer_requirements` & `matches`** (`backend/app/models/requirement.py`, `match.py`):
   - Procurement material, required quantity, max price, delivery address, required date, and smart match scores.
4. **`orders`, `order_items`, `order_status_history`** (`backend/app/models/order.py`):
   - Single-farmer & multi-farmer orders, itemized quantities, `pickup_verified_at`, `delivery_verified_at`, `payment_status`, `payment_reference`, `paid_at`, and full audit trail (`OrderStatusHistory`).
5. **`transport_jobs` & `transport_location_history`** (`backend/app/models/transport.py`):
   - Assigned transporter, pickup/drop locations, actual vs expected weight discrepancy flags, plus live GPS fields (`tracking_active`, `tracking_paused`, `current_lat`, `current_lng`, `last_location_at`, `pickup_lat/lng`, `delivery_lat/lng`, `driver_name`, `vehicle_number`) and GPS breadcrumb history (`TransportLocationPoint`).
6. **`chat_rooms`, `chat_participants`, `chat_messages`, `message_translations`, `chat_reports`** (`backend/app/models/chat.py`):
   - Order-scoped 3-party chat rooms, participant access control, text/image/audio/document/location messages, cached translations, and moderation reports.
7. **`voice_action_logs`** (`backend/app/models/voice.py`):
   - Stores farmer voice transcripts, detected intent, extracted slots, missing fields, confirmation state, and execution results.
8. **`order_verification_otps`** (`backend/app/models/otp.py`):
   - Two-stage (`pickup` / `delivery`) OTP records storing HMAC-SHA256 hashes (never plain text), attempt counts, expiry timestamps, delivery channel, and verification audit metadata.
9. **`issue_reports`, `vehicles`, `drivers`** (`backend/app/models/issue.py`, `fleet.py`).

Safe schema upgrades run automatically on startup via `run_safe_migrations(engine)` in `backend/app/migrations.py`.

---

## 5. Complete Feature Breakdown & Integration (Frontend ↔ Backend)

### Core Marketplace, Matching & Order Lifecycle
- **Authentication & Cascading Gujarat Registration (`/api/v1/auth/*`, `/api/v1/locations/*`):**
  - **Farmer Location:** Cascading `District` (20 Gujarat districts) → `Taluka` (clean taluka names) → searchable `Village` dropdown + `"Village not listed? Enter manually"` text field + 6-digit `PIN Code` (with non-blocking mismatch warning) + `Complete Farm Address`.
  - **Industry / Factory Registration:** Free-text `Industry / Factory Name` input (no restrictive dropdown), searchable `Industry Type` (`Agro Processing`, `Biomass & Renewable Energy`, `Textile`, `Food Processing`, `Pharmaceutical`, `Chemical`, `Paper & Packaging`, `Animal Feed`, `Other` with custom input), cascading `Taluka / Area`, `Complete Factory Address`, and 6-digit `PIN Code`.
- **Smart Matching & Discovery (`/api/v1/matches/*`, `/api/v1/listings/*`, `/api/v1/requirements/*`):**
  - **Market (Buyer):** Shows all available farmer listings across the platform regardless of whether the buyer has posted a requirement.
  - **Best Matches (Buyer & Farmer):** Strictly matches residue type, price compatibility, and location with percentage scores.
  - **Multi-Farmer Order Builder:** Combines partial quantities from multiple farmers into one bulk industrial order while reserving listing stock atomically.

### Phase 1: Multilingual Support (`en`, `hi`, `gu`)
- Separate dictionaries in `docs/i18n/en.json`, `docs/i18n/hi.json`, `docs/i18n/gu.json`.
- `docs/i18n/i18n.js` translates `[data-i18n]` attributes, placeholders, buttons, dynamic cards, modals, and status labels instantaneously via `TreeWalker` + `MutationObserver`, without logging out.
- Persists user `preferred_language` in DB (`PATCH /api/v1/auth/language`) and `localStorage`.

### Phase 2: Three-Party Order-Based Chat (`/api/v1/chat/*`)
- Every order automatically provisions a room for **Farmer + Buyer + Assigned Transporter** (and revokes access if a transporter is reassigned; becomes read-only once completed).
- Supports **Text**, **Image** (residue/loading/unloading photos), **Voice Notes** (audio recording/playback), **Location Sharing**, and **Documents** (weighbridge slips/receipts) with strict participant authorization (HTTP 403 for unrelated users).
- **On-Demand Message Translation (`POST /api/v1/chat/messages/{id}/translate`):** Preserves the original message, protects numbers/prices/quantities/IDs, uses `GOOGLE_TRANSLATE_API_KEY` when configured, and falls back to the built-in Gujarati/Hindi/English agricultural trade dictionary (`backend/app/services/translation.py`).

### Phase 3: Farmer AI Voice Assistant (`/api/v1/voice/*`)
- Accessible from Farmer Home (`🎙️ Voice Assistant`) and Farmer Drawer Menu.
- **Frontend:** Uses Web Speech API (`gu-IN`, `hi-IN`, `en-IN`) for speech-to-text, displays recognized text for review/editing, plays spoken responses via `speechSynthesis`, and handles mic denial / unclear speech gracefully. Includes a local NLU fallback when offline.
- **Backend (`backend/app/services/voice_service.py`):** Uses optional `GEMINI_API_KEY` or built-in multilingual NLU to extract intent & slots (`create_listing`, `check_offers`, `check_orders`, `check_tracking`, `check_earnings`, `report_issue`, `app_help`, `clarify`), handles multi-turn missing-info prompts (e.g., asking for price per tonne), and enforces an **explicit confirmation gate** (`POST /api/v1/voice/confirm/{action_id}`) before publishing any listing or ticket.

### Phase 4: Google Maps Integration & Live Transporter GPS Tracking (`/api/v1/transport/*`)
- **Transporter Controls:** `Start Live GPS` (requests explicit geolocation permission, calls `/tracking/start`, streams real coordinates via `navigator.geolocation.watchPosition` to `/tracking/location`), `Pause GPS` (`/tracking/pause`), and `Resume GPS` (`/tracking/resume`).
- **Farmer & Buyer Live Map (`#live-tracking-map-modal`):** Connects via WebSocket (`/api/v1/transport/ws/{order_id}`) + 5s polling to `/orders/{order_id}/tracking`, renders pickup, destination, truck marker, and route polyline on Leaflet/OpenStreetMap (with `GOOGLE_MAPS_API_KEY` config support), computes Haversine remaining distance & ETA, displays driver/vehicle details, flags stale GPS (>120s), and auto-stops tracking upon delivery/completion.

### Phase 5: Two-Stage OTP Handover Verification (`/api/v1/orders/{id}/otp/*`)
- **Stage 1 (Pickup):** Transporter triggers OTP → backend generates 6-digit OTP, stores HMAC-SHA256 hash (`order_verification_otps`), delivers to Farmer via Twilio/MSG91 SMS (or authorized in-app notice) → Transporter enters OTP → order advances to `pickup_verified`.
- **Stage 2 (Delivery):** Transporter triggers OTP → delivered to Buyer → Transporter enters OTP → order advances to `delivery_verified` with timestamp, **without** auto-marking payment as completed.
- Enforces single-use, 10-minute expiry, 5-attempt lockout, 30s resend cooldown, hourly cap, and participant-only access.

### Production Integrations & Security
- **Payments (`/api/v1/payments/*`):** Razorpay order creation & HMAC-SHA256 signature verification (`RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`).
- **Cloud Media Storage (`backend/app/services/storage_service.py`):** Cloudinary signed upload adapter (`CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`) with local disk fallback.
- **Mobile UI & Safe Areas:** All modals are centered (`items-center p-4 rounded-3xl max-h-[82vh]`) and the drawer **Sign Out** footer includes Android navigation-bar safe-area padding.

---

## 6. Automated Test Coverage (`backend/tests/`)

| Test Suite | Scope Verified |
| :--- | :--- |
| `test_phase1_phase2.py` | Multilingual persistence, 3-party chat access control (403), Gujarati→Hindi translation, media uploads, transporter reassignment, read-only completed history |
| `test_phase3_phase4.py` | Gujarati/Hindi voice listing + multi-turn price prompt + confirmation gate, unclear speech, GPS permission gate, live coordinates, ETA, pause/resume, stale GPS, auto-stop on delivery |
| `test_phase5_and_production.py` | Pickup & Delivery OTP HMAC hashing, 403 isolation, cooldown, single-use, payment separation, Razorpay HMAC verification, storage adapter |
| `test_registration_locations.py` | District/Taluka/Village/Industry lookup APIs, Farmer cascading & manual village registration, Buyer custom factory & industry type registration |
| `test_full_platform.py` | End-to-end Weeks 1–8 marketplace, smart matching, multi-farmer allocation, inventory locks, transport dispatch, disputes, admin KPIs |

---

## 7. Deployment & Environment Configuration

- **Frontend:** Deployed on GitHub Pages (`gh-pages` branch from `docs/`), defaulting `API_BASE` to `https://agriwaste-exchange-api.onrender.com/api/v1` (or `http://localhost:8000/api/v1` locally, overridable via `?api=...`).
- **Backend:** Deployed on Render Free Web Service (`rootDir: backend`, `uvicorn app.main:app --host 0.0.0.0 --port $PORT`).
- **Optional Production Environment Variables (`backend/.env.example`):**
  - `DATABASE_URL` (PostgreSQL connection string for persistent cloud storage)
  - `SECRET_KEY`, `CORS_ORIGINS`
  - `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`
  - `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`
  - `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` or `MSG91_AUTH_KEY`, `MSG91_TEMPLATE_ID`
  - `GOOGLE_MAPS_API_KEY`, `GOOGLE_TRANSLATE_API_KEY`, `GEMINI_API_KEY`
