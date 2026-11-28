# AgriWaste Exchange — Final Prototype Complete System Specification

**Live Prototype URL:** [https://manasvirachi647.github.io/AgriWaste/](https://manasvirachi647.github.io/AgriWaste/)  
**Version:** 2.0 (Production-Ready Clean Demonstration Release)  
**Target Domain:** Agricultural Waste Management, Industrial Bio-Sourcing & Rural Logistics  
**Primary Region:** Gujarat, India (Scalable Pan-India)  
**Application Architecture:** Mobile-First Single-Page Application (PWA) & Android Hybrid App (Capacitor)  

---

## 1. Project Overview & Core Mission

### 1.1 The Challenge
Every harvesting cycle, millions of tonnes of agricultural residue (paddy straw, wheat straw, cotton stalk, bagasse, groundnut shells) are generated in agricultural belts. Because individual farmers have small scattered quantities and lack direct connections with industrial plants, the residue is often burned on the field (stubble burning) or dumped. This causes catastrophic air pollution ($PM_{2.5}$, smog), degrades soil organic matter, and wastes valuable bio-energy. Concurrently, industrial plants (paper mills, biomass energy plants, boilers, briquette makers) face severe shortages of aggregated biomass raw material.

### 1.2 The AgriWaste Exchange Solution
**AgriWaste Exchange** solves this via a structured **3-sided digital marketplace**:
1. **Farmers:** List surplus crop residue with expected price and pickup location, turning waste into immediate revenue.
2. **Industrial Buyers:** Post biomass procurement requirements, discover matching regional farmers, and execute purchase contracts.
3. **Transporters / Aggregators:** Receive automated haulage job assignments, manage rural transport fleets (tractors, mini-trucks, heavy haulers), and provide live shipment tracking.

---

## 2. Complete Screen-by-Screen UI & Feature Layout

The user interface is engineered mobile-first (`max-w-md mx-auto min-h-screen bg-slate-50`), providing the visual look, feel, and smoothness of a native mobile application.

```mermaid
graph TD
    AUTH["1. Clean Auth Screen (Sign In / Create Account)"]
    
    subgraph CoreShell ["Main Application Shell"]
        TOP["Sticky Top Bar (Avatar, Role Badge, Location, Profile Shortcut)"]
        DRAWER["Slide-Over Left Hamburger Drawer (☰) with Pulsing Badges"]
        VIEWS["Role-Specific Dashboards & Dynamic Action Views"]
        NAV["Sticky Bottom Navigation Bar"]
    end
    
    AUTH -->|Sign In / Register| CoreShell
    CoreShell -->|Farmer Role| FARMER["Farmer Dashboard & Residue Management"]
    CoreShell -->|Buyer Role| BUYER["Buyer Dashboard & Procurement Matcher"]
    CoreShell -->|Transporter Role| TRANS["Transporter Dashboard & Fleet Dispatch"]
```

---

### 2.1 Authentication Screen (`#view-auth`)
When opening the prototype, the user is presented with a **clean, distraction-free authentication card**:
- **Zero Pre-Filled Data:** All username, password, contact, and address fields start completely empty. No demo shortcuts, fake auto-logins, or pre-filled credentials exist.
- **Two Tab Views:**
  1. **Sign In:** Simple username/email/phone and password inputs with a green action button (*Sign In to Dashboard*).
  2. **Create Account:** Full onboarding form with role-specific profile builder.

#### Role-Specific Registration Fields:
- **Role Selector:** Three visual pill buttons (*Farmer*, *Industrial Buyer*, *Aggregator / Transporter*).
- **Universal Fields:** Full Name, Username, Phone Number (+91), Email (optional), Password.
- **Farmer Profile Fields:**
  - *Select Taluka / Area Dropdown:* (e.g. Sanand, Dholka, Mandal, Bardoli, Gondal).
  - *Farm Address Input:* Specific village or farm location.
  - *PIN Code Field:* Placed at the bottom of the form; **automatically detects and fills the exact 6-digit PIN code** as soon as the taluka is selected.
- **Industrial Buyer Profile Fields:**
  - *Select District Dropdown:* (Ahmedabad, Surat, Vadodara, Rajkot, Bhavnagar, Gandhinagar).
  - *Select Existing Industry / Factory Dropdown:* Shows existing biomass consumers in the selected city.
  - *Industry Type Dropdown:* Auto-fills based on industry (Food Processing, Paper Mills, Biomass Energy, Boilers, Bio-Pellets).
  - *Plant Delivery PIN Code:* Placed at the end; auto-filled based on the chosen factory address.
- **Aggregator / Transporter Profile Fields:**
  - *Vehicle Type Dropdown:* Select from *Tractor Trolley (High Payload Agro Transport)*, *Tata Ace / Chhota Hathi (Local Rural Carrier)*, *10-Ton Truck (Regional Highway Hauler)*, or *Multi-Axle Commercial Carrier*.
  - *Vehicle Registration Number Plate:* Text input for vehicle registration (e.g. `GJ-01-XX-9999`).
  - *Base Operating Area & Auto-Detected PIN Code*.

---

### 2.2 Top Header & Navigation Bar (`#top-bar`)
- **Hamburger Menu Trigger (`#farmer-hamburger-btn`):**
  - Left-hand `☰` button that slides open the full application drawer.
  - Features an **animated emerald pulsing dot** (`#top-drawer-badge-dot`) that glows whenever there is an unread match, pending offer, or transport assignment.
- **User Identity Pill:**
  - Circular avatar with role-specific icon (🌾 for Farmer, 🏭 for Buyer, 🚚 for Transporter).
  - User's display name and verified location badge (e.g. `📍 Sanand`).
  - Role badge tag (*Farmer*, *Buyer*, *Transporter*).
- **Profile Shortcut Button:** Direct one-click navigation to the user's account details, transaction history, and official receipts.

---

### 2.3 Slide-Over Hamburger Drawer (`#farmer-drawer`)
Accessible via the `☰` button from any screen:
- **Drawer Header:** Displays full user name, registered mobile, and verified role badge with a close button (`×`).
- **Menu Actions:**
  - 🏠 **Home Dashboard:** Main operational view.
  - 📋 **My Residue Listings / Requirements:** View active inventory or buying demands.
  - 🎯 **Best Matches:** Instant access to matching trade partners (features a **pulsing green notification circle** when new matches occur).
  - 📦 **Order History & Deals:** View ongoing and completed purchases.
  - 🚚 **Transport Logistics / Assigned Jobs:** For aggregators to view dispatch orders (features a **pulsing green notification circle** when jobs are dispatched).
  - 💰 **My Income & Earnings:** Detailed financial ledger showing revenue generated.
  - ⚠️ **Report Issue / Dispute:** Grievance ticketing modal.
  - 🚪 **Sign Out:** Secure one-tap logout that instantly purges credentials and clears all form fields for the next session.

---

### 2.4 Sticky Bottom Navigation Bar (`#bottom-nav`)
Contextual navigation bar fixed at the bottom with role-tailored shortcuts:
- **Farmer Tabs:**
  - 🏠 **Home:** Listings overview, active deals, and live shipment tracking.
  - ➕ **Add Residue:** Prominent raised button opening the listing creation modal.
  - 🎯 **Matches / Buyers:** Direct view of live buyer market demand.
  - 👤 **Profile:** Personal information and receipts.
- **Buyer Tabs:**
  - 🏠 **Home:** Active procurement requirements and pending negotiations.
  - ➕ **Post Req:** Raised button opening the procurement requirement modal.
  - 🎯 **Best Matches:** Regional suppliers with matching crop residues.
  - 👤 **Profile:** Factory details and delivery receipts.
- **Transporter Tabs:**
  - 🏠 **Home:** Fleet overview and active transport trips.
  - 📋 **Available Jobs:** Open haulage opportunities in the region.
  - 🚚 **Trip Tracker:** Live GPS / route milestone updater.
  - 👤 **Profile:** Vehicle details, fleet number plate, and transport earnings.

*(Note: Duplicate buttons like Assigned Jobs and Active Trips have been removed from the bottom bar to keep the footer uncluttered, residing exclusively in the dedicated slide-over menu).*

---

## 3. Detailed Feature Breakdown: How Every Feature Works

```mermaid
sequenceDiagram
    autonumber
    actor Farmer as 🌾 Farmer
    actor Buyer as 🏭 Buyer
    actor Transporter as 🚚 Transporter

    Note over Farmer,Transporter: 1. Clean Onboarding & Market Sourcing
    Farmer->>Farmer: Creates Account (PIN auto-detected via Taluka)
    Farmer->>Farmer: Adds Residue Listing (e.g. 10 Tonnes Rice Husk @ ₹1,500/T)
    
    Buyer->>Buyer: Creates Account (Selects Industry -> PIN auto-fills)
    Buyer->>Buyer: Posts Requirement (10 Tonnes Rice Husk @ ₹1,600/T)
    
    Note over Buyer: 2. Intelligent Matching & Offer Dispatch
    Buyer->>Buyer: 'Best Matches' menu lights up with pulsing dot
    Buyer->>Buyer: Opens Best Matches -> clicks 'Express Interest'
    Buyer-->>Farmer: Purchase Offer sent; button locks to '✅ Offer Sent'
    
    Note over Farmer: 3. Deal Confirmation
    Farmer->>Farmer: Sees Pending Offer -> clicks 'Accept Offer'
    Farmer-->>Transporter: Automated Transport Job Dispatched to Logistics Fleet
    
    Note over Transporter: 4. Logistics Haulage
    Transporter->>Transporter: 'Assigned Jobs' menu pulses with green dot
    Transporter->>Transporter: Accepts Transport Job (Assigns Vehicle Plate GJ-01-XX-9999)
    Transporter->>Transporter: Advances Trip Progress (0% -> 25% -> 50% -> 75% -> 100%)
    
    Note over Farmer,Buyer: Live Fleet Progress Bar syncs in real-time on Farmer & Buyer screens
    
    Note over Farmer,Transporter: 5. Completion, Receipt & Settlement
    Transporter->>Transporter: Confirms Final Unloading at Factory Gate
    Farmer->>Farmer: Official Printable Transaction Receipt generated; 'My Income' credited
    Buyer->>Buyer: Official Transaction Receipt generated; Delivery confirmed
    Transporter->>Transporter: Freight payout credited to earnings
```

---

### 3.1 Feature 1: Intelligent Residue Listing & Management (Farmer)
- **Modal Trigger:** Click `+ Add Residue` on the dashboard or bottom bar.
- **Inputs:**
  - *Crop Residue Type:* Quick-selection tags for Paddy Straw, Wheat Straw, Cotton Stalk, Sugarcane Bagasse, Rice Husk, Groundnut Shells, Mustard Stalk.
  - *Available Quantity:* Numeric input (Tonnes or Quintals).
  - *Expected Price:* Price in ₹ per Tonne.
  - *Farm / Pickup Location:* Choose Taluka or type specific village; the PIN code auto-resolves instantly.
- **System Action:** Validates data, appends listing to the reactive marketplace store, and triggers real-time matching with active buyer procurement orders. Displays a colorful success toast.

---

### 3.2 Feature 2: Industrial Procurement Sourcing (Buyer)
- **Modal Trigger:** Click `+ Post Requirement`.
- **Inputs:**
  - *Required Biomass Material:* Dropdown matching standard industrial biomass types.
  - *Target Volume (Tonnes):* Bulk requirements (e.g. 10T, 50T, 100T).
  - *Ceiling Price (₹/Tonne):* Maximum budget per tonne.
  - *Delivery Destination:* **Automatically pre-filled** with the plant address and PIN code entered during buyer registration.
- **System Action:** Broadcasts demand into the matching engine.

---

### 3.3 Feature 3: Real-Time Matching & Dynamic Highlighting
- **Matching Algorithm:**
  $$\text{Match Score} = f(\text{Material Compatibility}, \text{Price Feasibility}, \text{Geographic Proximity})$$
  - *Material Compatibility:* Exact match between residue type and buyer need.
  - *Price Feasibility:* Listing Price $\le$ Buyer Ceiling Price.
  - *Geographic Proximity:* Prioritizes talukas within the same district to minimize freight costs.
- **Visual Notification Badge:**
  - When a match is found, the **"Best Matches"** item in the drawer menu and the top hamburger button (`☰`) display a **pulsing emerald notification dot**.
  - **Intelligent Read Tracking:** When the buyer opens the "Best Matches" page, the system marks the notification as seen. Returning to the home screen leaves the menu clean, only re-pulsing if a *new* match or update occurs.

---

### 3.4 Feature 4: Direct Negotiation & "Express Interest" Flow
- In the "Best Matches" tab, the buyer reviews farmer cards with:
  - Material name, quantity, price, farmer name, village, and estimated haulage distance.
- **Sending the Offer:** Buyer clicks **"Express Interest"**:
  - The button immediately updates to **"✅ Offer Sent"** and becomes disabled to prevent duplicate submissions.
  - An animated green toast notification confirms: *"🎉 Purchase offer sent to Farmer! Awaiting confirmation."*
  - The transaction moves to `pending_farmer_approval`.

---

### 3.5 Feature 5: Farmer Deal Acceptance & Logistics Trigger
- Farmer logs in and sees an alert in **"Pending Purchase Offers"**:
  - Shows Buyer company name, offered rate per tonne, total payment amount, and delivery plant.
- Farmer clicks **"Accept Offer"**:
  - A clean confirmation popup appears: *"Offer Accepted! Transport job for Rice Husk (10 Tonnes) has been sent to Transporters/Aggregators."*
  - The order status switches to `confirmed`.
  - **Automatic Dispatch:** The platform immediately creates a corresponding `transport_job` with pickup (Farmer village) and drop-off (Buyer plant) coordinates.

---

### 3.6 Feature 6: Transporter Fleet Assignment & Acceptance
- Transporter logs into their account:
  - The **"Assigned Jobs"** menu option immediately lights up with a **pulsing emerald notification circle**.
- Transporter opens **"Assigned Jobs"**:
  - Card shows: *Farmer Name, Farm Location, Buyer Factory, Biomass Material, Weight (Tonnes), and Logistics Earnings (₹)*.
- Transporter clicks **"Accept Transport Job"**:
  - The transporter's verified **Vehicle Registration Number Plate** (e.g. `GJ-01-XX-9999`) and driver phone are mapped to the deal.
  - A colorful toast confirms: *"🎉 Transport Job Accepted! Live tracking is now active for Farmer & Buyer."*
  - The job moves to `in_transit`.

---

### 3.7 Feature 7: Multi-Party Live Shipment Tracking
- **Interactive Progress Controller (Transporter):**
  - Transporter can advance the trip milestones:
    - `0%`: Vehicle Dispatched to Farm
    - `25%`: Arrived at Farm & Loading Residue
    - `50%`: Residue Weighed & In Transit on Highway
    - `75%`: Arrived at Buyer Factory Gate
    - `100%`: Unloaded, Inspected & Delivery Confirmed
- **Synchronized Live Visibility (Farmer & Buyer):**
  - A dedicated **Live Tracking Card** appears on both Farmer and Buyer dashboards.
  - Displays: Vehicle Number Plate (`GJ-01-XX-9999`), Driver Contact, Material, and an **animated green progress bar** that updates synchronously.
  - Eliminates phone calls, coordination delays, and transit uncertainty.

---

### 3.8 Feature 8: Official Printable Transaction Receipt
Upon reaching 100% delivery confirmation, the platform automatically generates an **Official Printable Transaction Receipt** accessible in the Profile section of all three parties:
- **Receipt Header:** Official platform seal with unique Receipt Hash (`REC-AGRI-847291`).
- **Cryptographic QR Badge:** Authenticity verification symbol.
- **Parties Summary:**
  - *Supplier:* Farmer Name, Village, Taluka, District, PIN.
  - *Procuring Entity:* Buyer Company Name, Industry Sector, Factory Address, PIN.
  - *Logistics Carrier:* Transporter Name, Vehicle Type, Vehicle Number Plate (`GJ-01-XX-9999`).
- **Financial Settlement Schedule:**
  - Biomass Weight (Tonnes)
  - Agreed Price per Tonne (₹)
  - Gross Material Valuation (₹)
  - Logistics Haulage Fee (₹)
  - Platform Settlement Status: `PAID / ESCROW SETTLED`
- **One-Click Print:** Click **"Print / Save Receipt"** to open the browser/system print dialog and save as a formal PDF document.

---

### 3.9 Feature 9: Dynamic "My Income" Balance Ledger
- Located on the Farmer dashboard and Profile:
  - Automatically aggregates all delivered orders:
    $$\text{Total Earnings} = \sum (\text{Tonnage Delivered} \times \text{Agreed Price per Tonne})$$
  - Displays total revenue earned, total tonnes of agricultural waste prevented from burning, and estimated environmental carbon offset ($CO_2$ equivalent kg).

---

### 3.10 Feature 10: Custom Animated Toast Notification Engine (`showCustomToast`)
All actions utilize a custom floating toast framework instead of intrusive browser alert dialogs:
- Positioned floating at the top center with high `z-index` (`z-[9999]`).
- Bounces in smoothly (`translate-y-0 opacity-100`) and auto-fades after 3.2 seconds.
- Four distinct visual styles:
  - 🟢 **Success:** Emerald gradient badge with celebratory icon.
  - 🟡 **Warning:** Amber gradient badge with alert icon.
  - 🔵 **Info:** Blue gradient badge with info indicator.
  - 🔴 **Error:** Rose red gradient badge for form validation errors.

---

### 3.11 Feature 11: Grievance & Dispute Mediation System
- Triggered from the slide-over menu: **"Report Issue / Dispute"**.
- Allows filing tickets with category tags:
  - *Excess Moisture Content / Quality Mismatch*
  - *Weight Discrepancy at Industrial Weighbridge*
  - *Logistics Delay or Vehicle Breakdown*
- Submits an official incident ticket for administrative resolution.

---

## 4. Gujarat Geographic & Synthetic Industry Database

The prototype features an integrated synthetic database covering major industrial agricultural corridors in Gujarat:

### 4.1 Gujarat Districts, Biomass Hubs & Auto-Detected PINs
| District | Agricultural Taluka / Biomass Hub | Official PIN Code | Primary Crop Residues |
| :--- | :--- | :--- | :--- |
| **Ahmedabad** | Sanand (Agro & Biomass Sourcing Hub) | `382110` | Paddy Straw, Wheat Straw, Rice Husk |
| **Ahmedabad** | Dholka (Agricultural Belt) | `382225` | Paddy Straw, Rice Husk |
| **Ahmedabad** | Mandal (Cotton & Wheat Zone) | `382130` | Cotton Stalk, Wheat Straw |
| **Surat** | Bardoli (Sugarcane & Agro Hub) | `394601` | Sugarcane Bagasse, Cotton Stalk |
| **Surat** | Olpad (Paddy & Agricultural Zone) | `394540` | Paddy Straw, Rice Husk |
| **Surat** | Mandvi (Agro-Forestry & Biomass Belt) | `394160` | Sugarcane Bagasse, Cotton Stalk |
| **Vadodara** | Padra (Agro-Industrial Cluster) | `391440` | Cotton Stalk, Groundnut Shells |
| **Vadodara** | Karjan (Cotton Sourcing Depot) | `391240` | Cotton Stalk, Mustard Residue |
| **Rajkot** | Gondal (Groundnut & Agro Market Yard)| `360311` | Groundnut Shells, Cotton Stalk |
| **Rajkot** | Jetpur (Agro Processing Zone) | `360360` | Groundnut Shells, Cotton Stalk |
| **Bhavnagar**| Mahuva (Agro Dehydration & Biomass Hub)| `364290` | Groundnut Shells, Cotton Stalk |
| **Gandhinagar**| Mansa (Wheat & Mustard Agricultural Belt)| `382845` | Wheat Straw, Mustard Stalk |

### 4.2 Synthetic Industrial Factory Database (Gujarat)
| Factory / Plant Name | City / District | Industry Sector | PIN Code |
| :--- | :--- | :--- | :--- |
| **Gujarat Ambuja Exports (Biomass Starch Plant)** | Ahmedabad | Food Processing & Agro-Industries | `380009` |
| **Torrent Power Biomass Fuel Facility** | Ahmedabad | Biomass Energy & Power Plants | `382110` |
| **Nirma Ltd (Industrial Steam & Energy Plant)** | Ahmedabad | Chemical & Industrial Boilers | `382415` |
| **JK Paper Mills Ltd (Gujarat Sourcing Depot)** | Surat | Paper & Pulp Mills | `394601` |
| **Sumul Dairy Biomass Boiler Plant** | Surat | Dairy & Agro Processing | `395008` |
| **Adani Solar & Bio-Power Boiler Depot** | Surat | Biomass Energy & Power Plants | `394540` |
| **Reliance Industries Biomass Co-Firing Unit** | Vadodara | Chemical & Industrial Boilers | `391320` |
| **Apollo Biomass Pellets & Fuels** | Rajkot | Bio-Pellets & Briquettes | `360311` |

---

## 5. Technical Architecture & Clean State Launch

### 5.1 Dual-Engine Architecture
The prototype is architected with a **dual-layer engine**:
1. **Client-Side Reactive Store (`agriwaste_store_v20`):** Operates completely offline or on static web hosts (such as GitHub Pages) with zero latency. All listings, orders, notifications, and receipts persist reactively in browser storage.
2. **FastAPI Backend Bridge (`/api/v1`):** When hosted with the Python backend (`http://localhost:8000/api/v1`), the application seamlessly bridges to the SQLite database (`backend/agriwaste.db`) with JWT authentication.

### 5.2 Clean-Launch Guarantee
To ensure zero old test data, accounts, or prefilled text appear during live academic or industry presentations:
- **Version Key Guard (`agriwaste_fresh_launch_v20`):** Automatically clears `localStorage` upon initial load if an older version is detected.
- **Empty State Baseline:** Default users, listings, requirements, orders, and jobs initialize to `[]`.
- **Sign-Out Input Purge:** Whenever a user clicks "Sign Out", the application executes:
  ```javascript
  currentUser = null;
  authToken = null;
  localStorage.removeItem("agriwaste_current_user");
  localStorage.removeItem("agriwaste_jwt_token");
  // Wipes all input field values across Sign In and Registration forms
  ```

---

## 6. How to Run & Test the Application

### Option A: Open the Live Web Prototype
Open the official deployment in any modern browser (Chrome, Edge, Safari, Firefox) on mobile or desktop:
👉 **[https://manasvirachi647.github.io/AgriWaste/](https://manasvirachi647.github.io/AgriWaste/)**

### Option B: Run Locally via Python / Node
```bash
# Clone the repository
git clone https://github.com/manasvirachi647/AgriWaste.git
cd AgriWaste

# Option 1: Serve the web prototype directly
python -m http.server 8080 --directory docs
# Open http://localhost:8080

# Option 2: Run FastAPI Backend (Optional)
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Option C: Build Native Android APK (Capacitor)
```bash
cd capacitor_app
npm install
npx cap sync android
npx cap open android
# Build APK directly in Android Studio
```

---

## 7. Recommended 5-Minute Live Presentation Script

Follow this step-by-step walkthrough to demonstrate the full application lifecycle:

1. **Open the Live Link:**  
   Navigate to `https://manasvirachi647.github.io/AgriWaste/`. Show that the screen opens to a **clean Sign In screen** with zero prefilled text.
2. **Register Farmer (Mihan):**  
   Switch to *Create Account* $\rightarrow$ Select *Farmer* $\rightarrow$ Pick *Sanand* $\rightarrow$ Point out that the PIN (`382110`) **auto-fills instantly** $\rightarrow$ Click Register.
3. **Add Residue Listing:**  
   Click `+ Add Residue` $\rightarrow$ Add **10 Tonnes of Rice Husk** @ ₹1,500/Tonne $\rightarrow$ Click Publish $\rightarrow$ Highlight the green success toast.
4. **Register Industrial Buyer (Mihir):**  
   Click *Sign Out* (show that forms reset to empty) $\rightarrow$ Create Account as *Buyer* $\rightarrow$ Pick *Ahmedabad* and *Gujarat Ambuja Exports* $\rightarrow$ Show that Industry Type and PIN (`380009`) **auto-detect** $\rightarrow$ Sign In.
5. **Post Requirement & Match:**  
   Click `+ Post Requirement` for **10 Tonnes of Rice Husk** @ ₹1,600/Tonne max price $\rightarrow$ Publish $\rightarrow$ Point out the **pulsing green dot** on the *Best Matches* tab $\rightarrow$ Open *Best Matches* (dot disappears) $\rightarrow$ Click **"Express Interest"** $\rightarrow$ Button transforms to **"✅ Offer Sent"**.
6. **Farmer Accepts Offer:**  
   Sign back in as Farmer $\rightarrow$ View pending deal $\rightarrow$ Click **"Accept Offer"** $\rightarrow$ Show notification confirming a logistics job has been dispatched.
7. **Transporter Dispatches Fleet:**  
   Register/Sign in as Transporter (Abhishek) $\rightarrow$ Show vehicle plate `GJ-01-XX-9999` $\rightarrow$ Show pulsing dot on *Assigned Jobs* $\rightarrow$ Accept job $\rightarrow$ Step through the live trip tracker (0% to 100%).
8. **View Official Transaction Receipt & Income:**  
   Show the generated **Official Transaction Receipt** with QR seal, vehicle plate, and escrow breakdown $\rightarrow$ Click *Print / Save Receipt* $\rightarrow$ Check the Farmer's updated **"My Income"** card.

---
*AgriWaste Exchange — Turning Agricultural Residue into Rural Wealth and Clean Air.*
