from prometheus_client import Counter, Histogram

RECON_RUNS = Counter("recon_runs_total", "Total reconciliation runs", ["status"])
RECON_DURATION = Histogram("recon_run_duration_seconds", "Recon duration seconds", buckets=(0.1,0.25,0.5,1,2,5,10,20,60))
DISCREPANCIES = Counter("recon_discrepancies_total", "Discrepancies discovered", ["reason"])
