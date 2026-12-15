"""T11: verify the shipment state machine (state-machine.md) against the synthetic event layer (SDS-001).
Every observed (previous event, next event) pair must be allowed by the transition table below.
Writes deliverables/07-design/state_transitions_observed.csv; exit code 1 if any observed pair is not allowed."""
import sys
import duckdb
import pandas as pd

# (state-before-event is derived from the previous event) -> allowed next events; mirrors state-machine.md
ALLOWED = {
    "(start)": {"PICKED_UP"},
    "PICKED_UP": {"HUB_IN", "OUT_FOR_DELIVERY", "DELIVERED", "LOST"},
    "HUB_IN": {"HUB_OUT", "RETURNED_TO_SENDER", "LOST"},
    "HUB_OUT": {"LINEHAUL_DEPART", "OUT_FOR_DELIVERY", "LOST"},
    "LINEHAUL_DEPART": {"ARRIVED_DEST_HUB", "LOST"},
    "ARRIVED_DEST_HUB": {"OUT_FOR_DELIVERY", "LOST"},
    "OUT_FOR_DELIVERY": {"DELIVERED", "DELIVERY_ATTEMPT_FAILED", "LOST"},
    "DELIVERY_ATTEMPT_FAILED": {"OUT_FOR_DELIVERY", "RETURNED_TO_SENDER", "LOST"},
}
c = duckdb.connect("data/warehouse.duckdb", read_only=True)
df = c.execute("""
WITH s AS (SELECT shipment_id, event_type,
           lag(event_type) OVER (PARTITION BY shipment_id ORDER BY sequence_no) prev FROM syn.shipment_event)
SELECT coalesce(prev,'(start)') AS prev_event, event_type AS next_event, count(*) AS n FROM s GROUP BY 1,2 ORDER BY 1,2
""").df()
df["allowed"] = [r.next_event in ALLOWED.get(r.prev_event, set()) for r in df.itertuples()]
df.to_csv("deliverables/07-design/state_transitions_observed.csv", index=False)
bad = df[~df.allowed]
all_events = {"PICKED_UP", "HUB_IN", "HUB_OUT", "LINEHAUL_DEPART", "ARRIVED_DEST_HUB", "OUT_FOR_DELIVERY",
              "DELIVERY_ATTEMPT_FAILED", "DELIVERED", "RETURNED_TO_SENDER", "LOST"}
covered = set().union(*ALLOWED.values())
print(f"observed pairs: {len(df)}; not allowed: {len(bad)}; event types covered by the table: {len(covered & all_events)}/10")
if len(bad) or covered & all_events != all_events:
    print(bad.to_string()); sys.exit(1)
print("STATE_MACHINE_OK")
