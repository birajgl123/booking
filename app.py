import streamlit as st
import calendar
import json
import os
from datetime import date

# ===================== CALENDAR CONFIG =====================
calendar.setfirstweekday(calendar.SUNDAY)  # 🔥 CRITICAL FIX

APP_TITLE = "Meeting Room Booking"
OFFICE_START = 10
OFFICE_END = 18
DB_FILE = "bookings.json"

# ===================== STORAGE =====================
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

def month_key(y, m):
    return f"{y:04d}-{m:02d}"

def day_key(y, m, d):
    return f"{y:04d}-{m:02d}-{d:02d}"

def overlaps(existing, start, end):
    for b in existing:
        if not (end <= b["start"] or start >= b["end"]):
            return True
    return False

# ===================== STREAMLIT INIT =====================
st.set_page_config(page_title=APP_TITLE, layout="centered")
db = load_db()

today = date.today()

# -------- SINGLE SOURCE OF TRUTH --------
st.session_state.setdefault("year", today.year)
st.session_state.setdefault("month", today.month)
st.session_state.setdefault("day", today.day)

# URL → state sync (ONLY place)
qp = st.query_params
if "y" in qp:
    st.session_state.year = int(qp["y"])
if "m" in qp:
    st.session_state.month = int(qp["m"])
if "d" in qp:
    st.session_state.day = int(qp["d"])

year = int(st.session_state.year)
month = int(st.session_state.month)

# Clamp day correctly
_, last_day = calendar.monthrange(year, month)
st.session_state.day = min(int(st.session_state.day), last_day)
day = st.session_state.day

# DB keys
mkey = month_key(year, month)
db.setdefault(mkey, {})
dkey = day_key(year, month, day)
db[mkey].setdefault(dkey, [])

# ===================== CSS =====================
st.markdown("""
<style>
html, body, [class*="stApp"] {
  background: radial-gradient(circle at top, #0b1220, #020617);
  color: #e5e7eb;
}

.wrapper {
  max-width: 900px;
  margin: auto;
}

.title {
  font-size: 26px;
  font-weight: 900;
  margin-bottom: 12px;
}

.monthbar {
  display:flex;
  align-items:center;
  justify-content:space-between;
  padding: 14px 18px;
  border-radius: 18px;
  background: rgba(17,24,39,.55);
  border: 1px solid rgba(148,163,184,.12);
  margin-bottom: 16px;
}

.grid {
  display:grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 14px;
}

.weekday {
  text-align:center;
  font-size: 12px;
  font-weight: 800;
  color: #94a3b8;
}

.day, .empty {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 18px;
  display:flex;
  align-items:center;
  justify-content:center;
}

.day {
  background: rgba(30,41,59,.45);
  border: 1px solid rgba(148,163,184,.12);
  text-decoration:none !important;
  color: #e5e7eb !important;
  font-weight: 800;
  position: relative;
  transition: all .15s ease;
}

.day:hover {
  background: rgba(51,65,85,.6);
  border-color: rgba(59,130,246,.55);
  transform: translateY(-2px);
}

.selected {
  background: rgba(37,99,235,.95);
  border-color: rgba(96,165,250,.75);
  box-shadow: 0 0 0 4px rgba(37,99,235,.2);
}

.hasbooking::after {
  content:'';
  width:6px;
  height:6px;
  background:#f59e0b;
  border-radius:50%;
  position:absolute;
  bottom:10px;
}

.card {
  background: rgba(17,24,39,.55);
  border: 1px solid rgba(148,163,184,.12);
  border-radius: 18px;
  padding: 16px;
  margin-top: 16px;
}

.booking {
  background: rgba(30,41,59,.55);
  border: 1px solid rgba(148,163,184,.12);
  border-radius: 14px;
  padding: 12px;
  margin-bottom: 10px;
}

.time {
  font-size: 12px;
  font-weight: 800;
  color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

# ===================== NAV FUNCTIONS =====================
def prev_month():
    y, m = st.session_state.year, st.session_state.month
    if m == 1:
        y -= 1
        m = 12
    else:
        m -= 1
    st.session_state.year = y
    st.session_state.month = m

    _, ld = calendar.monthrange(y, m)
    st.session_state.day = min(st.session_state.day, ld)

    st.query_params.clear()
    st.query_params.update({"y": y, "m": m, "d": st.session_state.day})

def next_month():
    y, m = st.session_state.year, st.session_state.month
    if m == 12:
        y += 1
        m = 1
    else:
        m += 1
    st.session_state.year = y
    st.session_state.month = m

    _, ld = calendar.monthrange(y, m)
    st.session_state.day = min(st.session_state.day, ld)

    st.query_params.clear()
    st.query_params.update({"y": y, "m": m, "d": st.session_state.day})

# ===================== UI =====================
st.markdown("<div class='wrapper'>", unsafe_allow_html=True)
st.markdown(f"<div class='title'>🗓️ {APP_TITLE}</div>", unsafe_allow_html=True)

c1, c2, c3 = st.columns([1,3,1])
with c1:
    st.button("◀", on_click=prev_month, use_container_width=True)
with c2:
    st.markdown(f"<div class='monthbar'><b>{calendar.month_name[month]} {year}</b></div>", unsafe_allow_html=True)
with c3:
    st.button("▶", on_click=next_month, use_container_width=True)

# -------- CALENDAR (ONE HTML BLOCK) --------
html = ["<div class='card'>"]

# Weekdays
html.append("<div class='grid'>")
for w in ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]:
    html.append(f"<div class='weekday'>{w}</div>")
html.append("</div><br>")

# Days
html.append("<div class='grid'>")
for week in calendar.monthcalendar(year, month):
    for d in week:
        if d == 0:
            html.append("<div class='empty'></div>")
        else:
            classes = ["day"]
            if d == day:
                classes.append("selected")
            if db[mkey].get(day_key(year, month, d)):
                classes.append("hasbooking")
            html.append(
                f"<a class='{' '.join(classes)}' href='?y={year}&m={month}&d={d}'>{d}</a>"
            )
html.append("</div></div>")

st.markdown("".join(html), unsafe_allow_html=True)

# ===================== BOOKINGS =====================
st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader(f"Schedule — {calendar.month_name[month]} {day}")
st.caption("Office hours: 10:00 – 18:00")

bookings = sorted(db[mkey][dkey], key=lambda b: (b["start"], b["end"]))

if not bookings:
    st.info("No bookings for this date.")
else:
    for b in bookings:
        st.markdown(
            f"""
<div class="booking">
  <div class="time">{b['start']:02d}:00 – {b['end']:02d}:00</div>
  <b>{b['title']}</b><br>
  Booked by: {b['by']}
</div>
""",
            unsafe_allow_html=True
        )

st.divider()

# ===================== ADD BOOKING =====================
with st.form("add_booking"):
    by = st.text_input("Booked by")
    title = st.text_input("Meeting title")
    c1, c2 = st.columns(2)
    start = c1.selectbox("Start", range(OFFICE_START, OFFICE_END))
    end = c2.selectbox("End", range(OFFICE_START + 1, OFFICE_END + 1))
    submit = st.form_submit_button("Book Room")

    if submit:
        if not by or not title:
            st.error("All fields required.")
        elif start >= end:
            st.error("Invalid time range.")
        elif overlaps(db[mkey][dkey], start, end):
            st.error("Time overlaps existing booking.")
        else:
            db[mkey][dkey].append({
                "by": by,
                "title": title,
                "start": start,
                "end": end
            })
            save_db(db)
            st.success("Booking created.")
            st.rerun()

st.markdown("</div></div>", unsafe_allow_html=True)
