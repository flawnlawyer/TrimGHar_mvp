# ✦ Trimghar — Premium Barber Booking Platform

> "This MVP is not the dream. It is the weapon to test reality."

A full-stack barber booking MVP built with Flask, Jinja2, SQLite, and Tailwind CSS.
Dark luxury aesthetic, mobile-first design, zero bloat.

---

## ⚡ Quick Start

```bash
# 1. Clone / unzip the project
cd trimghar

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python app.py

# 4. Open in browser
http://localhost:5000
```

The database is created and seeded automatically on first run with 4 sample barbers.

---

## 🗺 Route Map

| Route | Method | Description |
|---|---|---|
| `/` | GET | Homepage with hero + featured barbers |
| `/barbers` | GET | All barbers — live search + price filter |
| `/barber/<id>` | GET | Full barber profile + services |
| `/book/<id>` | GET | Booking form with time slot picker |
| `/submit_booking` | POST | Save booking to DB → confirmation |
| `/admin` | GET | Dashboard: stats, all bookings, manage barbers |
| `/admin/add` | GET/POST | Add a new barber |
| `/admin/edit/<id>` | GET/POST | Edit existing barber + danger zone delete |
| `/admin/delete/<id>` | GET | Delete barber + their bookings |
| `/admin/update_status/<id>` | POST | Update booking status |
| `/admin/delete_booking/<id>` | GET | Delete a booking record |

---

## 🗄 Database Schema

```sql
-- Barbers
CREATE TABLE barbers (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  name      TEXT NOT NULL,
  services  TEXT NOT NULL,       -- Comma-separated
  price     TEXT NOT NULL,       -- e.g. "Rs. 350"
  image_url TEXT NOT NULL,
  bio       TEXT DEFAULT '...'
);

-- Bookings
CREATE TABLE bookings (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_name TEXT NOT NULL,
  phone         TEXT NOT NULL,
  barber_id     INTEGER NOT NULL,
  service       TEXT NOT NULL,
  time_slot     TEXT NOT NULL,
  status        TEXT DEFAULT 'pending',  -- pending | confirmed | cancelled
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (barber_id) REFERENCES barbers(id)
);
```

---

## 📁 Project Structure

```
trimghar/
├── app.py                   ← Flask app + all routes + DB logic
├── database.db              ← SQLite database (auto-created)
├── requirements.txt
├── README.md
├── static/
│   └── styles.css           ← Custom animations, scrollbar, effects
└── templates/
    ├── base.html            ← Layout, nav, footer, flash messages
    ├── index.html           ← Homepage hero, stats, featured barbers
    ├── barbers.html         ← Grid + live search + price filter
    ├── barber_detail.html   ← Full profile + sticky booking card
    ├── booking.html         ← Form with visual time slot picker
    ├── confirmation.html    ← Success page with booking summary
    ├── admin.html           ← Dashboard: stats, bookings, barbers
    ├── add_barber.html      ← Add form with live image preview
    ├── edit_barber.html     ← Edit form + danger zone
    └── 404.html             ← Custom error page
```

---

## 🎨 Design System

| Token | Value | Usage |
|---|---|---|
| `ink` | `#0e0e0e` | Page background |
| `charcoal` | `#1a1a1a` | Card backgrounds |
| `smoke` | `#2a2a2a` | Inputs, hover states |
| `ash` | `#3d3d3d` | Borders |
| `gold` | `#c9a84c` | Accent, CTAs, prices |
| `goldt` | `#e8c97a` | Gold hover |
| `cream` | `#f5f0e8` | Primary text |
| `parchment` | `#ede5d4` | Secondary text |

**Fonts:** Playfair Display (headings) · Crimson Text (body) · DM Sans (UI)

---

## ✅ Feature Checklist

- [x] Homepage with hero, stats, how-it-works, featured barbers
- [x] Barber listing with **live search** (name + service) and **price filter pills**
- [x] Barber profile with services grid and sticky booking card
- [x] Booking form with **visual time slot radio grid**
- [x] Booking confirmation page with summary card
- [x] Admin dashboard with stats (total barbers, bookings, pending)
- [x] Admin booking table with **inline status update** (pending/confirmed/cancelled)
- [x] Admin **delete booking** per row
- [x] Add barber form with **live image preview**
- [x] **Edit barber** form (pre-filled) with integrated delete danger zone
- [x] Delete barber + cascade delete their bookings
- [x] Custom **404 + 500** error pages
- [x] Mobile-first responsive design
- [x] Flash message system (auto-dismiss after 3.5s)
- [x] Confirmation dialogs before destructive actions

---

## 🚀 Next Steps (Post-MVP)

- Add date picker to booking (currently time-slot only)
- SMS confirmation via Twilio
- Admin login (Flask-Login)
- Barber availability calendar
- Customer booking history lookup by phone
