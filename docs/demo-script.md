# Demo script: Pramāṇa for a sales leader (10 minutes)

**Audience:** CRO / VP Sales / Head of Sales Engineering
**Goal of the demo:** agree that "deals advancing on unconfirmed discovery" is a problem worth measuring,
and get a pilot on 10 real calls.

This follows the same discipline the tool enforces: confirm the problem first, then show the product.

---

## 0. Before the demo (2 min, in discovery)

Don't open the app yet. Ask:

- "When a deal slips late in the quarter, what's usually the reason when you look back?"
- "How do you know today whether a rep's discovery is real, or what they *hope* the customer said?"
- "How many calls a week can your managers actually listen to?"

*Listen for: forecast misses, deals stalling at proposal or procurement, managers relying on rep summaries.
Note their exact words, because you'll use them in step 2.*

## 1. Set up the story (1 min)

> "Let me show you what one of your reps sees after a discovery call. This is a fictional deal:
> Kestrel Freight, a logistics company. The rep is confident they have a forecasting problem worth solving."

Open a session. Enter the **PIC** from `examples/sample_pic.md`: two business problems, their impacts and root causes.

> "This is the rep's version of events. It's what would normally go into the CRM and the forecast call."

## 2. Capture the call (1 min)

Show the **Start Recording** box: paste a meeting link and a bot joins the call.
For the demo, expand **paste transcript manually** and paste `examples/sample_transcript.txt`.

> "In production the transcript arrives automatically when the call ends. Nothing leaves your Snowflake
> account except the bot joining the meeting."

## 3. Run the audit (1 min)

Click **Run Evaluation**. While it runs:

> "Claude is running inside Snowflake Cortex. It checks every claim the rep made against what the
> *customer* actually said. The rep's own statements don't count as evidence."

## 4. Walk the report (3 min): this is the aha moment

1. **Verdict: DO NOT ADVANCE.** Pause on it.
   > "The rep would have taken this to a demo. The evidence says not yet."
2. **Evidence gate, problem 1.** Problem ✓ and root cause ✓. That's real.
   Impact △: *"I wouldn't say it's only because of the forecast."*
   Quantification △: *"I'd have to think about it."*
   > "There's a real problem but no number the customer owns. That's the deal that stalls at procurement."
3. **Problem 2: all hypothesis or missing.**
   > "That one was entirely the rep's idea. The customer never agreed to it."
4. **Questions for next call.** Open the expander.
   > "Instead of a demo, the rep's next call has five specific questions and a request to meet the CFO."
5. **Qualification health.** Economic buyer named but not engaged, budget missing, compelling event confirmed (March board).

Tie it back to their words from step 0:
> "You said deals slip at [their words]. This is where that shows up, weeks earlier."

## 5. Why it's built this way (1 min, for technical stakeholders)

- Runs **inside your Snowflake account**: Streamlit in Snowflake + Cortex. Transcripts stay under your existing governance and RBAC.
- Every audit is a **VARIANT row**, so you can query the whole pipeline with SQL
  ("show me every deal in commit where quantification isn't confirmed").
- The rubric is a **versioned table**, so you can tune it to your sales method (MEDDPICC, etc.) without redeploying.

## 6. Close (1 min)

> "Would it be worth running this on 10 of last month's discovery calls, and comparing what it flags
> with what actually happened to those deals?"

Agree on: which calls, who reviews the results, and a date to review together.

---

### Likely objections

| Objection | Response |
|---|---|
| "Reps will feel policed." | Position it as prep for the next call, not a scorecard. The output is questions to ask. |
| "We already have Gong / Chorus." | Those summarise and search calls. This tests the rep's specific claims against the customer's words and gives a go / no-go. The two complement each other. |
| "Security will block call recording + AI." | The model runs in your Snowflake account via Cortex. The only external service is the meeting bot, which manual upload avoids entirely. |
| "LLMs hallucinate." | Every grade comes with the quoted customer evidence, so a manager can check it in seconds. |
