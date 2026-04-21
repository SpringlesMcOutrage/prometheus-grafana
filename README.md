# 📈 Bank Transaction Monitor — Prometheus + Grafana

> Bank transaction simulator with Prometheus metrics and a pre-built Grafana dashboard.

---

## 💡 Concept

The same Bank Transaction Logger app from the EFK lab, extended with a `/metrics` HTTP endpoint. Prometheus scrapes it every 15 seconds and Grafana visualizes the data in real time.

```
[Python app] → /metrics → [Prometheus] → [Grafana dashboard]
```

---

## 📊 Metrics Exposed

| Metric | Type | Description |
|--------|------|-------------|
| `bank_transactions_total` | Counter | Total transactions (labels: status, type, currency) |
| `bank_transaction_amount_uah` | Histogram | Transaction amount in UAH equivalent |
| `bank_transaction_latency_ms` | Histogram | Processing latency in ms (approved only) |
| `bank_active_warnings_total` | Counter | Suspicious activity events (label: reason) |
| `bank_errors_total` | Counter | Declined transactions (label: reason) |
| `bank_risk_score` | Histogram | Risk score of flagged transactions |

---

## 🏗️ Architecture

```
prometheus-grafana/
├── docker-compose.yml
├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── main.py                        # simulator + metrics endpoint
├── prometheus/
│   └── prometheus.yml                 # scrape config
└── grafana/
    ├── dashboards/
    │   └── bank-dashboard.json        # auto-provisioned dashboard
    └── provisioning/
        ├── datasources/prometheus.yml
        └── dashboards/dashboard.yml
```

---

## 🚀 Running

```bash
docker compose up --build -d
```

| Service | URL | Credentials |
|---------|-----|-------------|
| App metrics | http://localhost:8000/metrics | — |
| Prometheus | http://localhost:9090 | — |
| Grafana | http://localhost:3000 | admin / admin123 |

The **Bank Transaction Monitor** dashboard loads automatically on first start.

---

## 📉 Dashboard Panels

- **Transaction Rate** — approved / flagged / declined per minute (timeseries)
- **Total / Approved / Declined / Flagged** — live counters (stat panels)
- **Error Rate %** and **Warning Rate %** — calculated over 5m window
- **Amount Distribution** — p50 / p90 / p99 in UAH (histogram quantiles)
- **Latency** — p50 / p90 / p99 processing time in ms
- **By Type** — donut chart (transfer, payment, withdrawal, deposit, purchase)
- **By Currency** — donut chart (UAH, USD, EUR)
- **Decline Reasons** — bar chart (insufficient_funds, card_blocked, etc.)
- **Warning Reasons** — bar chart (large_amount, unusual_country, etc.)
- **Risk Score** — p50 / p90 quantile trend

---

## ⏹️ Stop / Restart

```bash
# Stop
docker compose down

# Start again
docker compose up -d
```

---

## 📋 Requirements

- [Docker](https://docs.docker.com/get-docker/) ≥ 24
- [Docker Compose](https://docs.docker.com/compose/) plugin
