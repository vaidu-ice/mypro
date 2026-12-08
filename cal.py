"""cal.py - Cutie BMI Calculator with a private admin area.

Run with:  streamlit run cal.py

Visitors   : enter name, birthdate, gender, height, weight -> BMI + personal dashboard.
             They never see anyone else's data.
Admin      : logs in on the 🔒 Admin tab (username + password) to view, edit,
             delete and download all saved records.
"""
from datetime import date

import pandas as pd
import streamlit as st

import auth
import database
from advice import ADVICE, AGE_NOTE, GENDER_NOTE
from logic import calc_age, calc_bmi, get_category, healthy_range

st.set_page_config(page_title="Cutie BMI Calculator", page_icon="🌸", layout="centered")
database.init_db()


def _secret_admin():
    """(username, password) from .streamlit/secrets.toml / the host's Secrets box, else None."""
    try:
        return str(st.secrets["admin"]["username"]), str(st.secrets["admin"]["password"])
    except Exception:
        return None


SECRET_ADMIN = _secret_admin()
if SECRET_ADMIN and st.session_state.get("_synced") != SECRET_ADMIN:
    _err = auth.sync_from_secrets(*SECRET_ADMIN)
    if _err:
        st.error(f"Admin secret problem: {_err}")
    else:
        st.session_state["_synced"] = SECRET_ADMIN

MIN_BIRTH = date(1920, 1, 1)
GENDERS = ["Female", "Male", "Other"]

# ---------------------------------------------------------------- theme
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(160deg, #FFF0F5 0%, #F3E8FF 100%); }
    h1, h2, h3, h4, h5, label, li, ol, ul { color: #5A4A6A !important; }
    [data-testid="stMarkdownContainer"] p:not(.title):not(.subtitle):not(.bmi-number):not(.bmi-cat) {
        color: #5A4A6A !important;
    }
    [data-testid="stMetric"] *, [data-testid="stCaptionContainer"] *,
    button[data-baseweb="tab"] p, [data-testid="stRadio"] *, [data-testid="stCheckbox"] * {
        color: #5A4A6A !important;
    }
    div[data-testid="stAlert"] { background: #FFFFFF !important; border: 2px solid #B79CED; }
    div[data-testid="stAlert"] * { color: #5A4A6A !important; }
    input, textarea { color: #5A4A6A !important; background: #FFF7FB !important; }
    .title { text-align:center; color:#E86A92; font-size:2.4rem; font-weight:800; margin-bottom:0; }
    .subtitle { text-align:center; color:#8B7A9B; margin-bottom:1.5rem; }
    .result-card {
        background:white; border-radius:22px; padding:22px; text-align:center;
        border:3px solid #B79CED; box-shadow:0 6px 18px rgba(183,156,237,.35); margin-top:12px;
    }
    .bmi-number { font-size:3rem; font-weight:800; margin:0; }
    .bmi-cat { font-size:1.4rem; font-weight:700; margin:0; }
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button,
    div[data-testid="stDownloadButton"] > button {
        background:#FF8FB1; color:white; border:none; border-radius:999px;
        padding:.5rem 1.6rem; font-weight:700;
    }
    div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover,
    div[data-testid="stDownloadButton"] > button:hover { background:#E86A92; color:white; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- session state
for key, default in {"page": "calculator", "last": None, "is_admin": False,
                     "admin_user": "", "my_ids": []}.items():
    st.session_state.setdefault(key, default)


def _parse_date(text):
    try:
        return date.fromisoformat(text) if text else None
    except ValueError:
        return None


def _result_from(name, gender, birthdate, weight, height):
    bmi = calc_bmi(weight, height)
    category, emoji, color = get_category(bmi)
    return {"name": name.strip(), "gender": gender, "birthdate": birthdate,
            "age": calc_age(birthdate) if birthdate else None,
            "weight": weight, "height": height,
            "bmi": bmi, "category": category, "emoji": emoji, "color": color}


# ---------------------------------------------------------------- dashboard
def _bmi_scale(bmi, color):
    pos = max(0.0, min(100.0, (bmi - 10) / 30 * 100))
    st.markdown(
        f"""
        <div style="margin:10px 0 4px 0; position:relative;">
          <div style="height:16px; border-radius:999px;
            background:linear-gradient(to right,#74B9FF 0%,#74B9FF 28%,#55C595 28%,#55C595 50%,
            #FFB347 50%,#FFB347 66%,#FF6B6B 66%,#FF6B6B 100%);"></div>
          <div style="position:absolute; left:calc({pos}% - 9px); top:-5px; width:18px; height:26px;
            border-radius:9px; background:white; border:3px solid {color};"></div>
        </div>
        <div style="display:flex; justify-content:space-between; font-size:.75rem; color:#8B7A9B;">
          <span>Under</span><span>Healthy</span><span>Over</span><span>Obese</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _section(title, items):
    st.markdown(f"#### {title}")
    for item in items:
        st.markdown(f"- {item}")


def render_dashboard(last, history):
    """history = list of saved rows (database column order) shown as a progress chart."""
    category, bmi, weight = last["category"], last["bmi"], last["weight"]
    advice = ADVICE[category]

    if st.button("⬅️ Back"):
        st.session_state["page"] = "calculator"
        st.rerun()

    st.markdown(
        f'<p class="title">🌿 {last["name"] or "Your"}\'s Health Dashboard</p>'
        f'<p class="subtitle">{advice["headline"]}</p>',
        unsafe_allow_html=True,
    )

    low, high = healthy_range(last["height"])
    if weight < low:
        goal_label, goal_value = "To gain", f"+{round(low - weight, 1)} kg"
    elif weight > high:
        goal_label, goal_value = "To lose", f"-{round(weight - high, 1)} kg"
    else:
        goal_label, goal_value = "Goal", "Maintain ✅"

    c1, c2, c3 = st.columns(3)
    c1.metric("Your BMI", bmi)
    c2.metric("Category", f"{last['emoji']} {category}")
    c3.metric(goal_label, goal_value)
    if last.get("age") is not None:
        st.caption(f"Age: **{last['age']} years**")
    st.caption(f"Healthy weight range for your height: **{low} - {high} kg** (you are {weight} kg).")
    _bmi_scale(bmi, last["color"])

    age = last.get("age")
    if age is not None and age < 18:
        st.warning(AGE_NOTE["child"])
    elif age is not None and age >= 60:
        st.info(AGE_NOTE["senior"])
    if last.get("gender") in GENDER_NOTE:
        st.info(GENDER_NOTE[last["gender"]])

    st.divider()
    t1, t2, t3, t4 = st.tabs(["🥗 Eat", "🏃 Move", "🌙 Habits", "📅 Weekly plan"])
    with t1:
        _section("What to eat", advice["eat"])
    with t2:
        _section("How to move", advice["move"])
    with t3:
        _section("Daily habits", advice["habits"])
    with t4:
        st.markdown("#### Your 7-day starter plan")
        st.dataframe(pd.DataFrame(advice["week"], columns=["Day", "Focus"]), hide_index=True)

    st.warning(f"🩺 **When to see a doctor:** {advice['doctor']}")

    if len(history) >= 2:
        st.divider()
        st.markdown("#### 📈 BMI progress")
        hist = pd.DataFrame(history, columns=database.RECORD_COLS)
        st.line_chart(hist["BMI"].reset_index(drop=True))

    st.caption("This is general wellness information, not medical advice. BMI doesn't tell the "
               "whole story (for example muscle mass). Talk to a doctor or dietitian for advice "
               "that fits you.")


if st.session_state["page"] == "dashboard" and st.session_state["last"]:
    render_dashboard(st.session_state["last"], st.session_state.get("history", []))
    st.stop()

# ---------------------------------------------------------------- header + tabs
st.markdown('<p class="title">🌸 BMI Calculator 🌸</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">let\'s check in with your health ✨</p>', unsafe_allow_html=True)

tab_calc, tab_admin = st.tabs(["💖 Calculator", "🔒 Admin"])

# ================================================================ CALCULATOR (everyone)
with tab_calc:
    with st.form("bmi_form"):
        name = st.text_input("Your name 🐱")
        gender = st.radio("Gender 💫", GENDERS, horizontal=True)
        birthdate = st.date_input("Birthdate 🎂", value=date(2002, 1, 1), min_value=MIN_BIRTH,
                                  max_value=date.today(), format="DD/MM/YYYY")
        col1, col2 = st.columns(2)
        weight = col1.number_input("Weight (kg) ⚖️", min_value=1.0, max_value=500.0,
                                   value=60.0, step=0.5)
        height = col2.number_input("Height (cm) 📏", min_value=30.0, max_value=272.0,
                                   value=165.0, step=0.5)
        calc_clicked = st.form_submit_button("Calculate 💖")

    if calc_clicked:
        if not name.strip():
            st.warning("Please enter your name 🐱")
        elif calc_age(birthdate) < 2:
            st.warning("BMI isn't meaningful for children under 2. Please ask a doctor 🩺")
        else:
            res = _result_from(name, gender, birthdate, weight, height)
            # saved for the admin only; the visitor never gets a way to browse the table
            rid = database.add_record(res["name"], gender, birthdate, weight, height,
                                      res["bmi"], res["category"])
            st.session_state["my_ids"].append(rid)
            st.session_state["last"] = res

    last = st.session_state["last"]
    if last:
        st.markdown(
            f"""
            <div class="result-card">
                <p class="bmi-number" style="color:{last['color']}">BMI: {last['bmi']}</p>
                <p class="bmi-cat" style="color:{last['color']}">
                    {last['emoji']} {last['category']} {last['emoji']}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("Solution 🌿"):
            # a visitor's chart uses only the results from THIS visit
            st.session_state["history"] = database.get_records_by_ids(st.session_state["my_ids"])
            st.session_state["page"] = "dashboard"
            st.rerun()
    st.caption("🔒 Your result is stored privately. Only the admin can see saved records.")

# ================================================================ ADMIN
with tab_admin:
    if not database.admin_exists():
        # only reachable when no secret admin is configured (local use)
        st.subheader("🌷 First-time setup")
        st.info("No admin account yet. Create one now. Remember the password; "
                "it is stored only as a secure hash and cannot be shown again.")
        with st.form("setup_form"):
            u = st.text_input("Choose an admin username")
            p1 = st.text_input("Choose a password", type="password")
            p2 = st.text_input("Repeat the password", type="password")
            ok = st.form_submit_button("Create admin 🔐")
        if ok:
            if p1 != p2:
                st.error("The two passwords don't match.")
            else:
                err = auth.create_admin(u, p1)
                if err:
                    st.error(err)
                else:
                    st.success("Admin created! Now log in 🎉")
                    st.rerun()

    elif not st.session_state["is_admin"]:
        st.subheader("🔒 Admin login")
        st.caption("Only the admin can see saved data.")
        with st.form("login_form"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            go = st.form_submit_button("Log in 🔑")
        if go:
            ok, msg = auth.check_login(u, p)
            if ok:
                st.session_state["is_admin"] = True
                st.session_state["admin_user"] = u.strip()
                st.rerun()
            else:
                st.error(msg)

    else:
        top1, top2 = st.columns([3, 1])
        top1.subheader(f"👑 Welcome, {st.session_state['admin_user']}")
        if top2.button("Log out"):
            st.session_state["is_admin"] = False
            st.session_state["admin_user"] = ""
            st.rerun()

        sub_rec, sub_sum, sub_acc = st.tabs(["📖 Records", "📊 Summary", "⚙️ Account"])

        rows = database.get_records()
        df = pd.DataFrame(rows, columns=database.RECORD_COLS)
        df.insert(4, "Age", [calc_age(d) if (d := _parse_date(b)) else None
                             for b in df["Birthdate"]])
        df["Birthdate"] = df["Birthdate"].fillna("-")

        # ---------- records
        with sub_rec:
            if df.empty:
                st.info("No records yet 🌼")
            else:
                st.caption("👆 Click a row to select it.")
                selected_pos = None
                try:
                    event = st.dataframe(df, hide_index=True, on_select="rerun",
                                         selection_mode="single-row")
                    if event.selection.rows:
                        selected_pos = event.selection.rows[0]
                except TypeError:  # older Streamlit: choose by ID instead
                    st.dataframe(df, hide_index=True)
                    pick = st.selectbox("Choose a record (ID)", df["ID"].tolist(), key="pick_id")
                    selected_pos = df.index[df["ID"] == pick][0]

                if selected_pos is not None:
                    row = df.iloc[selected_pos]
                    rid = int(row["ID"])
                    bdate = _parse_date(rows[selected_pos][3])

                    if st.button(f"View dashboard for {row['Name']} 🌿"):
                        res = _result_from(str(row["Name"]), str(row["Gender"]), bdate,
                                           float(row["Weight (kg)"]), float(row["Height (cm)"]))
                        st.session_state["last"] = res
                        st.session_state["history"] = database.get_history(
                            str(row["Name"]), rows[selected_pos][3])
                        st.session_state["page"] = "dashboard"
                        st.rerun()

                    with st.expander(f"✏️ Edit record #{rid}"):
                        if bdate is None:
                            st.caption("This old record has no birthdate. Pick one if you know it.")
                        with st.form(f"edit_form_{rid}"):
                            e_name = st.text_input("Name", value=str(row["Name"]), key=f"en_{rid}")
                            cur = str(row["Gender"])
                            e_gender = st.radio("Gender", GENDERS,
                                                index=GENDERS.index(cur) if cur in GENDERS else 2,
                                                horizontal=True, key=f"eg_{rid}")
                            e_birth = st.date_input("Birthdate", value=bdate or date(2002, 1, 1),
                                                    min_value=MIN_BIRTH, max_value=date.today(),
                                                    format="DD/MM/YYYY", key=f"eb_{rid}")
                            ec1, ec2 = st.columns(2)
                            e_w = ec1.number_input("Weight (kg)", 1.0, 500.0,
                                                   float(row["Weight (kg)"]), 0.5, key=f"ew_{rid}")
                            e_h = ec2.number_input("Height (cm)", 30.0, 272.0,
                                                   float(row["Height (cm)"]), 0.5, key=f"eh_{rid}")
                            save_edit = st.form_submit_button("Save changes 💾")
                        if save_edit:
                            if not e_name.strip():
                                st.warning("Name can't be empty 🐱")
                            else:
                                new_bmi = calc_bmi(e_w, e_h)
                                database.update_record(rid, e_name.strip(), e_gender, e_birth,
                                                       e_w, e_h, new_bmi, get_category(new_bmi)[0])
                                st.success("Record updated! 🎉")
                                st.rerun()

                st.download_button("Download as CSV ⬇️", df.to_csv(index=False).encode("utf-8"),
                                   file_name="bmi_records.csv", mime="text/csv")
                st.divider()
                ca, cb = st.columns(2)
                with ca:
                    del_id = st.selectbox("Delete a record (ID)", df["ID"].tolist())
                    if st.button("Delete selected 🗑️"):
                        database.delete_record(int(del_id))
                        st.rerun()
                with cb:
                    sure = st.checkbox("Yes, delete ALL records")
                    if st.button("Clear all 🧹"):
                        if sure:
                            database.clear_all()
                            st.rerun()
                        else:
                            st.warning("Tick the box first to confirm.")

        # ---------- summary
        with sub_sum:
            if df.empty:
                st.info("No records yet 🌼")
            else:
                m1, m2, m3 = st.columns(3)
                m1.metric("Total records", len(df))
                m2.metric("Average BMI", round(df["BMI"].mean(), 1))
                m3.metric("People", df["Name"].str.lower().str.strip().nunique())
                st.markdown("#### Records per category")
                counts = (df["Category"].value_counts()
                          .reindex(["Underweight", "Healthy", "Overweight", "Obese"], fill_value=0))
                st.bar_chart(counts)

        # ---------- account
        with sub_acc:
            st.markdown("#### Change password")
            if SECRET_ADMIN:
                st.info("The admin login is set in the app's Secrets settings. "
                        "Change it there, then reboot the app.")
            with st.form("pw_form"):
                n1 = st.text_input("New password", type="password")
                n2 = st.text_input("Repeat new password", type="password")
                chg = st.form_submit_button("Change password 🔐")
            if chg and SECRET_ADMIN:
                st.warning("Please change the password in Secrets instead.")
            elif chg:
                if n1 != n2:
                    st.error("The two passwords don't match.")
                else:
                    err = auth.create_admin(st.session_state["admin_user"], n1)
                    st.error(err) if err else st.success("Password changed ✅")
