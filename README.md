# Pramāṇa · AI Sales Discovery Auditor

> **Does the customer actually agree with what the seller thinks they agreed?**
> Pramāṇa audits a sales call transcript against the seller's own notes and shows, item by item,
> what the customer **confirmed**, what is still the seller's **hypothesis**, and what is **missing**,
> before a deal moves forward.

> **This is the AI Discovery Auditor at the core of [Kaira](https://pramanaa.app), an evidence-based sales CRM.**
> Kaira draws its deal conclusions from these audits: a deal's status rests on what the customer actually confirmed.

Built natively on **Snowflake**: Streamlit in Snowflake for the app, Snowflake Cortex (Claude) for the evaluation,
and Snowflake tables for every piece of evidence.

*Pramāṇa* (प्रमाण) is Sanskrit for "proof" or "valid means of knowledge". The tool asks for proof
before a deal is treated as qualified.

---

## The problem this solves

I come from sales and solution engineering, and this is a problem I have seen across many deals:

- **Discovery gets "agreed" in the seller's head, not in the customer's words.** A rep leaves a call
  sure the prospect has a forecasting problem costing them a quarter's target. The customer never actually said that.
- **Deals advance on hypotheses.** The demo gets built around pain the customer never confirmed,
  so it misses. The business case has no numbers the customer will stand behind, and the deal stalls at procurement.
- **Managers can't listen to every call.** Pipeline reviews depend on the rep's summary,
  which is the very thing that needs checking.
- **Solution engineers get pulled into demos too early**, before there is a confirmed problem worth demoing.

Most conversation-intelligence tools summarise what was said. Pramāṇa does something narrower and
more useful for qualification: it **checks the seller's claims against the customer's own words**.

## What it does

| Phase | Who | What happens |
|---|---|---|
| **1. Capture the PIC** | Seller / SE | Log each agreed **Business Problem**, its **Impacts** and its **Root Causes** (the "PIC") into a session. |
| **2. Record the call** | Pramāṇa | Paste a Zoom / Meet / Teams link. A Recall.ai bot joins, records, and the transcript lands in Snowflake. A transcript can also be pasted manually. |
| **3. Audit the evidence** | Claude via Snowflake Cortex | The transcript is checked against the PIC. Only statements made **by the customer** count as evidence. |
| **4. Decide** | Seller / Manager | A report shows **ADVANCE / DO NOT ADVANCE**, an evidence gate per problem, qualification health, and the exact questions to ask on the next call. |

### The evidence gate

For every business problem, four items are graded:

| Item | ✓ Confirmed | △ Hypothesis | × Missing |
|---|---|---|---|
| **Business Problem** | Customer stated it | Only the seller said it, or the customer was vague | Not discussed |
| **Business Impact** | Customer described the consequence | Implied, not owned by the customer | Not discussed |
| **Root Cause** | Customer explained why it happens | Seller's theory | Not discussed |
| **Quantification** | Customer gave a number (₹, %, hours, deals) | Ballpark, not committed | No numbers |

Anything not confirmed comes with **recommended questions for the next call**. The audit doubles as
a coaching tool and a ready-made agenda for the follow-up.

See a full worked example (fictional) in [`examples/`](examples/).

---

## Architecture

```mermaid
flowchart LR
    subgraph Seller
      A[Seller / SE<br/>Streamlit UI]
    end
    subgraph Snowflake["Snowflake account (AI_DISCOVERY_DEMO.DEMO)"]
      B[(DEMO_SESSION)]
      C[(BUSINESS_PROBLEM)]
      D[(IMPACT)]
      E[(ROOT_CAUSE)]
      F[(EVALUATOR_PROMPT<br/>versioned, IS_ACTIVE)]
      G[(EVAL_INPUT)]
      H[[Cortex COMPLETE<br/>claude-sonnet-4-6]]
      S[[SECRET + External<br/>Access Integration]]
    end
    R[Recall.ai<br/>meeting bot]
    M[Zoom / Meet / Teams]

    A -- "1 · capture PIC" --> C
    C --> D
    C --> E
    A -- "2 · start recording" --> S --> R --> M
    R -- "transcript" --> B
    A -- "3 · run evaluation" --> G
    F --> G --> H -- "JSON verdict" --> B
    B -- "4 · report" --> A
```

**Data model**: one session, many problems, and for each problem many impacts and many root causes.

```
DEMO_SESSION ─┬─< BUSINESS_PROBLEM ─┬─< IMPACT
              │                     └─< ROOT_CAUSE
              └── TRANSCRIPT_TEXT, EVALUATION_STATUS, EVALUATION_JSON (VARIANT)
```

Session status moves through `PENDING → TRANSCRIPT_READY → PROCESSING → COMPLETE`.

---

## Design decisions (and why)

| Decision | Why |
|---|---|
| **Built inside Snowflake, not as a separate SaaS app** | Call transcripts are sensitive customer data. Running the UI (Streamlit in Snowflake) and the LLM (Cortex) inside the customer's own Snowflake account keeps the data under their existing governance, roles and audit. That removes a large share of the security review an outside AI tool would face. |
| **Seller declares the PIC *before* the audit** | The point is to test the seller's belief, not to summarise the call. Capturing the claim first makes the gap measurable. |
| **Only customer statements count as evidence** | The prompt tells the model to work out who is the seller and who is the customer, and to ignore the seller's own assertions unless the customer confirms them. This stops "happy ears" from passing the gate. |
| **Three states (Confirmed / Hypothesis / Missing) instead of a 1–10 score** | Sellers and managers act on states, not scores. A hypothesis needs a question on the next call. A missing item needs discovery. |
| **Quantification is its own gate item** | Without a number the customer owns, there is no business case and no urgency. That is where most late-stage deals stall. |
| **Evaluator prompts are rows in a table, versioned with `IS_ACTIVE`** | The rubric can be improved, A/B-tested or rolled back without redeploying the app, and every change has a timestamp. |
| **Structured JSON output stored as `VARIANT`** | Every audit can be queried with SQL. A manager can ask which deals are advancing on unconfirmed quantification without a separate BI pipeline. |
| **API keys in a Snowflake `SECRET` + External Access Integration** | No credentials in code. Outbound calls are limited to the Recall.ai host. |
| **Manual transcript paste as a fallback** | Demos and pilots should never depend on a bot getting into a meeting. |

---

## Who it's for

- **Sales & SE leaders**: inspect pipeline on evidence, not opinions. Use it before a deal moves to demo or proposal.
- **Account executives**: walk into the next call with the exact questions that close the gaps.
- **Solution engineers**: only build a demo once the problem, impact and numbers are confirmed.
- **Enablement**: coach discovery on real calls against a consistent standard.

---

## Repo layout

| Path | What it is |
|---|---|
| [`streamlit_app.py`](streamlit_app.py) | Streamlit-in-Snowflake app: PIC capture, Recall.ai recording, Cortex evaluation, report |
| [`sql/01_schema.sql`](sql/01_schema.sql) | Table definitions |
| [`sql/02_secrets_and_integration.sql`](sql/02_secrets_and_integration.sql) | Secret + network rule + external access integration (template) |
| [`sql/03_seed_sample_data.sql`](sql/03_seed_sample_data.sql) | Starter evaluator prompt plus a fictional sample session with a completed evaluation, for querying audits with SQL |
| [`examples/`](examples/) | Worked example: seller's PIC, call transcript, and the auditor's JSON output (all fictional) |
| [`docs/demo-script.md`](docs/demo-script.md) | 10-minute demo talk track for showing this to a sales leader |
| [`environment.yml`](environment.yml) | Python packages for the Streamlit app |

## Run it in your own Snowflake account

1. Run [`sql/01_schema.sql`](sql/01_schema.sql), then [`sql/03_seed_sample_data.sql`](sql/03_seed_sample_data.sql).
2. Make sure your account has access to Cortex `claude-sonnet-4-6` (check region availability, or enable cross-region inference).
3. Create a Streamlit app in `AI_DISCOVERY_DEMO.DEMO`, paste in `streamlit_app.py`, and add the packages from `environment.yml`.
4. *(Optional, for live recording)* Edit and run [`sql/02_secrets_and_integration.sql`](sql/02_secrets_and_integration.sql) with your Recall.ai key, and attach the integration and secret to the app.
5. Create a session in the app, add the PIC from [`examples/sample_pic.md`](examples/sample_pic.md), paste [`examples/sample_transcript.txt`](examples/sample_transcript.txt) and click **Run Evaluation**.

> The production evaluator rubric is not published. `03_seed_sample_data.sql` includes a simplified starter prompt with the same JSON contract.

---

## Roadmap

- **CRM write-back**: push the verdict and open gaps to Salesforce / HubSpot opportunity fields (MEDDPICC-style).
- **Pipeline view**: a manager dashboard across all sessions (advancing on hypotheses, missing quantification, rep trends).
- **Automatic PIC extraction** from earlier calls, so sellers confirm the PIC instead of typing it.
- **Prompt evaluation harness**: a labelled set of transcripts to score new rubric versions before activating them.
- **Hardening**: move to bind variables for all SQL, Cortex structured outputs, and a webhook-driven status flow instead of polling.

## Tech stack

Snowflake · Streamlit in Snowflake · Snowflake Cortex (`COMPLETE` with Claude Sonnet) · Snowpark Python ·
Snowflake Secrets & External Access Integrations · Recall.ai · Python

## About me

**Deepak Ritti** · 10+ years in enterprise sales · SnowPro Core Certified · DataCamp Associate Data Engineer

I spent over a decade in enterprise sales, on deals from $8K SaaS contracts to a $0.2M multi-year
cybersecurity engagement. At every company, pipeline reviews had the same blind spot: they couldn't tell which
deals were real, because reps filled in qualification fields the customer had never actually confirmed.

So I moved into the technical side. I earned the SnowPro Core certification, the DataCamp Associate Data
Engineer certification and five Snowflake hands-on badges, and started building the tool I always wanted
as a seller. This auditor is the foundation of **Kaira**, an evidence-based sales CRM grounded in those
10 years of watching what actually goes wrong in enterprise sales. Kaira uses the auditor's verdicts to
reach its conclusions about each deal.

🌐 [pramanaa.app](https://pramanaa.app/#about) · 💼 [LinkedIn](https://www.linkedin.com/in/deepakritti/) · ✉️ deepak@pramanaa.app
