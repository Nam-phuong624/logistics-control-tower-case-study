#!/usr/bin/env python3
"""Synthetic operational layer for Atlas Fulfillment (T04), implementing
deliverables/01-data/synthetic-data-spec.md (SDS-001).

  python src/synthetic/generate.py --seed 42            # full run, writes parquet + DuckDB schema `syn`
  python src/synthetic/generate.py --seed 42 --limit 500  # quick run on the first 500 shipments (no DB write)

generate(seed, limit) -> dict[str, DataFrame] is the pure entry point (reads raw.* read-only).
Everything is vectorised (numpy/pandas) and driven by ONE rng = default_rng(seed) in a fixed order,
so the same seed gives byte-identical tables (VR-14). Public Olist data is never modified (VR-16);
all values produced here are SIMULATED except columns copied from raw (REAL) or computed from it (DERIVED).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "warehouse.duckdb"
SYN_DIR = ROOT / "data" / "synthetic"
SAMPLES = ROOT / "data" / "samples"
OUT_DOC = ROOT / "deliverables" / "01-data" / "synthetic_outputs"

CUTOFF = pd.Timestamp("2018-10-17 23:59:59")  # data cut-off date (D-020)
CUTOFF_S = int(CUTOFF.timestamp())
DAY = 86400
TABLES = ["hub", "carrier", "carrier_service", "lane_rate", "shipment", "shipment_event",
          "delivery_exception", "support_ticket", "return_request", "shipment_cost"]

# ---- D-015: hubs at real zip prefixes --------------------------------------------------------
HUBS = [  # hub_id, code, name, state, zip prefix, capacity
    ("H01", "SP", "Atlas Hub Sao Paulo", "SP", "08290", 12000),
    ("H02", "RJ", "Atlas Hub Rio de Janeiro", "RJ", "22790", 6000),
    ("H03", "MG", "Atlas Hub Belo Horizonte", "MG", "30140", 5000),
    ("H04", "PR", "Atlas Hub Curitiba", "PR", "80240", 4000),
    ("H05", "BA", "Atlas Hub Salvador", "BA", "41830", 3000),
    ("H06", "PE", "Atlas Hub Recife", "PE", "51020", 3000),
]
# ---- D-016: fictional carriers ---------------------------------------------------------------
ALL_STATES = ["AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE",
              "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO"]
NE = ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"]
NORTH = ["AC", "AP", "AM", "PA", "RO", "RR", "TO"]
CARRIERS = [  # id, name, coverage, selection_weight, quality_factor, price_index
    ("C01", "Alvorada Express", ["SP", "RJ", "MG", "ES"], 1.0, 1.0, 1.00),
    ("C02", "Cruzeiro Log", ["SP", "PR", "SC", "RS"], 1.0, 0.8, 0.95),
    ("C03", "Boreal Entregas", ALL_STATES, 0.15, 1.3, 1.05),
    ("C04", "Delta Norte", NE + NORTH, 1.0, 1.8, 1.10),
    ("C05", "Estrela Central", ["RJ", "MG", "ES", "GO", "DF", "MT", "MS"], 1.0, 1.1, 0.98),
]
# ---- D-017 exceptions, D-018 tickets/returns -------------------------------------------------
EXC_TYPES = ["CAPACITY_DELAY", "MISROUTED", "CUSTOMER_ABSENT", "ADDRESS_ISSUE", "WEATHER", "DAMAGED"]
EXC_P_LATE = np.array([0.30, 0.20, 0.15, 0.12, 0.10, 0.13])
EXC_P_ONTIME = np.array([0.05, 0.05, 0.35, 0.25, 0.10, 0.20])
P_EXC_ONTIME, P_EXC_LATE = 0.03, 0.30
RESOLUTIONS = {"ADDRESS_ISSUE": ["REATTEMPT", "REFUND"], "CUSTOMER_ABSENT": ["REATTEMPT"], "DAMAGED": ["REFUND", "CLAIM"],
               "MISROUTED": ["REROUTE"], "CAPACITY_DELAY": ["NONE"], "WEATHER": ["NONE"]}
FAILED_SURCHARGE = 4.50
K_RANGE = (0.75, 0.95)
K_TARGET_RATIO = 0.85  # median total_cost / freight_charged we steer to (inside CT-01 [0.70, 1.00])
RETURN_P = 0.015
BANDS = [("B1", 0.0, 1.0), ("B2", 1.0, 5.0), ("B3", 5.0, 15.0), ("B4", 15.0, float("inf"))]


# ===================================================================================================
def haversine(lat1, lng1, lat2, lng2):
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lng2 - lng1) * p / 2) ** 2)
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def to_s(ts: pd.Series) -> np.ndarray:
    """datetime64 -> epoch seconds (float, NaN for NaT)."""
    out = ts.astype("datetime64[s]").astype("int64").astype(float)
    return np.where(ts.isna(), np.nan, out)


def to_ts(sec) -> pd.Series:
    s = pd.Series(sec)
    return pd.to_datetime(s, unit="s").where(s.notna())


def pick(rng, p_rows: np.ndarray) -> np.ndarray:
    """Vectorised categorical draw: p_rows (m, k) -> column index (m,)."""
    cum = np.cumsum(p_rows / p_rows.sum(axis=1, keepdims=True), axis=1)
    u = rng.random(len(p_rows))[:, None]
    return np.minimum((cum < u).sum(axis=1), p_rows.shape[1] - 1)


def band_of(kg: np.ndarray) -> np.ndarray:
    return np.select([kg <= 1, kg <= 5, kg <= 15], ["B1", "B2", "B3"], "B4")


# ===================================================================================================
def load_inputs(con, limit):
    items = con.execute("""
        SELECT i.order_id, i.seller_id, i.price, i.freight_value, p.product_category_name AS cat,
               p.product_weight_g AS w, p.product_length_cm AS l, p.product_height_cm AS h, p.product_width_cm AS wd
        FROM raw.order_items i LEFT JOIN raw.products p USING (product_id)""").df()
    for c in ["w", "l", "h", "wd"]:  # D: category median, then global median
        cat_med = items.groupby("cat")[c].transform("median")
        items[c] = items[c].fillna(cat_med).fillna(items[c].median())
    items["vol_kg"] = items.l * items.h * items.wd / 6000.0
    g = items.groupby(["order_id", "seller_id"], sort=True).agg(
        n_items=("price", "size"), freight_charged=("freight_value", "sum"), price_sum=("price", "sum"),
        weight_g=("w", "sum"), vol_kg=("vol_kg", "sum")).reset_index()
    orders = con.execute("""
        SELECT order_id, customer_id, order_status, order_purchase_timestamp AS purchase_at, order_approved_at,
               order_delivered_carrier_date AS picked_up_at, order_delivered_customer_date AS delivered_at,
               order_estimated_delivery_date AS promised_at
        FROM raw.orders WHERE order_delivered_carrier_date IS NOT NULL""").df()
    sh = g.merge(orders, on="order_id", how="inner")
    sellers = con.execute("SELECT seller_id, seller_zip_code_prefix AS s_zip, seller_state AS s_state FROM raw.sellers").df()
    cust = con.execute("SELECT customer_id, customer_zip_code_prefix AS c_zip, customer_state AS c_state FROM raw.customers").df()
    rev = con.execute("""SELECT order_id, arg_max(review_score, review_answer_timestamp) AS review_score
                         FROM raw.order_reviews GROUP BY 1""").df()
    sh = sh.merge(sellers, on="seller_id", how="left").merge(cust, on="customer_id", how="left").merge(rev, on="order_id", how="left")
    # scope (D-020)
    status = np.select(
        [(sh.order_status == "delivered") & sh.delivered_at.notna(), sh.order_status == "shipped", sh.order_status == "canceled"],
        ["DELIVERED", "SHIPPED", "RETURNED"], "OUT")
    sh["status"] = status
    sh = sh[sh.status != "OUT"].sort_values(["order_id", "seller_id"]).reset_index(drop=True)
    if limit:
        sh = sh.head(limit).reset_index(drop=True)
    geo = con.execute("""SELECT geolocation_zip_code_prefix AS zip, median(geolocation_lat) AS lat, median(geolocation_lng) AS lng
                         FROM raw.geolocation GROUP BY 1""").df()
    st_geo = con.execute("""SELECT geolocation_state AS state, avg(geolocation_lat) AS lat, avg(geolocation_lng) AS lng
                            FROM raw.geolocation GROUP BY 1""").df()
    return sh, geo, st_geo


def coords(zips: pd.Series, states: pd.Series, geo: pd.DataFrame, st_geo: pd.DataFrame):
    z = geo.set_index("zip")
    lat, lng = zips.map(z.lat), zips.map(z.lng)
    miss = lat.isna()
    s = st_geo.set_index("state")
    lat = lat.where(~miss, states.map(s.lat))
    lng = lng.where(~miss, states.map(s.lng))
    return lat.to_numpy(float), lng.to_numpy(float), miss.to_numpy()


# ===================================================================================================
def generate(seed: int = 42, limit: int | None = None, con=None) -> dict[str, pd.DataFrame]:
    own = con is None
    if own:
        con = duckdb.connect(str(DB), read_only=True)
    sh, geo, st_geo = load_inputs(con, limit)
    if own:
        con.close()
    rng = np.random.default_rng(seed)
    n = len(sh)

    # ---- hub ---------------------------------------------------------------------------------
    gz = geo.set_index("zip")
    hub = pd.DataFrame(HUBS, columns=["hub_id", "hub_code", "hub_name", "state", "zip_code_prefix", "daily_capacity"])
    hub["lat"] = hub.zip_code_prefix.map(gz.lat)
    hub["lng"] = hub.zip_code_prefix.map(gz.lng)
    if hub[["lat", "lng"]].isna().any().any():
        raise SystemExit("hub zip prefix missing from geolocation (VR-13)")

    # ---- carriers ----------------------------------------------------------------------------
    carrier = pd.DataFrame([(c[0], c[1], ",".join(c[2]), c[3], c[4], c[5]) for c in CARRIERS],
                           columns=["carrier_id", "carrier_name", "coverage_states", "selection_weight", "quality_factor", "price_index"])
    cs = pd.DataFrame([(c[0], sl, z, tt) for c in CARRIERS for sl in ["STANDARD", "EXPRESS"]
                       for z, tt in [("Z1", 2.0), ("Z2", 4.0), ("Z3", 7.0)]],
                      columns=["carrier_id", "service_level", "zone", "target_transit_days"])
    cs.loc[cs.service_level == "EXPRESS", "target_transit_days"] = np.round(cs.target_transit_days * 0.6 * 2) / 2

    # ---- hub assignment (GR-02) ----------------------------------------------------------------
    slat, slng, smiss = coords(sh.s_zip, sh.s_state, geo, st_geo)
    clat, clng, cmiss = coords(sh.c_zip, sh.c_state, geo, st_geo)
    hlat, hlng = hub.lat.to_numpy(), hub.lng.to_numpy()
    d_s = haversine(slat[:, None], slng[:, None], hlat[None, :], hlng[None, :])
    d_c = haversine(clat[:, None], clng[:, None], hlat[None, :], hlng[None, :])
    o_idx, d_idx = d_s.argmin(axis=1), d_c.argmin(axis=1)
    dist_dest = d_c.min(axis=1)
    zone = np.select([dist_dest <= 150, dist_dest <= 600], ["Z1", "Z2"], "Z3")

    # ---- time anchors and flags --------------------------------------------------------------
    P, D, PR = to_s(sh.picked_up_at), to_s(sh.delivered_at), to_s(sh.promised_at)
    delivered = (sh.status == "DELIVERED").to_numpy()
    shipped = (sh.status == "SHIPPED").to_numpy()
    returned = (sh.status == "RETURNED").to_numpy()
    lost = shipped & (PR + 30 * DAY < CUTOFF_S)
    status = np.where(delivered, "DELIVERED", np.where(lost, "LOST", np.where(shipped, "IN_TRANSIT", "RETURNED")))
    late_day = delivered & (sh.delivered_at.dt.normalize() > sh.promised_at.dt.normalize()).to_numpy()
    is_late = late_day | lost
    days_late = np.where(late_day, (D - PR) / DAY, np.nan)
    dq_ts = delivered & (D < P)
    dq_appr = (sh.picked_up_at < sh.order_approved_at).fillna(False).to_numpy() & ~dq_ts
    dq = np.select([dq_ts, dq_appr, smiss | cmiss], ["DQ_TIMESTAMP_ORDER", "DQ_PICKUP_BEFORE_APPROVED", "DQ_NO_GEO"], "NONE")
    service_level = np.where((PR - P) <= 7 * DAY, "EXPRESS", "STANDARD")

    # ---- carrier choice (GR-03) -----------------------------------------------------------------
    elig = np.column_stack([sh.c_state.isin(c[2]).to_numpy() for c in CARRIERS]).astype(float)
    selw = np.array([c[3] for c in CARRIERS])
    qf = np.array([c[4] for c in CARRIERS])
    f = np.where(is_late[:, None], qf[None, :], 1.0 / qf[None, :])
    w = selw[None, :] * f * elig
    w[w.sum(axis=1) == 0] = selw  # states outside every coverage list fall back to all carriers
    c_idx = pick(rng, w)
    carrier_id = np.array([c[0] for c in CARRIERS])[c_idx]
    qual = qf[c_idx]

    ship = pd.DataFrame({
        "shipment_id": ["S" + str(i + 1).zfill(7) for i in range(n)],
        "order_id": sh.order_id.to_numpy(), "seller_id": sh.seller_id.to_numpy(), "customer_id": sh.customer_id.to_numpy(),
        "origin_hub_id": hub.hub_id.to_numpy()[o_idx], "dest_hub_id": hub.hub_id.to_numpy()[d_idx],
        "carrier_id": carrier_id, "service_level": service_level, "zone": zone,
        "n_items": sh.n_items.to_numpy(), "weight_g": sh.weight_g.round().astype(int).to_numpy(),
        "purchase_at": sh.purchase_at.to_numpy(), "picked_up_at": sh.picked_up_at.to_numpy(),
        "promised_at": sh.promised_at.to_numpy(), "delivered_at": sh.delivered_at.to_numpy(),
        "status": status, "is_late": is_late, "days_late": days_late, "data_quality_flag": dq,
    })
    idx = np.arange(n)
    same_hub = o_idx == d_idx

    # ---- exceptions on delivered shipments (GR-08) -----------------------------------------------
    ok_chain = delivered & ~dq_ts
    region_mult = np.where(sh.c_state.isin(NE + NORTH).to_numpy(), 1.3, 1.0)
    p_exc = np.minimum(np.where(is_late, P_EXC_LATE, P_EXC_ONTIME) * qual * region_mult, 0.9)
    has1 = ok_chain & (rng.random(n) < p_exc)
    has2 = has1 & (rng.random(n) < 0.15)
    e_idx = np.concatenate([idx[has1], idx[has2]])
    m = len(e_idx)
    pr_rows = np.where(is_late[e_idx][:, None], EXC_P_LATE[None, :], EXC_P_ONTIME[None, :])
    e_type = np.array(EXC_TYPES)[pick(rng, pr_rows)]
    occ = P[e_idx] + rng.random(m) * (D[e_idx] - P[e_idx])
    lag_h = np.exp(np.log(18.0) + 0.8 * rng.standard_normal(m))
    det = np.minimum(occ + lag_h * 3600, D[e_idx])
    res_h = rng.uniform(4, 48, m)
    res = np.minimum(det + res_h * 3600, D[e_idx])
    occ, det, res = np.floor(occ), np.floor(det), np.floor(res)
    u_res = rng.random(m)
    res_pick = np.empty(m, dtype=object)
    for t_, opts in RESOLUTIONS.items():  # vectorised per exception type (6 iterations, not per row)
        mk = e_type == t_
        res_pick[mk] = np.array(opts, dtype=object)[(u_res[mk] * len(opts)).astype(int)]
    exc = pd.DataFrame({"shipment_idx": e_idx, "exception_type": e_type, "occurred_at": occ, "detected_at": det,
                        "resolved_at": res, "resolution": res_pick,
                        "lag_h": lag_h, "res_h": res_h})
    # failed attempts (cap 2) only for full chains (T >= 6h), GR-06
    T_all = D - P
    full = ok_chain & (T_all >= 6 * 3600)
    fails = exc[exc.exception_type.isin(["ADDRESS_ISSUE", "CUSTOMER_ABSENT"])].groupby("shipment_idx").size().clip(upper=2)
    n_fail = np.zeros(n, dtype=int)
    n_fail[fails.index.to_numpy()] = fails.to_numpy()
    n_fail = np.where(full, n_fail, 0)

    # ---- events (GR-05..GR-07) ---------------------------------------------------------------------
    Tref = np.where(delivered, T_all, np.clip(PR - P, 2 * DAY, 40 * DAY))
    chain_ok = np.where(delivered, full, True)  # full chain candidates (delivered >= 6h, or non-delivered)
    u1 = rng.uniform(0.05, 0.15, n)
    u2 = u1 + rng.uniform(0.03, 0.12, n)
    t_hubin, t_hubout = P + u1 * Tref, P + u2 * Tref
    t_depart = t_hubout + rng.uniform(300, 3600, n)
    t_arr = np.maximum(P + rng.uniform(0.45, 0.75, n) * Tref, t_depart + 120)
    t_ofd_final = P + rng.uniform(0.80, 0.95, n) * Tref
    base = np.where(same_hub, t_hubout, t_arr)
    seg = (t_ofd_final - base) / (n_fail + 1)

    # GR-06/GR-08 link: occurred_at of ADDRESS_ISSUE / CUSTOMER_ABSENT = time of the matching DELIVERY_ATTEMPT_FAILED event
    fx = exc[exc.exception_type.isin(["ADDRESS_ISSUE", "CUSTOMER_ABSENT"])].copy()
    fx["j"] = fx.groupby("shipment_idx").cumcount()
    fx = fx[(fx.j < 2) & full[fx.shipment_idx.to_numpy()]]
    si, jj = fx.shipment_idx.to_numpy(), fx.j.to_numpy()
    exc.loc[fx.index, "occurred_at"] = np.floor(base[si] + jj * seg[si] + 0.6 * seg[si])
    exc["detected_at"] = np.floor(np.minimum(exc.occurred_at + exc.lag_h * 3600, D[exc.shipment_idx.to_numpy()]))
    exc["resolved_at"] = np.floor(np.minimum(exc.detected_at + exc.res_h * 3600, D[exc.shipment_idx.to_numpy()]))
    exc = exc.drop(columns=["lag_h", "res_h"])

    rows = []  # (shipment_idx array, type, time array, hub_idx array or None, rank)

    def add(mask, etype, times, hubs, rank):
        i = idx[mask]
        rows.append(pd.DataFrame({"i": i, "event_type": etype, "t": np.asarray(times)[mask], "hub": None if hubs is None else np.asarray(hubs)[mask], "rank": rank, "key_shift": 0.0}))

    deliv_full = delivered & full
    nond_full = ~delivered
    add(np.ones(n, bool), "PICKED_UP", P, None, 0)
    m_chain = deliv_full | (nond_full & ~returned) | (returned)
    add(m_chain, "HUB_IN", t_hubin, o_idx, 1)
    m_out = deliv_full | (nond_full & ~returned)
    add(m_out, "HUB_OUT", t_hubout, o_idx, 2)
    m_lh = m_out & ~same_hub
    add(m_lh, "LINEHAUL_DEPART", t_depart, o_idx, 3)
    m_arr = (deliv_full | (shipped & ~lost)) & ~same_hub
    add(m_arr, "ARRIVED_DEST_HUB", t_arr, d_idx, 4)
    m_ofd = deliv_full | (shipped & ~lost)
    add(m_ofd, "OUT_FOR_DELIVERY", t_ofd_final, d_idx, 5)
    # failed-attempt pairs
    for j in range(2):
        mj = deliv_full & (n_fail > j)
        add(mj, "OUT_FOR_DELIVERY", base + j * seg + 0.2 * seg, d_idx, 5)
        add(mj, "DELIVERY_ATTEMPT_FAILED", base + j * seg + 0.6 * seg, d_idx, 6)
    # compressed chain (2 min <= T < 6h)
    comp = ok_chain & ~full & (T_all >= 120)
    add(comp, "OUT_FOR_DELIVERY", P + rng.uniform(0.5, 0.9, n) * T_all, d_idx, 5)
    add(ok_chain, "DELIVERED", D, None, 7)
    add(dq_ts, "DELIVERED", D, None, 7)
    # terminal events of non-delivered shipments
    t_last = np.where(same_hub, t_hubout, t_depart)
    t_lost = np.minimum(t_last + rng.uniform(1, 5, n) * DAY, CUTOFF_S)
    t_lost = np.maximum(t_lost, t_last + 60)
    add(lost, "LOST", t_lost, None, 9)
    t_ret = np.minimum(t_hubin + rng.uniform(1, 5, n) * DAY, CUTOFF_S)
    t_ret = np.maximum(t_ret, t_hubin + 60)
    add(returned, "RETURNED_TO_SENDER", t_ret, None, 8)

    ev = pd.concat(rows, ignore_index=True)
    ev["t"] = np.floor(ev.t)
    ev = ev[ev.t <= CUTOFF_S]  # nothing after the data cut-off (IN_TRANSIT chains are truncated)
    ev["key"] = ev.t
    dq_rows = ev.i.isin(idx[dq_ts])  # DQ-02 shipments: logical order PICKED_UP -> DELIVERED
    ev.loc[dq_rows, "key"] = ev.loc[dq_rows, "rank"].astype(float)
    ev = ev.sort_values(["i", "key", "rank"], kind="stable").reset_index(drop=True)
    ev["sequence_no"] = ev.groupby("i").cumcount() + 1
    ev["event_id"] = ["E" + str(k + 1).zfill(9) for k in range(len(ev))]
    last_mile = ev.event_type.isin(["OUT_FOR_DELIVERY", "DELIVERY_ATTEMPT_FAILED"])
    is_c04 = (carrier_id[ev.i.to_numpy()] == "C04")
    r = rng.random(len(ev))
    source = np.where(ev.event_type.isin(["HUB_IN", "HUB_OUT", "LINEHAUL_DEPART", "ARRIVED_DEST_HUB"]), "HUB_SCAN",
             np.where(ev.event_type.isin(["PICKED_UP", "DELIVERED"]), np.where(r < 0.7, "CARRIER_API", "MANUAL"),
             np.where(last_mile & is_c04, np.where(r < 0.5, "MANUAL", "CARRIER_API"), "CARRIER_API")))
    hub_ids = hub.hub_id.to_numpy()
    shipment_event = pd.DataFrame({
        "event_id": ev.event_id, "shipment_id": ship.shipment_id.to_numpy()[ev.i.to_numpy()], "sequence_no": ev.sequence_no,
        "event_type": ev.event_type, "event_at": to_ts(ev.t.to_numpy()),
        "hub_id": np.where(ev.hub.notna().to_numpy(), hub_ids[ev.hub.fillna(0).astype(int).to_numpy()], None),
        "source": source})

    # LOST exceptions (occur between the last transit event and the LOST event)
    li = idx[lost]
    l_occ = np.floor(t_last[li] + rng.random(len(li)) * (t_lost[li] - t_last[li]))
    lost_exc = pd.DataFrame({"shipment_idx": li, "exception_type": "LOST", "occurred_at": l_occ, "detected_at": np.floor(t_lost[li]),
                             "resolved_at": np.nan, "resolution": "CLAIM"})
    exc = pd.concat([exc, lost_exc], ignore_index=True).sort_values(["shipment_idx", "occurred_at"], kind="stable").reset_index(drop=True)
    delivery_exception = pd.DataFrame({
        "exception_id": ["X" + str(k + 1).zfill(7) for k in range(len(exc))],
        "shipment_id": ship.shipment_id.to_numpy()[exc.shipment_idx.to_numpy()], "exception_type": exc.exception_type,
        "occurred_at": to_ts(exc.occurred_at.to_numpy()), "detected_at": to_ts(exc.detected_at.to_numpy()),
        "resolved_at": to_ts(exc.resolved_at.to_numpy()),
        "detection_lag_hours": ((exc.detected_at - exc.occurred_at) / 3600).round(2), "resolution": exc.resolution})

    # ---- order level: tickets and returns (GR-09, GR-10) ------------------------------------------
    first = ship.assign(_i=idx).groupby("order_id", sort=True).agg(i=("_i", "min")).reset_index()
    o = first.merge(pd.DataFrame({"order_id": ship.order_id, "late_any": is_late, "delivered": delivered,
                                  "lost": lost, "review_score": sh.review_score.to_numpy(), "price": sh.price_sum.to_numpy(),
                                  "P": P, "D": D, "PR": PR, "PU": to_s(sh.purchase_at)})
                    .groupby("order_id", sort=True).agg(late_any=("late_any", "max"), delivered=("delivered", "max"), lost=("lost", "max"),
                                                       review_score=("review_score", "first"), price=("price", "sum"),
                                                       P=("P", "min"), D=("D", "max"), PR=("PR", "first"), PU=("PU", "first")).reset_index(),
                    on="order_id")
    dam_orders = set(ship.order_id.to_numpy()[delivery_exception.shipment_id.map(dict(zip(ship.shipment_id, range(n)))).astype(int).to_numpy()]
                     [(delivery_exception.exception_type == "DAMAGED").to_numpy()]) if len(delivery_exception) else set()
    o["damaged"] = o.order_id.isin(dam_orders)
    k = len(o)
    late = o.late_any.to_numpy(bool)
    mult = np.where(o.review_score.fillna(5).to_numpy() <= 2, 1.5, 1.0)

    def bern(p):
        # review<=2 multiplier is normalised inside each base-probability group so the group's MEAN rate equals
        # the stated target (CT-03/CT-04); the multiplier only redistributes tickets towards unhappy customers.
        norm = pd.Series(mult).groupby(p).transform("mean").to_numpy()
        return rng.random(k) < np.minimum(p * mult / norm, 0.9)

    t_rows = []
    for ttype, p in [("WISMO", np.where(late, 0.40, 0.03)), ("DELAY_COMPLAINT", np.where(late, 0.25, 0.005)),
                     ("DAMAGE", np.where(o.damaged, 0.60, 0.003)), ("WRONG_ITEM", np.full(k, 0.005))]:
        hit = bern(p) & ((o.delivered.to_numpy(bool) | o.lost.to_numpy(bool)) if ttype in ("WISMO", "DELAY_COMPLAINT") else o.delivered.to_numpy(bool))
        t_rows.append(pd.DataFrame({"oi": np.flatnonzero(hit), "ticket_type": ttype}))
    tk = pd.concat(t_rows, ignore_index=True)
    oo = o.iloc[tk.oi.to_numpy()].reset_index(drop=True)
    hi_end = np.where(np.isnan(oo.D.to_numpy()), CUTOFF_S, oo.D.to_numpy())
    lo = np.maximum(oo.P.to_numpy(), oo.PR.to_numpy() - 2 * DAY)
    lo = np.where(lo >= hi_end, oo.P.to_numpy(), lo)
    lo = np.maximum(lo, oo.PU.to_numpy() + 60)
    hi_end = np.maximum(hi_end, lo + 60)
    early = tk.ticket_type.isin(["WISMO", "DELAY_COMPLAINT"]).to_numpy()
    created = np.where(early, lo + rng.random(len(tk)) * (hi_end - lo), oo.D.to_numpy() + rng.uniform(1, 7, len(tk)) * DAY)
    created = np.floor(created)
    resolved = np.floor(created + rng.uniform(1, 72, len(tk)) * 3600)
    keep = created <= CUTOFF_S
    resolved = np.where(resolved > CUTOFF_S, np.nan, resolved)
    channel = np.array(["PHONE", "EMAIL", "CHAT", "MARKETPLACE"])[pick(rng, np.tile([0.35, 0.25, 0.25, 0.15], (len(tk), 1)))]
    support_ticket = pd.DataFrame({"order_id": oo.order_id, "shipment_id": ship.shipment_id.to_numpy()[oo.i.to_numpy()],
                                   "ticket_type": tk.ticket_type, "channel": channel, "created_at": to_ts(created),
                                   "resolved_at": to_ts(resolved), "review_score": oo.review_score.astype("Int64")})[keep]
    support_ticket = support_ticket.sort_values(["order_id", "created_at"], kind="stable").reset_index(drop=True)
    support_ticket.insert(0, "ticket_id", ["T" + str(j + 1).zfill(7) for j in range(len(support_ticket))])

    p_ret = RETURN_P * np.where(o.review_score.fillna(5).to_numpy() <= 2, 6.0, 1.0) * np.where(o.damaged, 1.5, 1.0)
    ret_hit = o.delivered.to_numpy(bool) & (rng.random(k) < np.minimum(p_ret, 0.9))
    ro = o[ret_hit].reset_index(drop=True)
    req = np.floor(ro.D.to_numpy() + rng.uniform(1, 30, len(ro)) * DAY)
    r_late, r_dam = ro.late_any.to_numpy(bool), ro.damaged.to_numpy(bool)
    reasons = np.array(["DAMAGED", "NOT_AS_DESCRIBED", "WRONG_ITEM", "CHANGED_MIND", "LATE_DELIVERY"])
    pr_r = np.where(r_dam[:, None], np.array([0.70, 0.10, 0.05, 0.10, 0.05]),
                    np.where(r_late[:, None], np.array([0.10, 0.25, 0.10, 0.20, 0.35]), np.array([0.20, 0.30, 0.15, 0.35, 0.0])))
    reason = reasons[pick(rng, pr_r)] if len(ro) else np.array([])
    rstatus = np.array(["REQUESTED", "APPROVED", "REJECTED", "COMPLETED"])[pick(rng, np.tile([0.10, 0.30, 0.15, 0.45], (len(ro), 1)))] if len(ro) else np.array([])
    refund = np.round(ro.price.to_numpy() * rng.uniform(0.5, 1.0, len(ro)), 2)
    return_request = pd.DataFrame({"order_id": ro.order_id, "requested_at": to_ts(req), "reason": reason, "status": rstatus,
                                   "refund_amount_brl": refund})
    return_request = return_request[req <= CUTOFF_S].reset_index(drop=True)
    return_request.insert(0, "return_id", ["R" + str(j + 1).zfill(7) for j in range(len(return_request))])

    # ---- lane_rate and shipment_cost (GR-11, GR-12) -------------------------------------------------
    billable = np.maximum(sh.weight_g.to_numpy() / 1000.0, sh.vol_kg.to_numpy())
    wband = band_of(billable)
    lower = np.select([wband == "B1", wband == "B2", wband == "B3"], [0.0, 1.0, 5.0], 15.0)
    fr = sh.freight_charged.to_numpy()
    cell = pd.DataFrame({"o": sh.s_state.to_numpy(), "d": sh.c_state.to_numpy(), "b": wband, "fr": fr})
    cell = cell[cell.fr > 0]
    m_cell = cell.groupby(["o", "d", "b"]).fr.agg(["median", "size"]).reset_index()
    m_cell = m_cell[m_cell["size"] >= 30].rename(columns={"median": "m"})[["o", "d", "b", "m"]]
    m_dest = cell.groupby(["d", "b"]).fr.median().rename("m_dest").reset_index()
    m_band = cell.groupby("b").fr.median().rename("m_band").reset_index()
    key = pd.DataFrame({"o": sh.s_state.to_numpy(), "d": sh.c_state.to_numpy(), "b": wband})
    key = key.merge(m_cell, how="left", on=["o", "d", "b"]).merge(m_dest, how="left", on=["d", "b"]).merge(m_band, how="left", on="b")
    m_used = key.m.fillna(key.m_dest).fillna(key.m_band).to_numpy()
    pidx = np.array([c[5] for c in CARRIERS])[c_idx]
    sigma = 0.12
    eps = np.exp(sigma * rng.standard_normal(n) - sigma ** 2 / 2)
    surcharge = FAILED_SURCHARGE * n_fail
    lh_share = np.where(same_hub, 0.15, 0.45)

    def total_cost(kk):
        base_ = kk * m_used * pidx
        return (base_ + 0.10 * base_ * np.maximum(0.0, billable - lower)) * eps + surcharge

    pos = delivered & (fr > 0)
    lo_k, hi_k = K_RANGE
    for _ in range(30):  # bisection on k so that median(total/freight) ~ K_TARGET_RATIO (GR-11)
        mid = (lo_k + hi_k) / 2
        if np.median(total_cost(mid)[pos] / fr[pos]) > K_TARGET_RATIO:
            hi_k = mid
        else:
            lo_k = mid
    k_final = round((lo_k + hi_k) / 2, 4)
    lane = key.assign(carrier_idx=c_idx).drop_duplicates(["o", "d", "b"])[["o", "d", "b"]]
    lr_rows = []
    for ci, c in enumerate(CARRIERS):
        ln = lane[lane.d.isin(c[2])].copy()
        mm = ln.merge(m_cell, how="left", on=["o", "d", "b"]).merge(m_dest, how="left", on=["d", "b"]).merge(m_band, how="left", on="b")
        mm["m_used"] = mm.m.fillna(mm.m_dest).fillna(mm.m_band)
        mm["carrier_id"] = c[0]
        mm["base_rate_brl"] = (k_final * mm.m_used * c[5]).round(2)
        lr_rows.append(mm)
    lane_rate = pd.concat(lr_rows, ignore_index=True)
    lane_rate = lane_rate.rename(columns={"o": "origin_state", "d": "dest_state", "b": "weight_band"})
    lane_rate["per_kg_brl"] = (0.10 * lane_rate.base_rate_brl).round(2)
    lane_rate = lane_rate.sort_values(["origin_state", "dest_state", "weight_band", "carrier_id"]).reset_index(drop=True)
    lane_rate.insert(0, "lane_rate_id", ["L" + str(j + 1).zfill(6) for j in range(len(lane_rate))])
    lane_rate = lane_rate[["lane_rate_id", "origin_state", "dest_state", "weight_band", "carrier_id", "base_rate_brl", "per_kg_brl"]]
    # per-shipment cost uses the (rounded) lane table
    lr_idx = lane_rate.set_index(["origin_state", "dest_state", "weight_band", "carrier_id"])
    kk = pd.MultiIndex.from_arrays([sh.s_state.to_numpy(), sh.c_state.to_numpy(), wband, carrier_id])
    base_rate = lr_idx.base_rate_brl.reindex(kk).to_numpy()
    per_kg = lr_idx.per_kg_brl.reindex(kk).to_numpy()
    fallback = np.isnan(base_rate)  # carrier outside coverage fallback (C03 weight path): use unrounded formula
    base_rate = np.where(fallback, k_final * m_used * pidx, base_rate)
    per_kg = np.where(fallback, 0.10 * k_final * m_used * pidx, per_kg)
    core = (base_rate + per_kg * np.maximum(0.0, billable - lower)) * eps
    linehaul = core * lh_share
    lastmile = core * (1 - lh_share)
    lastmile = np.where(delivered, lastmile, 0.0)  # no last-mile cost until/unless delivered
    shipment_cost = pd.DataFrame({
        "shipment_id": ship.shipment_id, "billable_weight_kg": np.round(billable, 3),
        "linehaul_cost_brl": np.round(linehaul, 2), "last_mile_cost_brl": np.round(lastmile, 2),
        "failed_attempt_surcharge_brl": np.round(surcharge, 2)})
    shipment_cost["total_cost_brl"] = (shipment_cost.linehaul_cost_brl + shipment_cost.last_mile_cost_brl
                                       + shipment_cost.failed_attempt_surcharge_brl).round(2)
    shipment_cost["freight_charged_brl"] = np.round(fr, 2)

    tables = {"hub": hub[["hub_id", "hub_code", "hub_name", "state", "zip_code_prefix", "lat", "lng", "daily_capacity"]],
              "carrier": carrier, "carrier_service": cs, "lane_rate": lane_rate,
              "shipment": ship, "shipment_event": shipment_event, "delivery_exception": delivery_exception,
              "support_ticket": support_ticket, "return_request": return_request, "shipment_cost": shipment_cost}
    tables = {k_: v.reset_index(drop=True) for k_, v in tables.items()}
    tables["_meta"] = pd.DataFrame([{"seed": seed, "limit": limit or 0, "k_final": k_final}])
    return tables


# ===================================================================================================
def table_hash(df: pd.DataFrame) -> str:
    h = pd.util.hash_pandas_object(df.astype(str), index=False).to_numpy().tobytes()
    return hashlib.sha256(h).hexdigest()


def calibration(t: dict[str, pd.DataFrame], con=None) -> pd.DataFrame:
    """CT-01..CT-09 (SDS-001). CT-06, CT-07, CT-09 need Olist raw tables, read through `con` (read-only)."""
    own = con is None
    if own:
        con = duckdb.connect(str(DB), read_only=True)
    s, e, tk, rr, c = t["shipment"], t["delivery_exception"], t["support_ticket"], t["return_request"], t["shipment_cost"]
    d = s[s.status == "DELIVERED"]
    has_exc = d.shipment_id.isin(e.shipment_id)
    r_late, r_on = has_exc[d.is_late].mean(), has_exc[~d.is_late].mean()
    wis = set(tk[tk.ticket_type == "WISMO"].order_id)
    od = d.drop_duplicates("order_id").assign(w=lambda x: x.order_id.isin(wis))
    cc = c.merge(s[["shipment_id", "status"]], on="shipment_id")
    cc = cc[(cc.status == "DELIVERED") & (cc.freight_charged_brl > 0)]
    ratio = (cc.total_cost_brl / cc.freight_charged_brl).median()
    share = s.carrier_id.value_counts(normalize=True)
    lag = e[e.exception_type != "LOST"].detection_lag_hours.median()  # LOST excluded (D-028)
    orders = con.execute("SELECT order_id, order_delivered_customer_date AS dd, order_estimated_delivery_date AS pd FROM raw.orders").df()
    rev = con.execute("SELECT order_id, arg_max(review_score, review_answer_timestamp) AS sc FROM raw.order_reviews GROUP BY 1").df()
    cust = con.execute("SELECT customer_id, customer_state AS st FROM raw.customers").df()
    if own:
        con.close()
    chk = d.merge(orders, on="order_id")
    mism = int((chk.is_late != (chk.dd.dt.normalize() > chk.pd.dt.normalize())).sum())
    od2 = d.drop_duplicates("order_id").merge(rev, on="order_id", how="left")
    od2["ret"] = od2.order_id.isin(set(rr.order_id))
    low = od2[od2.sc <= 2].ret.mean()
    rest = od2[od2.sc > 2].ret.mean()
    d4 = d.merge(cust, on="customer_id")
    d4 = d4[d4.st.isin(CARRIERS[3][2])]
    c04 = (d4.carrier_id == "C04").groupby(d4.is_late).mean()
    ct9 = c04.get(True, np.nan) / c04.get(False, np.nan)
    wl, wo = od[od.is_late].w.mean(), od[~od.is_late].w.mean()
    rows = [
        ("CT-01", "REAL freight", "median total_cost / freight_charged (DELIVERED, freight > 0)", "[0.70, 1.00]", round(float(ratio), 3), 0.70 <= ratio <= 1.0),
        ("CT-02", "SIMULATED", "exception rate late / on-time", ">= 3.0", round(float(r_late / r_on), 2), r_late / r_on >= 3.0),
        ("CT-03", "SIMULATED", "WISMO rate, late orders", "0.40 +/- 0.03", round(float(wl), 4), abs(wl - 0.40) <= 0.03),
        ("CT-04", "SIMULATED", "WISMO rate, on-time orders", "0.03 +/- 0.01", round(float(wo), 4), abs(wo - 0.03) <= 0.01),
        ("CT-05", "SIMULATED", "smallest carrier share of shipments (%)", ">= 5", round(float(share.min() * 100), 2), share.min() >= 0.05),
        ("CT-06", "REAL review", "return rate review<=2 / review>2", ">= 3.0", round(float(low / rest), 2), low / rest >= 3.0),
        ("CT-07", "REAL timestamps", "is_late mismatches vs D-006 (DELIVERED)", "0", mism, mism == 0),
        ("CT-08", "SIMULATED", "median detection_lag_hours (LOST excluded)", "[12, 24]", round(float(lag), 2), 12 <= lag <= 24),
        ("CT-09", "SIMULATED", "C04 share late / on-time in C04 coverage", "> 1.05", round(float(ct9), 3), bool(ct9 > 1.05)),
    ]
    return pd.DataFrame(rows, columns=["id", "compared_with", "metric", "target", "actual", "pass"])


def seeded_sample(tables: dict[str, pd.DataFrame], seed: int) -> dict[str, pd.DataFrame]:
    """<= 1000 rows per table, coherent: ~120 shipments stratified by status and carrier plus their children."""
    rng = np.random.default_rng(seed)
    s = tables["shipment"]
    pick_ids = []
    for status, k in [("LOST", 10), ("RETURNED", 10), ("IN_TRANSIT", 1)]:
        g = s[s.status == status]
        pick_ids += list(g.shipment_id.iloc[rng.permutation(len(g))[:k]])
    for _, g in s[s.status == "DELIVERED"].groupby("carrier_id"):
        pick_ids += list(g.shipment_id.iloc[rng.permutation(len(g))[:14]])
    rest = s[~s.shipment_id.isin(pick_ids)]
    pick_ids += list(rest.shipment_id.iloc[rng.permutation(len(rest))[:29]])
    sh = s[s.shipment_id.isin(pick_ids)]
    orders = set(sh.order_id)
    out = {"hub": tables["hub"], "carrier": tables["carrier"], "carrier_service": tables["carrier_service"],
           "lane_rate": tables["lane_rate"].sample(1000, random_state=seed).sort_index(), "shipment": sh,
           "shipment_event": tables["shipment_event"][tables["shipment_event"].shipment_id.isin(pick_ids)],
           "delivery_exception": tables["delivery_exception"][tables["delivery_exception"].shipment_id.isin(pick_ids)],
           "support_ticket": tables["support_ticket"][tables["support_ticket"].order_id.isin(orders)],
           "return_request": tables["return_request"][tables["return_request"].order_id.isin(orders)],
           "shipment_cost": tables["shipment_cost"][tables["shipment_cost"].shipment_id.isin(pick_ids)]}
    return {k: v.head(1000) for k, v in out.items()}


def write_all(tables, seed):
    SYN_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLES.mkdir(parents=True, exist_ok=True)
    OUT_DOC.mkdir(parents=True, exist_ok=True)
    manifest = {"seed": seed, "k_final": float(tables["_meta"].k_final.iloc[0]), "tables": {}}
    samples = seeded_sample(tables, seed)
    for name in TABLES:
        df = tables[name]
        df.to_parquet(SYN_DIR / f"{name}.parquet", index=False)
        samples[name].to_csv(SAMPLES / f"{name}.csv", index=False)
        manifest["tables"][name] = {"rows": int(len(df)), "sha256": table_hash(df)}
    (SYN_DIR / "_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    con = duckdb.connect(str(DB))
    con.execute("DROP SCHEMA IF EXISTS syn CASCADE")
    con.execute("CREATE SCHEMA syn")
    for name in TABLES:
        con.execute(f"CREATE TABLE syn.{name} AS SELECT * FROM read_parquet('{(SYN_DIR / (name + '.parquet')).as_posix()}')")
    con.close()
    pd.DataFrame([{"table": k, "rows": v["rows"]} for k, v in manifest["tables"].items()]).to_csv(OUT_DOC / "row_counts.csv", index=False)
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    if not DB.exists():
        print("DB_MISSING: run src/profiling/profile_olist.py first")
        return 2
    t = generate(a.seed, a.limit)
    cal = calibration(t)
    print("SYNTHETIC rows:", {k: len(v) for k, v in t.items() if k != "_meta"}, "k =", float(t["_meta"].k_final.iloc[0]))
    print(cal.to_string(index=False))
    if a.limit:
        print("LIMIT run: no files written")
        return 0
    OUT_DOC.mkdir(parents=True, exist_ok=True)
    cal.to_csv(OUT_DOC / "calibration.csv", index=False)
    manifest = write_all(t, a.seed)
    print("SYNTHETIC_OK tables=", len(manifest["tables"]), "manifest=data/synthetic/_manifest.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
