-- Read-only checks for committed simulator hours.
-- First query shows recent checkpoints and their recorded row counts.
SELECT store_id, hour_start, row_counts, ingested_at
FROM retailiq.ingested_windows
ORDER BY hour_start DESC
LIMIT 20;

-- Second query returns only hours whose stored row counts differ from the ledger.
-- An empty result means the recorded hours match these counts.
SELECT w.store_id, w.hour_start, w.row_counts,
       jsonb_build_object('transactions', t.n, 'transaction_items', i.n,
                          'inventory_movements', m.n, 'hourly_traffic', h.n) AS actual_counts
FROM retailiq.ingested_windows AS w
CROSS JOIN LATERAL (
    SELECT count(*) AS n FROM retailiq.transactions AS t
    WHERE t.store_id = w.store_id AND t.occurred_at >= w.hour_start
      AND t.occurred_at < w.hour_start + interval '1 hour'
) AS t
CROSS JOIN LATERAL (
    SELECT count(*) AS n FROM retailiq.transaction_items AS i
    JOIN retailiq.transactions AS t ON t.transaction_id = i.transaction_id
    WHERE t.store_id = w.store_id AND t.occurred_at >= w.hour_start
      AND t.occurred_at < w.hour_start + interval '1 hour'
) AS i
CROSS JOIN LATERAL (
    SELECT count(*) AS n FROM retailiq.inventory_movements AS m
    WHERE m.store_id = w.store_id AND m.occurred_at >= w.hour_start
      AND m.occurred_at < w.hour_start + interval '1 hour'
) AS m
CROSS JOIN LATERAL (
    SELECT count(*) AS n FROM retailiq.hourly_traffic AS h
    WHERE h.store_id = w.store_id AND h.hour_start = w.hour_start
) AS h
WHERE w.row_counts IS DISTINCT FROM jsonb_build_object(
    'transactions', t.n, 'transaction_items', i.n,
    'inventory_movements', m.n, 'hourly_traffic', h.n
)
ORDER BY w.hour_start DESC;

-- Check where the next run will resume.
SELECT store_id, state->>'next_hour' AS next_hour, updated_at
FROM retailiq.simulator_state;
