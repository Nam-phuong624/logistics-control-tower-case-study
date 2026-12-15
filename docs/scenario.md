# Scenario brief (shared context for ALL tasks)

> Mọi công ty, người, carrier và phỏng vấn trong dự án là **hư cấu (SIMULATED)**. Chỉ dữ liệu Olist là dữ liệu public thật (đã ẩn danh).

## Company

**Atlas Fulfillment** (fictional) is a 3PL operating in Brazil. For a marketplace client, it:

1. **First-mile:** picks up parcels at the seller's location (seller zip = real Olist data).
2. **Cross-dock:** sorts parcels at one of 6 hubs (located at real zip prefixes in SP, RJ, MG, PR, BA, PE).
3. **Line-haul:** moves parcels between hubs.
4. **Last-mile:** hands parcels to one of 5 partner carriers (fictional) for final delivery to the customer (customer zip = real Olist data).

The client's order history 2016–2018 = **Olist Brazilian E-Commerce Public Dataset** (Kaggle `olistbr/brazilian-ecommerce`, CC BY-NC-SA 4.0).

Mapping of real timestamps to the process:

| Olist column | Meaning in scenario |
|---|---|
| `order_purchase_timestamp` | Customer places order |
| `order_approved_at` | Payment approved, order released to seller |
| `order_delivered_carrier_date` | Atlas first-mile pickup from seller (PICKED_UP) |
| `order_delivered_customer_date` | Delivered to customer (DELIVERED) |
| `order_estimated_delivery_date` | Promised date shown to customer (SLA) |
| `freight_value` | Freight charged to the customer/seller |
| `review_score`, `review_comment_message` | Voice of customer |

## Problem (to be quantified in T01/T07, never invented)

- A share of orders is delivered after the promised date; late orders correlate with low review scores.
- Atlas has no single view of shipment status: carrier tracking lives in separate portals, emails and spreadsheets.
- Customer service receives many "Where is my order?" (WISMO) tickets.
- Exceptions (failed attempts, misroutes, damage) are detected late and handled manually.
- Freight cost per order is high for the North/Northeast lanes.

## Project

**Shipment Visibility & Exception Management (Control Tower), Phase 1**

- Sponsor: COO. Simulated duration: 12 weeks. Delivery method: Scrum (2-week sprints).
- You are the **Lead Business Analyst**.
- Expected solution space: unified tracking timeline, SLA risk prediction/flagging, exception queue & workflow, carrier performance scorecard, proactive customer notification, KPI dashboard.
- Out of scope (Phase 1): warehouse management (WMS), route optimisation, billing/invoicing engine, driver mobile app.

## Stakeholders (fictional)

| Role | Name (fictional) |
|---|---|
| COO (Sponsor) | Ricardo Alves |
| Head of Transportation | Fernanda Costa |
| Hub Operations Manager (SP hub) | Paulo Mendes |
| Carrier Relationship Manager | Juliana Rocha |
| Customer Service Lead | Camila Souza |
| Finance Controller | Marcos Lima |
| IT Lead / Solution Architect | André Nogueira |
| Seller Success Manager | Beatriz Martins |
| Data Analyst | Lucas Pereira |
| Partner carrier ops contact | (per carrier) |
| End customer | represented by Olist reviews |

## Synthetic data layer (designed in T03, generated in T04)

hub, carrier, carrier_service, lane_rate, shipment, shipment_event, delivery_exception, support_ticket, return_request, shipment_cost. All are anchored to real Olist keys and timestamps.
