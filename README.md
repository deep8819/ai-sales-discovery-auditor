# AI Sales Discovery Auditor

An AI-powered auditor for B2B sales discovery calls, built natively on **Snowflake**.
It captures a discovery call (live via a meeting bot or from a transcript), uses an LLM
to evaluate the quality of the discovery, and structures what was uncovered into
**business problems → root causes → impact**, so sellers and managers can see what
a call actually established and what is still missing.

Branded in-app as **Pramāṇa · Discovery** ([pramanaa.app](https://pramanaa.app)).

## How it works

1. **Capture**: paste a meeting link to send a recorder bot (Recall.ai), or supply a transcript.
2. **Evaluate**: the active evaluator prompt plus the transcript are sent to Claude
   (`claude-sonnet-4-6`) through **Snowflake Cortex `COMPLETE`**.
3. **Structure**: results are stored as a JSON evaluation and broken out into
   problems, root causes and impacts.
4. **Review**: a Streamlit-in-Snowflake app shows the audit for each session.

```
DEMO_SESSION ─┬─< BUSINESS_PROBLEM ─┬─< ROOT_CAUSE
              │                     └─< IMPACT
EVALUATOR_PROMPT (versioned, IS_ACTIVE)    EVAL_INPUT (prompt + content log)
```

## Repo layout

| Path | What it is |
|---|---|
| `streamlit_app.py` | Streamlit-in-Snowflake app (UI, Recall.ai bot, Cortex evaluation, persistence) |
| `sql/01_schema.sql` | DDL for the `AI_DISCOVERY_DEMO.DEMO` tables |
| `sql/02_secrets_and_integration.sql` | Template for the Recall.ai secret and external access integration |
| `environment.yml` | Python packages for the Streamlit app |

## Setup

1. Run `sql/01_schema.sql` in a Snowflake worksheet.
2. Edit and run `sql/02_secrets_and_integration.sql` with your own Recall.ai key.
3. Create a Streamlit app in `AI_DISCOVERY_DEMO.DEMO`, paste in `streamlit_app.py`,
   add the packages from `environment.yml`, and attach the external access integration and secret.
4. Insert an active row into `EVALUATOR_PROMPT` with your evaluator prompt.

## Tech stack

Snowflake · Snowpark · Snowflake Cortex (Claude) · Streamlit in Snowflake · Recall.ai · Python

## Security

No credentials live in this repo. The API key is read at runtime from a Snowflake
`SECRET`. No customer, prospect or transcript data is included.
