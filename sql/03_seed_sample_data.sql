-- Fictional sample data so the app and report work immediately.
-- All people and companies are invented. Run after 01_schema.sql.
USE SCHEMA AI_DISCOVERY_DEMO.DEMO;

-- 1) Starter evaluator prompt (simplified; same JSON contract as the production rubric)
-- Only activated if no other prompt is active, so an existing rubric is never switched off.
INSERT INTO EVALUATOR_PROMPT (PROMPT_ID, PROMPT_TEXT, IS_ACTIVE, CREATED_AT)
SELECT 'starter-v1', $$You are a strict B2B sales discovery auditor.

You receive (1) the seller's PIC: business problems, with the impacts and root causes the seller
believes the customer agreed to, and (2) a call transcript.

Rules:
- Identify who is the seller and who is the customer from context.
- Only the CUSTOMER's own words count as evidence. A seller's statement counts only if the
  customer explicitly confirms it.
- Grade each item as "CONFIRMED — <evidence>", "HYPOTHESIS — <evidence>" or "MISSING — Not identified".
  CONFIRMED = the customer clearly stated it. HYPOTHESIS = implied, vague, or only the seller said it.
- Quantification is CONFIRMED only if the customer gave a number they own (money, %, time, volume).
- For anything not CONFIRMED, propose open, non-leading questions for the next call.
- recommendation = "ADVANCE" only if, for at least one business problem, problem, impact,
  root cause AND quantification are all CONFIRMED. Otherwise "DO NOT ADVANCE".
- Also assess these qualification dimensions: Decision Process, Economic Buyer,
  Timeline / Compelling Event, Budget, Success Criteria, Security / Technical Requirements.

Return ONLY valid JSON in this shape:
{
  "recommendation": "ADVANCE" | "DO NOT ADVANCE",
  "business_problem_analysis": [
    {
      "business_problem": "<text from PIC>",
      "business_problem_identified": "<STATUS — evidence>",
      "business_impact_identified": "<STATUS — evidence>",
      "root_cause_identified": "<STATUS — evidence>",
      "quantification_identified": "<STATUS — evidence>",
      "recommended_questions": ["..."]
    }
  ],
  "dimensions": [
    {
      "dimension_name": "...",
      "status": "CONFIRMED" | "HYPOTHESIS" | "MISSING",
      "evidence": "...",
      "missing_evidence": "...",
      "recommended_questions": ["..."]
    }
  ]
}$$,
       NOT EXISTS (SELECT 1 FROM EVALUATOR_PROMPT WHERE IS_ACTIVE),
       CURRENT_TIMESTAMP();

-- 2) A sample session with a completed evaluation
INSERT INTO DEMO_SESSION (SESSION_ID, PROSPECT_NAME, COMPANY, CREATED_AT, EVALUATION_STATUS, EVALUATION_JSON, TRANSCRIPT_TEXT, BOT_ID)
SELECT 'sample-0001', 'Ananya Rao', 'Kestrel Freight', CURRENT_TIMESTAMP(), 'COMPLETE',
       PARSE_JSON($${
  "recommendation": "DO NOT ADVANCE",
  "business_problem_analysis": [
    {
      "business_problem": "Revenue forecasts are consistently inaccurate leading to missed targets",
      "business_problem_identified": "CONFIRMED — Customer: 'Last quarter we committed 42 crore and landed 36. That was the second miss in a row.'",
      "business_impact_identified": "HYPOTHESIS — Board credibility is confirmed ('the board noticed'), but the customer pushed back on the hiring-freeze impact: 'I wouldn't say it's only because of the forecast.'",
      "root_cause_identified": "CONFIRMED — Customer named both causes: reps not updating stages, and a manual Friday spreadsheet roll-up.",
      "quantification_identified": "HYPOTHESIS — The size of the miss is quantified (₹6 crore), but the customer did not put a value on fixing it: 'I'd have to think about it.'",
      "recommended_questions": [
        "When the forecast missed by ₹6 crore, what decisions did the business make that it wouldn't have made with an accurate number?",
        "If you walked into the March board meeting with a forecast you trusted, what would that change for you personally?",
        "How many hours a week does your team spend on the Friday roll-up today?"
      ]
    },
    {
      "business_problem": "Sales managers spend too much time on manual pipeline reporting",
      "business_problem_identified": "HYPOTHESIS — Raised by the seller. The customer's response was non-committal: 'Some of them, maybe. I haven't really looked at that.'",
      "business_impact_identified": "MISSING — Not identified",
      "root_cause_identified": "MISSING — Not identified",
      "quantification_identified": "MISSING — Not identified",
      "recommended_questions": [
        "Could you ask two of your managers how they split their week between reporting and coaching?",
        "Is manager productivity something you are measured on, or is the forecast the bigger priority?"
      ]
    }
  ],
  "dimensions": [
    {
      "dimension_name": "Decision Process",
      "status": "CONFIRMED",
      "evidence": "CFO sign-off is required above budget, and IT will run a security review.",
      "missing_evidence": "—",
      "recommended_questions": []
    },
    {
      "dimension_name": "Economic Buyer",
      "status": "HYPOTHESIS",
      "evidence": "The CFO (Vikram) was named as the sign-off for spend over budget.",
      "missing_evidence": "No contact with the CFO yet, and the CFO's view of the problem is unknown.",
      "recommended_questions": [
        "Would Vikram be open to a 20-minute conversation about the forecast misses before we put a proposal together?"
      ]
    },
    {
      "dimension_name": "Timeline / Compelling Event",
      "status": "CONFIRMED",
      "evidence": "Customer: 'The next board meeting is in March. I'd like a better story by then.'",
      "missing_evidence": "—",
      "recommended_questions": []
    },
    {
      "dimension_name": "Budget",
      "status": "MISSING",
      "evidence": "",
      "missing_evidence": "No discussion of budget, or whether this is funded.",
      "recommended_questions": [
        "Is there budget set aside for improving forecasting this year, or would this need a new business case?"
      ]
    },
    {
      "dimension_name": "Success Criteria",
      "status": "HYPOTHESIS",
      "evidence": "The seller proposed 'within five percent'. The customer did not adopt it as their own target.",
      "missing_evidence": "A forecast-accuracy target the customer owns.",
      "recommended_questions": [
        "What forecast accuracy would make you comfortable committing a number to the board?"
      ]
    },
    {
      "dimension_name": "Security / Technical Requirements",
      "status": "HYPOTHESIS",
      "evidence": "The customer mentioned that IT will want a security review.",
      "missing_evidence": "Scope of the review, data residency needs, and who owns it in IT.",
      "recommended_questions": [
        "Who in IT runs vendor security reviews, and is there a standard questionnaire we can start on now?"
      ]
    }
  ]
}$$),
       $$[Fictional transcript for demonstration. All people and companies are invented.]

Deepak (Sales): Thanks for making time again, Ananya. Last time we talked about forecasting. Can you walk me through how the forecast comes together today?
Ananya (Kestrel Freight): Sure. Every Friday each manager exports their pipeline from the CRM into a spreadsheet, and my team stitches it together. It takes most of Friday.
Deepak (Sales): And how accurate has that been?
Ananya (Kestrel Freight): Honestly, not great. Last quarter we committed 42 crore and landed 36. That was the second miss in a row, and the board noticed.
Deepak (Sales): That's a big gap. Why do you think the numbers drift so much?
Ananya (Kestrel Freight): Part of it is reps not updating stages. Deals sit in "negotiation" for weeks after they've gone quiet.
Deepak (Sales): I imagine that's also why leadership froze hiring until the forecast is reliable?
Ananya (Kestrel Freight): Hmm, there's a hiring discussion going on, yes. I wouldn't say it's only because of the forecast.
Deepak (Sales): Understood. And your managers, I'd guess they're spending a lot of time on reporting instead of coaching?
Ananya (Kestrel Freight): Some of them, maybe. I haven't really looked at that.
Deepak (Sales): If the forecast were within five percent, what would that be worth to you?
Ananya (Kestrel Freight): I'd have to think about it. It would definitely make the board meeting easier.
Deepak (Sales): Who else would be involved in evaluating something like this?
Ananya (Kestrel Freight): Our CFO, Vikram, would need to sign off on anything over budget. And IT will want a security review.
Deepak (Sales): Is there a date you're working towards?
Ananya (Kestrel Freight): The next board meeting is in March. I'd like a better story by then.
$$,
       NULL;

-- 3) The seller's PIC for that session
INSERT INTO BUSINESS_PROBLEM (PROBLEM_ID, SESSION_ID, PROBLEM_TEXT, CREATED_AT) VALUES
 ('p-0001', 'sample-0001', 'Revenue forecasts are consistently inaccurate leading to missed targets', CURRENT_TIMESTAMP()),
 ('p-0002', 'sample-0001', 'Sales managers spend too much time on manual pipeline reporting', CURRENT_TIMESTAMP());

INSERT INTO IMPACT (IMPACT_ID, PROBLEM_ID, IMPACT_TEXT, CREATED_AT) VALUES
 ('i-0001', 'p-0001', 'Missed the quarterly number, damaging credibility with the board', CURRENT_TIMESTAMP()),
 ('i-0002', 'p-0001', 'Hiring plan frozen because leadership does not trust the forecast', CURRENT_TIMESTAMP()),
 ('i-0003', 'p-0002', 'Less time for deal coaching', CURRENT_TIMESTAMP());

INSERT INTO ROOT_CAUSE (ROOT_CAUSE_ID, PROBLEM_ID, ROOT_CAUSE_TEXT, CREATED_AT) VALUES
 ('r-0001', 'p-0001', 'Reps do not update CRM opportunity stages consistently', CURRENT_TIMESTAMP()),
 ('r-0002', 'p-0001', 'Forecast is rolled up manually in spreadsheets every Friday', CURRENT_TIMESTAMP()),
 ('r-0003', 'p-0002', 'Data is spread across CRM, billing and spreadsheets', CURRENT_TIMESTAMP());

-- Useful query: every audit, flattened
-- SELECT s.COMPANY, s.EVALUATION_JSON:recommendation::STRING AS verdict,
--        p.value:business_problem::STRING AS problem,
--        p.value:quantification_identified::STRING AS quantification
-- FROM DEMO_SESSION s, LATERAL FLATTEN(input => s.EVALUATION_JSON:business_problem_analysis) p;
