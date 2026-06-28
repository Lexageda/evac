# EvacuAI — Cebu Campus Evacuation System
### 10% Prototype · Flask + SQLite

---

## Quick Setup (5 steps)

```bash
# 1. Go into the project folder
cd evacuai

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
#    Windows:
venv\Scripts\activate
#    Mac/Linux:
source venv/bin/activate

# 4. Install Flask
pip install -r requirements.txt

# 5. Run the server
python app.py
```

Then open your browser at: **http://localhost:5000**

---

## Adding Your Campus Map SVG

1. Export your Tinkercad floor plan as `.svg`
2. Rename it `map.svg`
3. Drop it into `evacuai/static/map.svg`
4. Reload the student page — it appears automatically

---

## How the Prototype Works

### Accounts
- Register as **Student** or **Admin** on the landing page
- Separate dashboards load after login based on role

### Student → Admin (Student reports danger)
1. Student logs in → sees Campus Map page
2. Selects disaster type (Earthquake / Flood / Fire / General)
3. Fills in location + details → clicks **Send Alert to Everyone**
4. Alert appears instantly in the admin's Alert History feed
5. Admin's Student Hazard Reports panel also updates

### Admin → Students (Admin broadcasts official alert)
1. Admin logs in → sees Admin Dashboard
2. Selects disaster type → types evacuation instructions
3. Clicks **Broadcast Alert Now**
4. All student dashboards show the red banner within **5 seconds** (auto-poll)
5. Student feed updates with the alert card

### Student marks safe
- After evacuating, student clicks **I am Safe**
- Admin's Safety Monitor shows ✅ Safe next to that student's name

### Map path editor (Admin)
- Admin can toggle each stair/path between 🔵 Passable and 🔴 Blocked
- (Full SVG sync will connect to your map.svg element IDs in next build phase)

---

## File Structure

```
evacuai/
├── app.py            ← Flask routes
├── database.py       ← SQLite schema + helpers
├── evacuai.db        ← Created automatically on first run
├── requirements.txt
├── static/
│   ├── css/style.css
│   └── map.svg       ← PUT YOUR SVG HERE
└── templates/
    ├── index.html    ← Landing / login / register
    ├── student.html  ← Student dashboard
    └── admin.html    ← Admin dashboard
```

---

## API Endpoints

| Method | Route | Who | What |
|--------|-------|-----|------|
| POST | /api/register | Public | Create account |
| POST | /api/login | Public | Log in |
| POST | /api/logout | Any | Log out |
| GET | /api/alerts | Any | Fetch all alerts |
| POST | /api/alerts | Student or Admin | Send alert |
| GET | /api/reports | Admin | View hazard reports |
| POST | /api/reports | Student | File a report |
| POST | /api/safe | Student | Mark self as safe |
| GET | /api/safety | Admin | View all student safety statuses |
