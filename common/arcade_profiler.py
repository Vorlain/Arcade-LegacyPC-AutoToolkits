#!/usr/bin/env python3
import argparse, json
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--project", "-p", required=True)
    args = p.parse_args()
    proj = Path(args.project).resolve()
    tf = proj / "arcade_trace_misses.jsonl"
    events = [json.loads(l) for l in tf.read_text(encoding="utf-8").splitlines() if l.strip()] if tf.exists() else []
    rows = "\n".join(f"<tr><td>{e['system']}</td><td>{e['kind']}</td><td><code>{e['pc']}</code></td><td><code>{e['detail']}</code></td></tr>" for e in events[:500]) or '<tr><td colspan="4">No runtime faults recorded yet.</td></tr>'
    html = f"<!doctype html><html><body style='font-family:sans-serif;background:#0f172a;color:#f8fafc;padding:20px'><h1>Arcade &amp; Legacy PC Coverage Report</h1><p>Events: {len(events)}</p><table border='1' cellpadding='6'><tr><th>System</th><th>Kind</th><th>PC</th><th>Detail</th></tr>{rows}</table></body></html>"
    (proj / "arcade_coverage_report.html").write_text(html, encoding="utf-8")
    print(f"[OK] Generated arcade_coverage_report.html ({len(events)} events).")

if __name__ == "__main__":
    main()
