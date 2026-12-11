-- AI Sales Discovery Auditor — Snowflake schema
-- Source: database AI_DISCOVERY_DEMO, schema DEMO
-- Structure only; no customer or prospect data is included in this repo.

CREATE DATABASE IF NOT EXISTS AI_DISCOVERY_DEMO;
CREATE SCHEMA IF NOT EXISTS AI_DISCOVERY_DEMO.DEMO;
USE SCHEMA AI_DISCOVERY_DEMO.DEMO;

-- One row per discovery call that is audited
CREATE TABLE IF NOT EXISTS DEMO_SESSION (
    SESSION_ID         VARCHAR,
    PROSPECT_NAME      VARCHAR,
    COMPANY            VARCHAR,
    CREATED_AT         TIMESTAMP_NTZ(9),
    EVALUATION_STATUS  VARCHAR,
    EVALUATION_JSON    VARIANT,
    TRANSCRIPT_TEXT    VARCHAR,
    BOT_ID             VARCHAR      -- meeting-recorder bot id (Recall.ai)
);

-- Business problems surfaced in a session
CREATE TABLE IF NOT EXISTS BUSINESS_PROBLEM (
    PROBLEM_ID    VARCHAR,
    SESSION_ID    VARCHAR,          -- -> DEMO_SESSION.SESSION_ID
    PROBLEM_TEXT  VARCHAR,
    CREATED_AT    TIMESTAMP_NTZ(9)
);

-- Root causes behind each business problem
CREATE TABLE IF NOT EXISTS ROOT_CAUSE (
    ROOT_CAUSE_ID    VARCHAR,
    PROBLEM_ID       VARCHAR,       -- -> BUSINESS_PROBLEM.PROBLEM_ID
    ROOT_CAUSE_TEXT  VARCHAR,
    CREATED_AT       TIMESTAMP_NTZ(9)
);

-- Business impact of each problem
CREATE TABLE IF NOT EXISTS IMPACT (
    IMPACT_ID    VARCHAR,
    PROBLEM_ID   VARCHAR,           -- -> BUSINESS_PROBLEM.PROBLEM_ID
    IMPACT_TEXT  VARCHAR,
    CREATED_AT   TIMESTAMP_NTZ(9)
);

-- Versioned evaluator (auditor) prompts; one is active at a time
CREATE TABLE IF NOT EXISTS EVALUATOR_PROMPT (
    PROMPT_ID    VARCHAR,
    PROMPT_TEXT  VARCHAR,
    IS_ACTIVE    BOOLEAN,
    CREATED_AT   TIMESTAMP_NTZ(9)
);

-- Assembled LLM inputs (system prompt + user content) per evaluation
CREATE TABLE IF NOT EXISTS EVAL_INPUT (
    EVAL_ID      VARCHAR,
    SYS_PROMPT   VARCHAR,
    USR_CONTENT  VARCHAR
);
