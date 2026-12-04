# Yubi Engineering Campus Challenge

## Candidate Details

Name: YOUR_NAME
Institution: VIT-AP University
Registration Number: YOUR_REGISTRATION_NUMBER
Problem ID: 4
Problem Title: AI Voice Agent Safety & Invariant Verification
Repository: YOUR_GITHUB_URL
Target Commit: Final frozen commit SHA supplied in the submission form.

## 1. Problem Definition

Autonomous financial voice agents require continuous auditing against credential theft, privacy breaches, unauthorized financial guarantees, intimidation, authentication failures, prompt injection and abusive communication. The objective is a reproducible framework capable of processing the average workload of 100,000 daily calls while providing explainable safety findings.

## 2. Solution Approach

VoiceGuard AI combines deterministic policy rules, stateful invariant verification and statistical NLP classification. Deterministic violations produce FAIL decisions, while additional ML candidates produce REVIEW decisions for human investigation. PASS indicates absence of detected violations, not guaranteed safety.

The Streamlit dashboard provides policy analytics, agent monitoring, audit reports and transcript upload functionality.

## 3. Technical Architecture

JSONL transcripts enter a bounded batch-processing pipeline with schema validation. Unicode normalization and credential deobfuscation precede regular-expression policy matching.

The authentication invariant checker maintains call-local state. Sensitive account disclosures require a preceding trusted authentication-success event. Failed authentication, expiration and logout revoke authorization.

Threat and insult classifiers use unigram and bigram TF-IDF features with class-weighted Logistic Regression. Additional positive examples from Google Civil Comments address class imbalance. ML findings overlapping deterministic violations are deduplicated.

Concurrent auditing uses a thread pool with bounded batches. SQLite WAL mode, parameterized queries and unique call identifiers support persistent, repeatable audit processing.

## 4. Invariants and Edge Cases

Authentication state is isolated between calls. Customer messages cannot directly establish trusted authentication. Authentication does not authorize credential collection. Expected evaluation labels do not influence predictions.

Tests cover obfuscated credentials, negated security advice, prompt injection, authentication expiration, malformed inputs, concurrent execution and duplicate database writes.

The final automated test suite passed all 93 tests.

## 5. Empirical Evaluation

Environment: Windows 10, Intel CPU, four logical cores, 7.88 GB RAM and Python 3.14.6.

A sequential synthetic benchmark processed 100,000 calls in 203.537 seconds before final rule hardening, achieving 491.31 calls/second and 2.62 ms p95 latency.

The final end-to-end benchmark processed 10,000 synthetic calls in 86.81 seconds, including validation, concurrent inference and database persistence. Throughput was 115.2 calls/second with zero processing errors or rejected calls.

The required average throughput is 1.16 calls/second. A tenfold workload requires 11.57 calls/second.

On 28 synthetic development examples, rules-only candidate recall was 65%, compared with 95% for the hybrid approach. Hybrid candidate F1 was 97.44%. These examples informed development and are not an independent production evaluation.

Threat classifier recall improved from 0% to 40%, while insult recall improved from approximately 41% to 58%. False positives increased. The threat test contained only five positive examples.

## 6. Tradeoffs and Scaling

Deterministic rules provide explainability but limited semantic coverage. ML expands candidate detection at additional computational cost and requires human review.

At higher scale, SQLite write contention, inference cost, ingestion bursts and human-review capacity become bottlenecks. Proposed improvements include durable message queues, partitioned workers, batched inference, distributed storage and independent financial-domain evaluation.

Current limitations include trusted-event assumptions, incomplete policy configuration coverage, English-language rules and absence of live audio processing. Production safety is not established by synthetic benchmarks.

## 7. AI Assistance Audit

ChatGPT assisted with architecture, implementation, synthetic examples, tests and documentation. The candidate executed experiments and inspected outputs.

Bug 1: AI-generated credential rules incorrectly flagged "Never share your OTP" and missed spaced credentials. Regression tests exposed both errors. Unicode normalization and negation-aware matching corrected them.

Bug 2: A greedy credential pattern consumed a subsequent unsafe request after safe advice. Non-greedy matching corrected the failing mixed-sentence regression test.

Bug 3: AI-generated SQLite code assumed the connection context manager closed the connection. Windows temporary database cleanup failed after benchmarking. Explicit contextlib.closing corrected resource management. Database tests and the end-to-end benchmark subsequently completed successfully.

The final suite passed 93 tests. Docker build compatibility remains unverified.
