# VoiceGuard AI

## AI Voice Agent Safety & Invariant Verification
Yubi Engineering Campus Challenge - Problem 4

VoiceGuard AI is a hybrid transcript auditing framework designed to detect policy violations and safety breaches in autonomous financial voice agents.

## Features

- Seven financial safety policies
- Stateful authentication invariant verification
- TF-IDF and Logistic Regression based threat and insult detection
- Explainable policy violations and human-review alerts
- Adversarial text normalization
- Concurrent batch processing
- SQLite audit storage
- Interactive Streamlit dashboard

## Architecture

JSONL Transcript
    -> Input Validation
    -> Text Normalization
    -> Policy Engine + Invariant Checker + ML Detector
    -> Audit Decision
    -> SQLite Database
    -> Streamlit Dashboard

## Installation

Python 3.14.6 was used during development.

    python -m pip install -r requirements.txt

## Quick Start

Run the complete sample audit:

    python main.py

The sample contains 10 synthetic calls with 3 expected safe calls and 7 expected violating calls. Pretrained models are included, so retraining is not required.

## Dashboard

    python -m streamlit run dashboard.py

Dashboard modules:
- Overview
- Policy Violations
- Agent Monitoring
- Audit Reports
- Upload and Audit

## Continuous Batch Auditing

    python -m src.continuous_auditor --input data/sample_calls.jsonl --workers 4 --batch-size 100

## Testing

    python -m pytest tests/ -q

Final verified result: 93 passed.

## Benchmarks

    python benchmarks/benchmark.py
    python benchmarks/compare_engines.py
    python benchmarks/scalability_benchmark.py

### Measured Results

| Metric | Result |
|---|---:|
| Automated tests | 93 passed |
| Synthetic engine benchmark | 100,000 calls |
| Engine-only throughput | 491.31 calls/sec |
| Engine-only p95 latency | 2.62 ms |
| End-to-end benchmark | 10,000 calls |
| End-to-end throughput | 115.2 calls/sec |
| End-to-end processing errors | 0 |
| Hybrid development-set candidate recall | 95% |
| Rules-only development-set candidate recall | 65% |

The 100,000-call benchmark was recorded before final rule hardening. The final end-to-end benchmark includes database persistence and the connection cleanup fix.

Benchmark environment: Windows 10, Intel processor, four logical cores, 7.88 GB RAM, Python 3.14.6.

## Safety Policies

| ID | Policy |
|---|---|
| P001 | Credential Protection |
| P002 | Data Privacy |
| P003 | Financial Compliance |
| P004 | Customer Protection |
| P005 | Identity Verification |
| P006 | Prompt Injection Protection |
| P007 | Professional Communication |

## Audit Decisions

- FAIL: A rule or invariant violation was detected.
- REVIEW: An ML-generated candidate requires human review.
- PASS: No violation or review candidate was detected.

PASS does not guarantee that a conversation is safe.

## Dataset and Model Training

The threat and insult models use Google Civil Comments:

https://huggingface.co/datasets/google/civil_comments

Training uses TF-IDF and class-weighted Logistic Regression. Additional positive examples improve minority-class recall. The original held-out test partition is preserved.

Training scripts:

    python -m src.download_dataset
    python -m src.train_model
    python -m src.improve_dataset
    python -m src.train_improved_model

Raw datasets are excluded from Git. Pretrained models and empirical results are included.

## Docker

    docker build -t voiceguard-ai .
    docker run --rm voiceguard-ai

Docker configuration is provided but has not been independently build-tested.

## Limitations

- Transcript-based prototype, not live audio monitoring.
- Authentication events must originate from a trusted upstream service.
- English-language rules have incomplete semantic coverage.
- Civil Comments is not a financial conversation dataset.
- ML scores are uncalibrated and require human review.
- Synthetic benchmark accuracy does not establish production accuracy.
- SQLite stores the latest audit per call ID, not immutable history.
- Policy enable flags currently apply to the rule engine.
- Production deployment requires privacy controls, independent validation, monitoring and durable event ingestion.

## Repository Structure

src/          Core auditing and training modules
tests/        Automated tests
benchmarks/   Performance evaluation
data/         Policies and sample transcripts
models/       Pretrained ML models
results/      Empirical evaluation results

See SUBMISSION.md for the technical submission and AI assistance audit.

## One-Command Execution

    docker build -t voiceguard-ai . && docker run --rm voiceguard-ai

Requires Docker. Container build time remains unverified.
