"""
Bank Transaction Logger — Prometheus Edition
=============================================
Той самий симулятор банківських транзакцій що і в EFK-лабі,
але тепер також надає метрики через HTTP /metrics endpoint
для збору Prometheus-ом.

Метрики:
  bank_transactions_total          — лічильник транзакцій (labels: status, type, currency)
  bank_transaction_amount_uah      — гістограма сум транзакцій в UAH-еквіваленті
  bank_transaction_latency_ms      — гістограма латентності обробки (INFO only)
  bank_active_warnings_total       — лічильник підозрілих операцій (label: reason)
  bank_errors_total                — лічильник помилок (label: reason)
  bank_risk_score                  — гістограма risk_score (WARNING only)
"""

import random
import time
import threading
import logging

from faker import Faker
from prometheus_client import (
    Counter, Histogram, start_http_server, REGISTRY
)

# ── Logging ───────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [BANK] %(levelname)s — %(message)s",
)
log = logging.getLogger("bank")

fake = Faker("uk_UA")

# ── Prometheus metrics ────────────────────────────────────────────────────────

transactions_total = Counter(
    "bank_transactions_total",
    "Total number of bank transactions",
    ["status", "type", "currency"],
)

transaction_amount = Histogram(
    "bank_transaction_amount_uah",
    "Transaction amount in UAH equivalent",
    buckets=[100, 500, 1000, 5000, 10000, 25000, 50000],
)

transaction_latency = Histogram(
    "bank_transaction_latency_ms",
    "Transaction processing latency in milliseconds",
    buckets=[50, 100, 200, 400, 800, 1600],
)

warnings_total = Counter(
    "bank_active_warnings_total",
    "Total suspicious activity events",
    ["reason"],
)

errors_total = Counter(
    "bank_errors_total",
    "Total declined transactions",
    ["reason"],
)

risk_score_hist = Histogram(
    "bank_risk_score",
    "Risk score of flagged transactions",
    buckets=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
)

# ── Constants ─────────────────────────────────────────────────────────────────

TRANSACTION_TYPES = ["transfer", "payment", "withdrawal", "deposit", "purchase"]
CURRENCIES        = ["UAH", "USD", "EUR"]
EXCHANGE          = {"UAH": 1.0, "USD": 39.5, "EUR": 43.0}
MERCHANTS         = [
    "Silpo", "Nova Poshta", "Rozetka", "Monobank", "YASNO",
    "McDonald's", "Uber", "Steam", "Netflix", "АЗС WOG",
]
ERROR_REASONS   = ["insufficient_funds", "card_blocked", "daily_limit_exceeded", "invalid_cvv", "expired_card"]
WARNING_REASONS = ["large_amount", "unusual_country", "frequent_transactions", "night_operation"]

# ── Simulation ────────────────────────────────────────────────────────────────

def simulate_approved():
    tx_type  = random.choice(TRANSACTION_TYPES)
    currency = random.choice(CURRENCIES)
    amount   = round(random.uniform(10, 5000), 2)
    latency  = random.randint(80, 400)
    amount_uah = amount * EXCHANGE[currency]

    transactions_total.labels(status="approved", type=tx_type, currency=currency).inc()
    transaction_amount.observe(amount_uah)
    transaction_latency.observe(latency)

    log.info(
        "Transaction approved | type=%s amount=%.2f %s latency=%dms",
        tx_type, amount, currency, latency,
    )


def simulate_warning():
    tx_type  = random.choice(TRANSACTION_TYPES)
    currency = random.choice(CURRENCIES)
    amount   = round(random.uniform(10000, 50000), 2)
    reason   = random.choice(WARNING_REASONS)
    score    = round(random.uniform(0.6, 0.95), 2)
    amount_uah = amount * EXCHANGE[currency]

    transactions_total.labels(status="flagged", type=tx_type, currency=currency).inc()
    transaction_amount.observe(amount_uah)
    warnings_total.labels(reason=reason).inc()
    risk_score_hist.observe(score)

    log.warning(
        "Suspicious activity | type=%s amount=%.2f %s reason=%s risk=%.2f",
        tx_type, amount, currency, reason, score,
    )


def simulate_error():
    tx_type  = random.choice(TRANSACTION_TYPES)
    currency = random.choice(CURRENCIES)
    amount   = round(random.uniform(100, 20000), 2)
    reason   = random.choice(ERROR_REASONS)
    amount_uah = amount * EXCHANGE[currency]

    transactions_total.labels(status="declined", type=tx_type, currency=currency).inc()
    transaction_amount.observe(amount_uah)
    errors_total.labels(reason=reason).inc()

    log.error(
        "Transaction declined | type=%s amount=%.2f %s reason=%s",
        tx_type, amount, currency, reason,
    )


# ── Main loop ─────────────────────────────────────────────────────────────────

def run():
    log.info("Bank Transaction Logger (Prometheus edition) started")
    log.info("Metrics available at http://0.0.0.0:8000/metrics")

    while True:
        roll = random.random()
        if roll < 0.70:
            simulate_approved()
        elif roll < 0.88:
            simulate_warning()
        else:
            simulate_error()

        # Occasional burst
        if random.random() < 0.15:
            for _ in range(random.randint(2, 4)):
                simulate_approved()
                time.sleep(0.1)

        time.sleep(random.uniform(1.0, 3.0))


if __name__ == "__main__":
    # Start Prometheus HTTP server in background thread
    start_http_server(8000)
    # Run simulation in main thread
    run()
