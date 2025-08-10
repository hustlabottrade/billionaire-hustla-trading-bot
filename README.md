# Billionaire Hustla Trading Bot

## Overview
This is a fully automated trading bot that connects TradingView alerts to Moomoo broker via OpenD gateway.

## Setup

### 1. Deploy OpenD Gateway VM on GCP
- Use the `opend-setup/cloud-init.yaml` file as user data when creating an Ubuntu VM on GCP.
- This installs and starts OpenD automatically.

### 2. Deploy Webhook Server + Dashboard to Railway
- Deploy the `webhook-server` folder to Railway.
- Set environment variables from `.env.example`.
- Start the server and copy the `/webhook` URL.

### 3. Setup TradingView Alert
- Create alert in TradingView.
- Paste webhook URL.
- Use message format: `BHSIGNAL|ENTRY|LONG|SYMBOL:BTCUSD|QTY:0.001`.

### 4. Safety & Monitoring
- Use `KILL_SWITCH` environment variable or dashboard to pause trading.
- Start with small quantities.
- Monitor trades closely initially.

## Files
- `tradingview/billionaire-hustla-strategy.pine` — TradingView Pine Script strategy.
- `webhook-server/server.py` — Python Flask webhook server.
- `webhook-server/adapters/moomoo.py` — Moomoo broker adapter placeholder.
- `opend-setup/cloud-init.yaml` — GCP OpenD VM setup script.

---
