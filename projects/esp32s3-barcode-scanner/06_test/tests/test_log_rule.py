import sys
sys.path.insert(0, "/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/tests")
import prepare_push as pp

# The gate evidence that must be kept.
KEEP = [
    "projects/barcode-scanner-ms7a37/logs/dispatch/g1_dispatch_20261221.md",
    "projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md",
    "projects/barcode-scanner-ms7a37/logs/gate_approvals.jsonl",
    "projects/barcode-scanner-ms7a37/logs/verify/cst328_addr_proof/Touch_CST328.h",
    "projects/barcode-scanner-ms7a37/logs/verify/d1_pin_findings_20261224.md",
    "projects/barcode-scanner-ms7a37/logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa5_1.json",
    "projects/barcode-scanner-ms7a37/logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_3.json",
]

# The machine artefacts that must be rejected.
DROP = [
    "projects/barcode-scanner-ms7a37/logs/verify/_p_b_ping.js",
    "projects/barcode-scanner-ms7a37/logs/verify/launcher_probe_wrapper.sh",
    "projects/barcode-scanner-ms7a37/logs/verify/root.xwd",
    "projects/barcode-scanner-ms7a37/logs/verify/panel_probe.desktop",
    "projects/barcode-scanner-ms7a37/logs/verify/scratch_paths.txt",
    "projects/barcode-scanner-ms7a37/logs/verify/qa/raw/whatever.json",
    "projects/barcode-scanner-ms7a37/logs/verify/guardtest/x.json",
    "projects/barcode-scanner-ms7a37/logs/queue_smoke/x.json",
    "projects/barcode-scanner-ms7a37/logs/verify/status_dump.json",
    "projects/barcode-scanner-ms7a37/logs/some_machine_dump.json",
    "projects/barcode-scanner-ms7a37/logs/worklog/round_detail.json",
]

fails = 0
for f in KEEP:
    if not pp.keep_log_file(f):
        print("FAIL should KEEP:", f)
        fails += 1
for f in DROP:
    if pp.keep_log_file(f):
        print("FAIL should DROP:", f)
        fails += 1

print(f"checked {len(KEEP)} keep + {len(DROP)} drop, failures: {fails}")
sys.exit(1 if fails else 0)
