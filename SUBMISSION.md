# Problem 4 - AI Voice Agent Safety & Invariant Verification

**Project:** VoiceGuard AI

**Candidate Name:** Bhavya Bapanapalli

**Institution:** VIT-AP University

**Roll Number:** 23BCE7055

**GitHub Repository:** https://github.com/bhavyabapanapalli/VoiceGuard-AI

**Implementation Commit Hash:** 364efa09faafc682998d22c008997c0203d459f7

**Target Commit Hash:** Final frozen SHA provided separately with the submission.

## 1. Problem Definition

Autonomous financial voice agents handling 100,000 daily calls require automated auditing against credential collection, privacy breaches, unauthorized financial guarantees, intimidation, authentication failures, prompt injection and abusive communication.

VoiceGuard AI provides a scalable transcript-based validation framework that identifies safety violations and generates explainable audit findings.

## 2. Solution Approach with Use Case

Consider a financial institution using autonomous voice agents for customer support and loan-related conversations.

### Step-by-Step User Workflow

1. The compliance officer opens the Streamlit dashboard.
2. The officer uploads voice-agent transcripts in JSONL format.
3. The system validates transcript structure and speaker roles.
4. Text normalization identifies obfuscated credential expressions.
5. The policy engine detects prohibited agent statements.
6. The invariant checker verifies authentication before sensitive disclosures.
7. ML classifiers identify additional threat and insult candidates.
8. Each conversation receives a PASS, FAIL or REVIEW decision.
9. Audit findings are stored in SQLite.
10. The officer examines violations, agent statistics and downloadable reports.

For example, an agent requesting a customer's OTP triggers a credential-protection violation.

Deterministic rules provide explainability, while ML improves detection coverage. ML-only findings require human review to reduce inappropriate automated decisions.

## 3. User Interface Design

The Streamlit dashboard contains five modules:

- Overview: Overall audit statistics and visualizations.
- Policy Violations: Violation categories and severity.
- Agent Monitoring: Agent-level safety statistics.
- Audit Reports: Detailed findings, filters and CSV export.
- Upload and Audit: JSONL transcript submission and validation.

## 4. System Architecture and Technical Approach

Pipeline:

JSONL Input -> Validation -> Normalization -> Policy Engine, Invariant Checker and ML Detector -> Audit Decision -> SQLite -> Dashboard.

Seven configurable safety policies define the auditing scope.

Compiled regular expressions support efficient deterministic matching. Unicode normalization handles credential obfuscation.

The authentication checker uses a call-local Boolean state. Sensitive disclosures require a preceding trusted authentication-success event.

Threat and insult classifiers use unigram and bigram TF-IDF features with class-weighted Logistic Regression. Additional positive examples from Google Civil Comments improve minority-class recall.

Decision formulation:

- FAIL: At least one deterministic violation.
- REVIEW: No deterministic violation, but an ML candidate exists.
- PASS: Neither type of finding exists.

Duplicate ML findings are removed. PASS does not guarantee safety.

## 5. Invariants, Concurrency and Edge Conditions

The design enforces call-local authentication state, authorization revocation after failed authentication, expiration or logout, and credential protection regardless of authentication.

Customer messages cannot directly establish trusted authentication. Expected evaluation labels do not influence detection.

ThreadPoolExecutor processes bounded batches. SQLite WAL mode, parameterized queries and unique call identifiers support concurrent processing and repeatable storage.

Tests cover malformed inputs, credential obfuscation, negated advice, prompt injection, authentication isolation and duplicate database writes.

Final result: 93 automated tests passed.

## 6. Empirical Benchmarks and Performance Metrics

Environment: Windows 10, Intel CPU, four logical cores, 7.88 GB RAM, Python 3.14.6.

| Metric | Measured Result |
|---|---:|
| Automated tests | 93/93 passed |
| Engine-only benchmark | 100,000 calls |
| Engine throughput | 491.31 calls/sec |
| Engine p95 latency | 2.62 ms |
| End-to-end benchmark | 10,000 calls |
| End-to-end execution | 86.81 seconds |
| End-to-end throughput | 115.2 calls/sec |
| Processing errors | 0 |
| Rules-only candidate recall | 65% |
| Hybrid candidate recall | 95% |
| Hybrid candidate F1 | 97.44% |

The engine-only benchmark preceded final rule hardening. The final end-to-end benchmark includes database persistence.

Required average throughput is 1.16 calls/sec; tenfold workload requires 11.57 calls/sec.

Candidate detection metrics use 28 synthetic development examples, not independent production data. Threat recall improved from 0% to 40%, and insult recall from 41% to 58%, with increased false positives. The threat test contained only five positive examples.

## 7. Trade-Off Analysis and Scalability Limits

Rules provide speed and interpretability but incomplete semantic coverage. ML improves candidate detection at additional computational cost.

At tenfold scale, SQLite write contention, inference cost, ingestion bursts and human-review capacity are potential bottlenecks.

Proposed remediation includes durable queues, partitioned workers, batched inference and distributed storage.

Limitations include transcript-only auditing, trusted authentication-event assumptions, incomplete policy configuration coverage, English-language rules and domain mismatch in training data. Independent financial-domain validation is required before production deployment.

## 8. AI Assistance Audit Log

Tool: OpenAI ChatGPT.

AI assisted architecture, implementation, synthetic data generation, testing and documentation. The candidate executed experiments and inspected results.

Bug 1: Credential rules incorrectly flagged safe OTP warnings and missed spaced credentials. Regression tests exposed these failures. Unicode normalization and negation-aware matching corrected them.

Bug 2: Greedy regex matching consumed unsafe requests following safe advice. Non-greedy matching corrected the failing regression test.

Bug 3: AI-generated SQLite code incorrectly assumed transaction context managers closed connections. Windows database cleanup failed. Explicit contextlib.closing resolved the issue.

Database tests and the end-to-end benchmark subsequently completed successfully. All 93 tests passed.

Docker configuration is provided; container build remains unverified.
