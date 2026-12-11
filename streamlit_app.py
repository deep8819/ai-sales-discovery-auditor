import streamlit as st
from snowflake.snowpark.context import get_active_session
import uuid
import json
import time
import _snowflake
import requests

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Pramāṇa · Discovery",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─────────────────────────────────────────────
# SNOWFLAKE SESSION
# ─────────────────────────────────────────────
session = get_active_session()

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def esc(s: str) -> str:
    return str(s).replace("'", "''").replace("\\", "\\\\")

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
for k, v in {
    "session_id": None,
    "prospect_name": "",
    "company": "",
    "problems": [],
    "view": "capture",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #0D1117; color: #E6EDF3; }
    [data-testid="stHeader"] { background: transparent; }
    section[data-testid="stSidebar"] { display: none; }

    h1, h2, h3 { color: #E6EDF3 !important; font-family: 'Inter', sans-serif; }
    p, label, div { color: #C9D1D9 !important; }

    /* Fix Streamlit alert boxes */
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] div,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] { color: #1a3a1a !important; }

    /* Input fields */
    textarea, input[type="text"] {
        background-color: #161B22 !important;
        border: 1px solid #30363D !important;
        color: #E6EDF3 !important;
        border-radius: 8px !important;
        caret-color: #29B5E8 !important;
    }
    textarea:focus, input[type="text"]:focus {
        border-color: #29B5E8 !important;
        box-shadow: 0 0 0 2px rgba(41,181,232,0.15) !important;
        caret-color: #29B5E8 !important;
    }

    /* Primary button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #29B5E8, #1a8ab5) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.4rem !important;
    }
    .stButton > button[kind="primary"]:hover { opacity: 0.85 !important; }

    /* Secondary button */
    .stButton > button {
        background: #21262D !important;
        color: #C9D1D9 !important;
        border: 1px solid #30363D !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
    }
    .stButton > button:hover { border-color: #29B5E8 !important; color: #29B5E8 !important; }

    /* Selectbox */
    [data-baseweb="select"] > div {
        background-color: #161B22 !important;
        border: 1px solid #30363D !important;
        border-radius: 8px !important;
        color: #E6EDF3 !important;
    }

    /* Evidence cards */
    .evidence-card {
        background: #161B22;
        border: 1px solid #30363D;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
    }
    .evidence-card:hover { border-color: #29B5E8; }
    .problem-title { font-size: 0.95rem; font-weight: 600; color: #E6EDF3 !important; margin-bottom: 0.6rem; }

    /* Tags */
    .tag { display: inline-block; font-size: 0.72rem; font-weight: 600; border-radius: 20px; padding: 2px 10px; margin: 2px 3px 2px 0; }
    .tag-impact { background: rgba(41,181,232,0.12); color: #29B5E8 !important; border: 1px solid rgba(41,181,232,0.3); }
    .tag-rc { background: rgba(139,92,246,0.12); color: #a78bfa !important; border: 1px solid rgba(139,92,246,0.3); }
    .tag-label { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; margin-top: 8px; }
    .tag-label-impact { color: #29B5E8 !important; }
    .tag-label-rc { color: #a78bfa !important; }

    /* Session banner */
    .session-banner {
        background: rgba(41,181,232,0.08);
        border: 1px solid rgba(41,181,232,0.25);
        border-radius: 10px;
        padding: 0.75rem 1.2rem;
        margin-bottom: 1.5rem;
        font-size: 0.9rem;
        color: #29B5E8 !important;
    }

    /* Divider */
    hr { border-color: #21262D !important; margin: 1.5rem 0; }

    /* Metric box */
    .metric-box { background: #161B22; border: 1px solid #30363D; border-radius: 10px; padding: 0.9rem 1rem; text-align: center; margin-bottom: 0.5rem; }
    .metric-num { font-size: 2rem; font-weight: 700; color: #29B5E8 !important; line-height: 1; }
    .metric-label { font-size: 0.75rem; color: #8B949E !important; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.04em; }

    /* Empty state */
    .empty-state { text-align: center; padding: 2.5rem 1rem; color: #484F58 !important; border: 1px dashed #21262D; border-radius: 12px; }
    .empty-state-icon { font-size: 2rem; margin-bottom: 0.5rem; }

    /* Status button states */
    .status-pending {
        background: #21262D; border: 1px solid #30363D; border-radius: 10px;
        padding: 1rem 1.5rem; text-align: center; color: #8B949E !important;
        font-size: 0.9rem; font-weight: 500;
    }
    .status-processing {
        background: rgba(41,181,232,0.1); border: 1px solid rgba(41,181,232,0.35);
        border-radius: 10px; padding: 1rem 1.5rem; text-align: center;
        color: #29B5E8 !important; font-size: 0.9rem; font-weight: 600;
        animation: breathe 2s ease-in-out infinite;
    }
    @keyframes breathe {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }
    .status-recording {
        background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.35);
        border-radius: 10px; padding: 1rem 1.5rem; text-align: center;
        color: #f87171 !important; font-size: 0.9rem; font-weight: 600;
        animation: breathe 2s ease-in-out infinite;
    }
    .status-complete {
        background: rgba(34,197,94,0.1); border: 1px solid rgba(34,197,94,0.35);
        border-radius: 10px; padding: 1rem 1.5rem; text-align: center;
        font-size: 0.9rem; font-weight: 700;
        animation: pulse-green 2s ease-in-out infinite;
    }
    @keyframes pulse-green {
        0%, 100% { box-shadow: 0 0 0 0 rgba(34,197,94,0.3); }
        50% { box-shadow: 0 0 0 8px rgba(34,197,94,0); }
    }

    .badge { display: inline-flex; align-items: center; gap: 4px; padding: 2px 8px; border-radius: 5px; font-size: 0.72rem; font-weight: 700; }
    .badge-confirmed { background: rgba(34,197,94,0.15); color: #4ade80 !important; border: 1px solid rgba(34,197,94,0.3); }
    .badge-hypothesis { background: rgba(251,191,36,0.15); color: #fbbf24 !important; border: 1px solid rgba(251,191,36,0.3); }
    .badge-missing { background: rgba(239,68,68,0.15); color: #f87171 !important; border: 1px solid rgba(239,68,68,0.3); }

    .question-card {
        background: rgba(37,99,235,0.06); border: 1px solid rgba(37,99,235,0.2);
        border-radius: 10px; padding: 0.9rem 1.1rem; margin-bottom: 0.7rem;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# EVALUATION FUNCTIONS
# ─────────────────────────────────────────────
def get_evaluation_status():
    if not st.session_state.session_id:
        return "PENDING"
    rows = session.sql(f"""
        SELECT COALESCE(evaluation_status, 'PENDING') AS status
        FROM AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
        WHERE session_id = '{st.session_state.session_id}'
    """).collect()
    return rows[0]['STATUS'] if rows else 'PENDING'


def get_transcript_from_db() -> str:
    rows = session.sql(f"""
        SELECT transcript_text
        FROM AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
        WHERE session_id = '{st.session_state.session_id}'
    """).collect()
    if rows and rows[0]['TRANSCRIPT_TEXT']:
        return rows[0]['TRANSCRIPT_TEXT']
    return None


def create_recall_bot(meeting_url: str) -> str:
    try:
        recall_api_key = _snowflake.get_generic_secret_string('recall_key')
        resp = requests.post(
            "https://ap-northeast-1.recall.ai/api/v1/bot/",
            headers={
                "Authorization": f"Token {recall_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "meeting_url": meeting_url,
                "bot_name": "Pramana",
                "metadata": {"session_id": st.session_state.session_id}
            }
        )
        if resp.status_code == 201:
            bot_id = resp.json().get("id")
            session.sql(f"""
                UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
                SET bot_id = '{esc(bot_id)}'
                WHERE session_id = '{st.session_state.session_id}'
            """).collect()
            return bot_id
        else:
            st.error(f"Recall.ai error {resp.status_code}: {resp.text}")
            return None
    except Exception as e:
        st.error(f"Failed to start recording: {e}")
        return None


def run_evaluation(transcript_text: str = None) -> bool:
    # ── Reload session context from Snowflake if page was refreshed ──
    if not st.session_state.prospect_name or not st.session_state.company:
        meta_rows = session.sql(f"""
            SELECT prospect_name, company
            FROM AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()
        if meta_rows:
            st.session_state.prospect_name = meta_rows[0]['PROSPECT_NAME']
            st.session_state.company       = meta_rows[0]['COMPANY']

    if not st.session_state.problems:
        prob_rows = session.sql(f"""
            SELECT p.problem_id, p.problem_text,
                   ARRAY_AGG(DISTINCT i.impact_text)     AS impacts,
                   ARRAY_AGG(DISTINCT r.root_cause_text) AS root_causes
            FROM AI_DISCOVERY_DEMO.DEMO.BUSINESS_PROBLEM p
            LEFT JOIN AI_DISCOVERY_DEMO.DEMO.IMPACT      i ON i.problem_id = p.problem_id
            LEFT JOIN AI_DISCOVERY_DEMO.DEMO.ROOT_CAUSE  r ON r.problem_id = p.problem_id
            WHERE p.session_id = '{st.session_state.session_id}'
            GROUP BY p.problem_id, p.problem_text
        """).collect()
        st.session_state.problems = [
            {
                "problem_id":   row['PROBLEM_ID'],
                "problem_text": row['PROBLEM_TEXT'],
                "impacts":      [x for x in (row['IMPACTS']     or []) if x],
                "root_causes":  [x for x in (row['ROOT_CAUSES'] or []) if x],
            }
            for row in prob_rows
        ]

    if transcript_text is None:
        transcript_text = get_transcript_from_db()
        if not transcript_text:
            st.error("No transcript found in Snowflake. Paste one manually.")
            return False
        session.sql(f"""
            UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            SET evaluation_status = 'PROCESSING'
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()
    else:
        session.sql(f"""
            UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            SET evaluation_status = 'PROCESSING',
                transcript_text = '{esc(transcript_text)}'
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()

    prompt_rows = session.sql("""
        SELECT PROMPT_TEXT
        FROM AI_DISCOVERY_DEMO.DEMO.EVALUATOR_PROMPT
        WHERE IS_ACTIVE = TRUE
        ORDER BY CREATED_AT DESC
        LIMIT 1
    """).collect()

    if not prompt_rows:
        st.error("No active evaluator prompt found in AI_DISCOVERY_DEMO.DEMO.EVALUATOR_PROMPT.")
        session.sql(f"""
            UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            SET evaluation_status = 'PENDING'
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()
        return False

    prompt_text = prompt_rows[0]['PROMPT_TEXT']

    pic_lines = ["COMPANY PIC (agreed live with customer before the call):\n"]
    for i, p in enumerate(st.session_state.problems, 1):
        pic_lines.append(f"Business Problem {i}: {p['problem_text']}")
        if p['impacts']:
            pic_lines.append("  Agreed Impacts:")
            for imp in p['impacts']:
                pic_lines.append(f"    - {imp}")
        if p['root_causes']:
            pic_lines.append("  Agreed Root Causes:")
            for rc in p['root_causes']:
                pic_lines.append(f"    - {rc}")
        pic_lines.append("")
    pic_context = "\n".join(pic_lines)

    user_content = (
        f"{pic_context}\n"
        f"PROSPECT: {st.session_state.prospect_name}\n"
        f"COMPANY: {st.session_state.company}\n\n"
        "IMPORTANT: In the transcript below, determine who is the sales "
        "representative and who is the prospect/customer from context. "
        "Only count a PIC item as CONFIRMED if the prospect/customer "
        "explicitly stated or confirmed it. Sales representative statements "
        "do not count as customer evidence unless the customer confirms them.\n\n"
        f"DISCOVERY TRANSCRIPT:\n{transcript_text}\n\n"
        "Evaluate the transcript against the PIC above and return ONLY valid JSON."
    )

    session.sql("""
        CREATE TABLE IF NOT EXISTS AI_DISCOVERY_DEMO.DEMO.EVAL_INPUT (
            eval_id     VARCHAR,
            sys_prompt  VARCHAR,
            usr_content VARCHAR
        )
    """).collect()

    eval_id = str(uuid.uuid4())
    session.sql(f"""
        INSERT INTO AI_DISCOVERY_DEMO.DEMO.EVAL_INPUT VALUES (
            '{eval_id}',
            '{esc(prompt_text)}',
            '{esc(user_content)}'
        )
    """).collect()

    try:
        result = session.sql(f"""
            SELECT SNOWFLAKE.CORTEX.COMPLETE(
                'claude-sonnet-4-6',
                sys_prompt || '\n\n' || usr_content
            )::VARCHAR AS response
            FROM AI_DISCOVERY_DEMO.DEMO.EVAL_INPUT
            WHERE eval_id = '{eval_id}'
        """).collect()

        raw = result[0]['RESPONSE']

        if not raw or not raw.strip():
            raise ValueError("Cortex returned an empty response. Try again.")

        inner_text = raw.strip()
        try:
            outer = json.loads(raw)
            if isinstance(outer, dict) and 'choices' in outer:
                inner_text = outer['choices'][0].get('messages', raw)
        except Exception:
            pass

        inner_text = inner_text.strip()
        if inner_text.startswith("```"):
            parts = inner_text.split("```")
            for part in parts:
                part = part.strip()
                if part.startswith("json"):
                    part = part[4:].strip()
                if part.startswith("{"):
                    inner_text = part
                    break

        start = inner_text.find("{")
        end   = inner_text.rfind("}")
        if start != -1 and end != -1 and end > start:
            inner_text = inner_text[start:end+1]
        else:
            raise ValueError(f"No JSON object found in Cortex response. Raw: {raw[:200]}")

        json.loads(inner_text)  # validate before storing

        session.sql(f"""
            UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            SET evaluation_status = 'COMPLETE',
                evaluation_json   = PARSE_JSON('{esc(inner_text)}')
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()

        session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.EVAL_INPUT WHERE eval_id = '{eval_id}'").collect()
        return True

    except Exception as e:
        session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.EVAL_INPUT WHERE eval_id = '{eval_id}'").collect()
        session.sql(f"""
            UPDATE AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
            SET evaluation_status = 'PENDING'
            WHERE session_id = '{st.session_state.session_id}'
        """).collect()
        st.error(f"Evaluation error: {e}")
        return False


def get_evaluation_result():
    rows = session.sql(f"""
        SELECT evaluation_json::VARCHAR AS eval_json
        FROM AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
        WHERE session_id = '{st.session_state.session_id}'
    """).collect()
    if rows and rows[0]['EVAL_JSON']:
        return json.loads(rows[0]['EVAL_JSON'])
    return None


def parse_pic_field(value) -> tuple:
    """
    Parse a PIC field from the evaluator JSON.
    Expected format: "CONFIRMED — <evidence text>"
                     "HYPOTHESIS — <evidence text>"
                     "MISSING — Not identified"
    Returns (status, evidence_text_without_prefix).
    """
    if isinstance(value, dict):
        return value.get("status", "MISSING"), value.get("evidence", "Not identified")
    if not isinstance(value, str) or not value.strip():
        return "MISSING", "Not identified"
    text = value.strip()
    upper = text.upper()

    # Determine status from prefix
    if upper.startswith("CONFIRMED"):
        status = "CONFIRMED"
    elif upper.startswith("HYPOTHESIS"):
        status = "HYPOTHESIS"
    elif upper.startswith("MISSING"):
        status = "MISSING"
    elif "CONFIRMED" in upper:
        status = "CONFIRMED"
    elif "HYPOTHESIS" in upper:
        status = "HYPOTHESIS"
    else:
        status = "MISSING"

    # Strip "STATUS — " prefix so card only shows the evidence text
    if " — " in text:
        evidence = text.split(" — ", 1)[1].strip()
    else:
        evidence = text

    # If evidence is just "Not identified" treat it as empty
    if evidence.lower() in ("not identified", ""):
        evidence = "No evidence found in this conversation."

    return status, evidence


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
    <div style='display:flex; align-items:baseline; gap:1rem; padding-bottom:0.2rem;'>
        <span style='font-size:1.5rem; font-weight:700; color:#E6EDF3; letter-spacing:-0.01em;'>
            Pramāṇa
        </span>
        <span style='font-size:0.85rem; color:#8B949E;'>
            Discovery Evidence Capture &nbsp;·&nbsp; Phase 1 &amp; 2
        </span>
    </div>
""", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# REPORT VIEW
# ─────────────────────────────────────────────
if st.session_state.view == "report":
    eval_data = get_evaluation_result()

    if not eval_data:
        st.warning("No evaluation result found. Return to capture and run evaluation first.")
        if st.button("← Back to Capture"):
            st.session_state.view = "capture"
            st.rerun()
    else:
        if st.button("← Back to Capture"):
            st.session_state.view = "capture"
            st.rerun()

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        rec        = eval_data.get("recommendation", "")
        is_advance = rec == "ADVANCE"

        def gate_colors(status):
            s = status.upper()
            if "CONFIRMED" in s:
                return "rgba(34,197,94,0.10)", "rgba(34,197,94,0.35)", "#4ade80", "✓", "Confirmed"
            elif "HYPOTHESIS" in s:
                return "rgba(251,191,36,0.10)", "rgba(251,191,36,0.35)", "#fbbf24", "△", "Partial"
            else:
                return "rgba(239,68,68,0.10)", "rgba(239,68,68,0.35)", "#f87171", "×", "Missing"

        def gate_card_html(label, status, evidence):
            bg, border, color, icon, label_status = gate_colors(status)
            return f"""
                <div style="background:{bg}; border:1px solid {border}; border-radius:12px;
                            padding:1.1rem 1.2rem;">
                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:10px;">
                        <span style="font-size:1.3rem; color:{color}; line-height:1;">{icon}</span>
                        <div>
                            <div style="font-size:0.68rem; font-weight:700; text-transform:uppercase;
                                        letter-spacing:0.09em; color:{color};">{label}</div>
                            <div style="font-size:0.72rem; color:{color}; opacity:0.8;">{label_status}</div>
                        </div>
                    </div>
                    <div style="font-size:0.79rem; color:#C9D1D9; line-height:1.55;">{evidence}</div>
                </div>
            """

        def dim_pill(status):
            s = status.upper()
            if "CONFIRMED" in s:
                return "<span style='background:rgba(34,197,94,0.15);color:#4ade80;font-size:0.68rem;font-weight:700;padding:2px 9px;border-radius:20px;'>● Confirmed</span>"
            elif "HYPOTHESIS" in s:
                return "<span style='background:rgba(251,191,36,0.15);color:#fbbf24;font-size:0.68rem;font-weight:700;padding:2px 9px;border-radius:20px;'>● Partial</span>"
            else:
                return "<span style='background:rgba(239,68,68,0.15);color:#f87171;font-size:0.68rem;font-weight:700;padding:2px 9px;border-radius:20px;'>● Missing</span>"

        # ── 1. Verdict banner — label only ──
        bg_banner    = "rgba(34,197,94,0.08)"  if is_advance else "rgba(239,68,68,0.08)"
        bd_banner    = "rgba(34,197,94,0.3)"   if is_advance else "rgba(239,68,68,0.3)"
        col_verdict  = "#4ade80"               if is_advance else "#f87171"
        icon_verdict = "✓"                     if is_advance else "✕"
        label_verdict = "ADVANCE"              if is_advance else "DO NOT ADVANCE"

        st.markdown(f"""
            <div style="background:{bg_banner}; border:2px solid {bd_banner};
                        border-radius:14px; padding:1.4rem 1.8rem; margin-bottom:1.8rem;">
                <div style="font-size:1.5rem; font-weight:800; color:{col_verdict};
                            letter-spacing:0.06em;">
                    {icon_verdict} {label_verdict}
                </div>
            </div>
        """, unsafe_allow_html=True)

        # ── 2. Evidence Gate ──
        problems = eval_data.get("business_problem_analysis", [])
        if problems:
            st.markdown(
                "<p style='font-size:0.72rem; font-weight:700; text-transform:uppercase; "
                "letter-spacing:0.09em; color:#8B949E; margin-bottom:0.8rem;'>Evidence Gate</p>",
                unsafe_allow_html=True
            )
            for prob_idx, prob in enumerate(problems):

                def get_f(d, *keys):
                    for k in keys:
                        if k in d and d[k]:
                            return d[k]
                    return "MISSING — Not identified"

                bp_raw = get_f(prob, "business_problem_identified", "problem_identified")
                bi_raw = get_f(prob, "business_impact_identified",  "impact_identified")
                rc_raw = get_f(prob, "root_cause_identified",       "cause_identified")
                q_raw  = get_f(prob, "quantification_identified",   "quant_identified")

                bp_s, bp_e = parse_pic_field(bp_raw)
                bi_s, bi_e = parse_pic_field(bi_raw)
                rc_s, rc_e = parse_pic_field(rc_raw)
                q_s,  q_e  = parse_pic_field(q_raw)

                # Separator between multiple business problems
                if prob_idx > 0:
                    st.markdown("<hr style='margin:1.2rem 0;'>", unsafe_allow_html=True)

                g1, g2 = st.columns(2)
                with g1:
                    st.markdown(gate_card_html("Business Problem", bp_s, bp_e), unsafe_allow_html=True)
                with g2:
                    st.markdown(gate_card_html("Business Impact",  bi_s, bi_e), unsafe_allow_html=True)
                st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
                g3, g4 = st.columns(2)
                with g3:
                    st.markdown(gate_card_html("Root Cause",       rc_s, rc_e), unsafe_allow_html=True)
                with g4:
                    st.markdown(gate_card_html("Quantification",   q_s,  q_e),  unsafe_allow_html=True)

                # Recommended questions — shown when any gate item is not CONFIRMED
                rq = prob.get("recommended_questions", [])
                if rq:
                    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
                    with st.expander("📋 Questions for next call", expanded=False):
                        for q in rq:
                            q_text = q if isinstance(q, str) else q.get("question", str(q))
                            st.markdown(
                                f"<div style='font-size:0.83rem; color:#E6EDF3; "
                                f"border-left:2px solid #29B5E8; padding:0.5rem 0.8rem; "
                                f"margin-bottom:8px; line-height:1.5;'>{q_text}</div>",
                                unsafe_allow_html=True
                            )

        # ── 3. Dimension scoreboard ──
        dims = eval_data.get("dimensions", [])
        if dims:
            st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
            st.markdown(
                "<p style='font-size:0.72rem; font-weight:700; text-transform:uppercase; "
                "letter-spacing:0.09em; color:#8B949E; margin-bottom:0.8rem;'>Qualification Health</p>",
                unsafe_allow_html=True
            )
            half = (len(dims) + 1) // 2
            left_dims  = dims[:half]
            right_dims = dims[half:]
            sc_l, sc_r = st.columns(2)

            def dim_row_html(d):
                name   = d.get("dimension_name") or d.get("dimension", "")
                status = d.get("status", "MISSING")
                return f"""
                    <div style="display:flex; align-items:center; justify-content:space-between;
                                background:#161B22; border:1px solid #21262D; border-radius:8px;
                                padding:0.55rem 0.9rem; margin-bottom:6px;">
                        <span style="font-size:0.83rem; color:#C9D1D9;">{name}</span>
                        {dim_pill(status)}
                    </div>
                """

            with sc_l:
                for d in left_dims:
                    st.markdown(dim_row_html(d), unsafe_allow_html=True)
            with sc_r:
                for d in right_dims:
                    st.markdown(dim_row_html(d), unsafe_allow_html=True)

            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            for dim in dims:
                dim_name      = dim.get("dimension_name") or dim.get("dimension", "")
                dim_status    = dim.get("status", "MISSING")
                dim_evidence  = dim.get("evidence", "")
                dim_missing   = dim.get("missing_evidence", "")
                dim_questions = dim.get("recommended_questions", [])

                s = dim_status.upper()
                is_gap = "MISSING" in s or "HYPOTHESIS" in s

                with st.expander(f"{dim_name}  {'⚠️' if is_gap else '✓'}", expanded=False):
                    if dim_evidence:
                        st.markdown(
                            f"<div style='font-size:0.84rem; color:#C9D1D9; line-height:1.6; "
                            f"border-left:3px solid #29B5E8; padding-left:0.8rem; margin-bottom:0.7rem;'>"
                            f"{dim_evidence}</div>",
                            unsafe_allow_html=True
                        )
                    if dim_missing and dim_missing.strip() not in ("—", "None", "None.", ""):
                        st.markdown(
                            f"<div style='font-size:0.8rem; color:#C9D1D9; margin-bottom:0.5rem;'>"
                            f"<strong style='color:#fbbf24;'>Still missing:</strong> {dim_missing}</div>",
                            unsafe_allow_html=True
                        )
                    if dim_questions:
                        st.markdown(
                            "<div style='font-size:0.7rem; font-weight:700; color:#60A5FA; "
                            "text-transform:uppercase; letter-spacing:0.07em; margin-top:0.5rem; margin-bottom:0.4rem;'>"
                            "Questions to ask</div>",
                            unsafe_allow_html=True
                        )
                        for q in dim_questions:
                            q_text = q if isinstance(q, str) else q.get("question", str(q))
                            st.markdown(
                                f"<div style='font-size:0.83rem; color:#E6EDF3; "
                                f"border-left:2px solid #2563EB; padding:0.5rem 0.8rem; "
                                f"margin-bottom:6px; line-height:1.5;'>\"{q_text}\"</div>",
                                unsafe_allow_html=True
                            )

    st.stop()


# ─────────────────────────────────────────────
# CAPTURE VIEW
# ─────────────────────────────────────────────

if st.session_state.session_id is None:
    st.markdown("### Start a New Demo Session")
    st.markdown(
        "<p style='color:#8B949E; font-size:0.9rem; margin-bottom:1.5rem;'>"
        "Enter the prospect's details. This creates a session in Snowflake that "
        "all evidence will be stored under.</p>",
        unsafe_allow_html=True
    )
    c1, c2, c3 = st.columns([1, 1, 0.5])
    with c1:
        prospect_name = st.text_input("Prospect Name", placeholder="e.g. Rahul Mehta")
    with c2:
        company = st.text_input("Company", placeholder="e.g. Acme Technologies")
    with c3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        create_clicked = st.button("Create Session →", type="primary", use_container_width=True)

    if create_clicked:
        if not prospect_name.strip() or not company.strip():
            st.warning("Both fields are required before creating a session.")
        else:
            new_id = str(uuid.uuid4())
            session.sql(f"""
                INSERT INTO AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
                    (session_id, prospect_name, company)
                VALUES
                    ('{new_id}', '{esc(prospect_name.strip())}', '{esc(company.strip())}')
            """).collect()
            st.session_state.session_id    = new_id
            st.session_state.prospect_name = prospect_name.strip()
            st.session_state.company       = company.strip()
            st.rerun()

else:
    st.markdown(f"""
        <div class='session-banner'>
            🔵 &nbsp; Active session &nbsp;·&nbsp;
            <strong>{st.session_state.prospect_name}</strong>
            &nbsp;at&nbsp;
            <strong>{st.session_state.company}</strong>
            &nbsp;&nbsp;<span style='color:#484F58; font-size:0.8rem'>ID: {st.session_state.session_id[:8]}…</span>
        </div>
    """, unsafe_allow_html=True)

    col_input, col_gap, col_summary = st.columns([1, 0.04, 1])

    with col_input:
        st.markdown("#### Add a Business Problem")
        st.markdown(
            "<p style='color:#8B949E; font-size:0.85rem; margin-top:-0.5rem; margin-bottom:0.8rem;'>"
            "Capture each agreed problem the prospect has confirmed.</p>",
            unsafe_allow_html=True
        )
        problem_input = st.text_area(
            "Business Problem",
            key="problem_input",
            placeholder="e.g. Revenue forecasts are consistently inaccurate leading to missed targets",
            height=90,
            label_visibility="collapsed"
        )
        if st.button("＋ Add Problem", type="primary"):
            if problem_input.strip():
                existing_texts = [p["problem_text"].strip().lower() for p in st.session_state.problems]
                if problem_input.strip().lower() in existing_texts:
                    st.warning("This business problem has already been added.")
                else:
                    pid = str(uuid.uuid4())
                    session.sql(f"""
                        INSERT INTO AI_DISCOVERY_DEMO.DEMO.BUSINESS_PROBLEM
                            (problem_id, session_id, problem_text)
                        VALUES
                            ('{pid}', '{st.session_state.session_id}', '{esc(problem_input.strip())}')
                    """).collect()
                    st.session_state.problems.append({
                        "problem_id":   pid,
                        "problem_text": problem_input.strip(),
                        "impacts":      [],
                        "root_causes":  []
                    })
                    st.rerun()
            else:
                st.warning("Enter a problem before adding.")

        if st.session_state.problems:
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("#### Add Impacts & Root Causes")
            st.markdown(
                "<p style='color:#8B949E; font-size:0.85rem; margin-top:-0.5rem; margin-bottom:0.8rem;'>"
                "Select a problem, then add its impacts and root causes.</p>",
                unsafe_allow_html=True
            )

            # FIX: P{i+1} prefix guarantees unique labels; key= persists selection across reruns
            problem_labels = [
                f"P{i+1} · {p['problem_text'][:50]}{'…' if len(p['problem_text']) > 50 else ''}"
                for i, p in enumerate(st.session_state.problems)
            ]
            selected_label   = st.selectbox(
                "Select Problem",
                problem_labels,
                label_visibility="collapsed",
                key="problem_selector"          # FIX: prevents reset to P1 on every rerun
            )
            selected_idx     = problem_labels.index(selected_label)
            selected_problem = st.session_state.problems[selected_idx]

            ci, cr = st.columns(2)
            with ci:
                st.markdown("<p class='tag-label tag-label-impact'>Business Impact</p>", unsafe_allow_html=True)
                impact_input = st.text_area("impact", key=f"impact_input_{selected_idx}", placeholder="e.g. Sales cycles extend by 30–45 days", height=80, label_visibility="collapsed")
                if st.button("＋ Add Impact", key="btn_add_impact"):
                    if impact_input.strip():
                        existing_impacts = [i.strip().lower() for i in selected_problem["impacts"]]
                        if impact_input.strip().lower() in existing_impacts:
                            st.warning("This impact already exists for this problem.")
                        else:
                            iid = str(uuid.uuid4())
                            session.sql(f"""
                                INSERT INTO AI_DISCOVERY_DEMO.DEMO.IMPACT
                                    (impact_id, problem_id, impact_text)
                                VALUES
                                    ('{iid}', '{selected_problem["problem_id"]}', '{esc(impact_input.strip())}')
                            """).collect()
                            st.session_state.problems[selected_idx]["impacts"].append(impact_input.strip())
                            st.rerun()
                    else:
                        st.warning("Enter an impact before adding.")

            with cr:
                st.markdown("<p class='tag-label tag-label-rc'>Root Cause</p>", unsafe_allow_html=True)
                rc_input = st.text_area("root_cause", key=f"rc_input_{selected_idx}", placeholder="e.g. No structured data capture from discovery calls", height=80, label_visibility="collapsed")
                if st.button("＋ Add Root Cause", key="btn_add_rc"):
                    if rc_input.strip():
                        existing_rcs = [r.strip().lower() for r in selected_problem["root_causes"]]
                        if rc_input.strip().lower() in existing_rcs:
                            st.warning("This root cause already exists for this problem.")
                        else:
                            rid = str(uuid.uuid4())
                            session.sql(f"""
                                INSERT INTO AI_DISCOVERY_DEMO.DEMO.ROOT_CAUSE
                                    (root_cause_id, problem_id, root_cause_text)
                                VALUES
                                    ('{rid}', '{selected_problem["problem_id"]}', '{esc(rc_input.strip())}')
                            """).collect()
                            st.session_state.problems[selected_idx]["root_causes"].append(rc_input.strip())
                            st.rerun()
                    else:
                        st.warning("Enter a root cause before adding.")

        st.markdown("<hr>", unsafe_allow_html=True)
        if st.button("↩ Reset Session"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    with col_summary:
        st.markdown("#### Live Evidence Summary")
        st.markdown(
            "<p style='color:#8B949E; font-size:0.85rem; margin-top:-0.5rem; margin-bottom:1rem;'>"
            "Everything captured so far. Updates in real time.</p>",
            unsafe_allow_html=True
        )
        total_problems = len(st.session_state.problems)
        total_impacts  = sum(len(p["impacts"])     for p in st.session_state.problems)
        total_rc       = sum(len(p["root_causes"]) for p in st.session_state.problems)

        m1, m2, m3 = st.columns(3)
        for col, num, label in [(m1, total_problems, "Problems"), (m2, total_impacts, "Impacts"), (m3, total_rc, "Root Causes")]:
            with col:
                st.markdown(f"""
                    <div class='metric-box'>
                        <div class='metric-num'>{num}</div>
                        <div class='metric-label'>{label}</div>
                    </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

        if not st.session_state.problems:
            st.markdown("""
                <div class='empty-state'>
                    <div class='empty-state-icon'>📋</div>
                    <div>No problems captured yet.</div>
                    <div style='font-size:0.82rem; margin-top:4px;'>Add the first agreed business problem on the left.</div>
                </div>
            """, unsafe_allow_html=True)
        else:
            for i, p in enumerate(st.session_state.problems):
                pcol_title, pcol_del = st.columns([0.85, 0.15])
                with pcol_title:
                    st.markdown(f"""
                        <div style='font-size:0.9rem; font-weight:600; color:#E6EDF3; padding:0.5rem 0 0.2rem;'>
                            <span style='color:#29B5E8;'>P{i+1}</span> &nbsp;{p["problem_text"]}
                        </div>
                    """, unsafe_allow_html=True)
                with pcol_del:
                    if st.button("✕", key=f"del_prob_{i}", help="Delete this problem"):
                        session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.IMPACT WHERE problem_id = '{p['problem_id']}'").collect()
                        session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.ROOT_CAUSE WHERE problem_id = '{p['problem_id']}'").collect()
                        session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.BUSINESS_PROBLEM WHERE problem_id = '{p['problem_id']}'").collect()
                        st.session_state.problems.pop(i)
                        # Reset selector to avoid index out of range after deletion
                        if "problem_selector" in st.session_state:
                            del st.session_state["problem_selector"]
                        st.rerun()

                st.markdown("<div class='tag-label tag-label-impact'>Impacts</div>", unsafe_allow_html=True)
                if p["impacts"]:
                    for j, imp in enumerate(p["impacts"]):
                        ic1, ic2 = st.columns([0.88, 0.12])
                        with ic1:
                            st.markdown(f"<span class='tag tag-impact'>{esc(imp)}</span>", unsafe_allow_html=True)
                        with ic2:
                            if st.button("✕", key=f"del_imp_{i}_{j}", help="Remove impact"):
                                session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.IMPACT WHERE problem_id = '{p['problem_id']}' AND impact_text = '{esc(imp)}'").collect()
                                st.session_state.problems[i]["impacts"].pop(j)
                                st.rerun()
                else:
                    st.markdown("<span style='color:#484F58; font-size:0.8rem;'>None added yet</span>", unsafe_allow_html=True)

                st.markdown("<div class='tag-label tag-label-rc' style='margin-top:8px;'>Root Causes</div>", unsafe_allow_html=True)
                if p["root_causes"]:
                    for j, rc in enumerate(p["root_causes"]):
                        rc1, rc2 = st.columns([0.88, 0.12])
                        with rc1:
                            st.markdown(f"<span class='tag tag-rc'>{esc(rc)}</span>", unsafe_allow_html=True)
                        with rc2:
                            if st.button("✕", key=f"del_rc_{i}_{j}", help="Remove root cause"):
                                session.sql(f"DELETE FROM AI_DISCOVERY_DEMO.DEMO.ROOT_CAUSE WHERE problem_id = '{p['problem_id']}' AND root_cause_text = '{esc(rc)}'").collect()
                                st.session_state.problems[i]["root_causes"].pop(j)
                                st.rerun()
                else:
                    st.markdown("<span style='color:#484F58; font-size:0.8rem;'>None added yet</span>", unsafe_allow_html=True)

                st.markdown("<hr style='margin:0.6rem 0;'>", unsafe_allow_html=True)

        if st.session_state.problems:
            ready = all(len(p["impacts"]) > 0 and len(p["root_causes"]) > 0 for p in st.session_state.problems)
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            if ready:
                st.success("✅ All problems have at least one impact and one root cause. Ready for Phase 2.")
            else:
                missing = [f"P{i+1}" for i, p in enumerate(st.session_state.problems) if not p["impacts"] or not p["root_causes"]]
                st.info(f"⚠️ {', '.join(missing)} still need{'s' if len(missing)==1 else ''} impacts or root causes.")

    # ── PHASE 2 ──────────────────────────────────────────────────
    if st.session_state.problems and all(
        len(p["impacts"]) > 0 and len(p["root_causes"]) > 0
        for p in st.session_state.problems
    ):
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("#### Phase 2 — Recording & Evaluation")
        st.markdown(
            "<p style='color:#8B949E; font-size:0.88rem; margin-top:-0.4rem; margin-bottom:1.2rem;'>"
            "Enter the meeting URL and start recording — the bot joins automatically. "
            "When the call ends, the transcript flows in and evaluation runs on its own. "
            "You can also paste a transcript manually as a fallback.</p>",
            unsafe_allow_html=True
        )

        eval_status = get_evaluation_status()

        if eval_status == "TRANSCRIPT_READY":
            st.markdown("""
                <div class='status-processing'>
                    ⏳ Transcript received — starting evaluation automatically…
                </div>
            """, unsafe_allow_html=True)
            with st.spinner("Running evaluation via Snowflake Cortex…"):
                success = run_evaluation()
            if success:
                st.rerun()

        elif eval_status == "COMPLETE":
            st.markdown("""
                <div class='status-complete'>
                    <span style='color:#4ade80 !important; font-size:1rem;'>✅ Evaluation Complete</span>
                </div>
            """, unsafe_allow_html=True)
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            if st.button("View Report →", type="primary", use_container_width=False):
                st.session_state.view = "report"
                st.rerun()

        elif eval_status == "PROCESSING":
            st.markdown("""
                <div class='status-processing'>
                    ⏳ Evaluation running… please wait
                </div>
            """, unsafe_allow_html=True)
            time.sleep(3)
            st.rerun()

        else:
            bot_rows = session.sql(f"""
                SELECT bot_id FROM AI_DISCOVERY_DEMO.DEMO.DEMO_SESSION
                WHERE session_id = '{st.session_state.session_id}'
            """).collect()
            bot_active = bool(bot_rows and bot_rows[0]['BOT_ID'])

            if bot_active:
                st.markdown("""
                    <div class='status-recording'>
                        🔴 Recording in progress — transcript will arrive automatically when the call ends
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
                if st.button("🔄 Check for transcript"):
                    st.rerun()
            else:
                rec_col, status_col = st.columns([2, 1])
                with rec_col:
                    meeting_url = st.text_input(
                        "Meeting URL",
                        placeholder="https://meet.google.com/xxx-xxxx-xxx  or  https://zoom.us/j/...",
                        label_visibility="collapsed"
                    )
                    if st.button("🔴 Start Recording", type="primary"):
                        if not meeting_url.strip():
                            st.warning("Enter a meeting URL first.")
                        else:
                            with st.spinner("Sending bot to meeting…"):
                                bot_id = create_recall_bot(meeting_url.strip())
                            if bot_id:
                                st.success(f"Bot is joining. Bot ID: {bot_id[:8]}…")
                                time.sleep(2)
                                st.rerun()
                with status_col:
                    st.markdown("""
                        <div class='status-pending'>
                            ⬜ Awaiting recording<br>
                            <span style='font-size:0.78rem; color:#484F58;'>
                                Enter meeting URL and start recording,<br>or paste transcript below
                            </span>
                        </div>
                    """, unsafe_allow_html=True)

            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)
            with st.expander("↓ Or paste transcript manually", expanded=not bot_active):
                transcript_input = st.text_area(
                    "Discovery Transcript",
                    key="transcript_input",
                    placeholder=(
                        "Paste transcript here…\n\n"
                        "Example:\n"
                        "Deepak: Walk me through what's happening with forecast accuracy.\n"
                        "Rahul: Honestly it's been a disaster — we missed our number by 30% last quarter.\n"
                        "Deepak: Do you know what's causing that?\n"
                        "Rahul: Reps are just not updating the CRM consistently."
                    ),
                    height=220,
                    label_visibility="collapsed"
                )
                if st.button("▶ Run Evaluation", type="primary"):
                    if not transcript_input or not transcript_input.strip():
                        st.warning("Paste a transcript before running evaluation.")
                    else:
                        with st.spinner("Running evaluation via Snowflake Cortex…"):
                            success = run_evaluation(transcript_input.strip())
                        if success:
                            st.rerun()
