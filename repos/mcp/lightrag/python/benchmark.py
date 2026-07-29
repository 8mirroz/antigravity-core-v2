#!/usr/bin/env python3
"""
Benchmark script for OpenDataLoader PDF 2.5.0 extraction.
Measures local execution latency and throughput on the current machine.
"""

import json
import os
import tempfile
import time
from pathlib import Path

from pdf_extractor import get_workspace_root, run_opendataloader_extraction


def run_benchmark():
    ws = get_workspace_root()
    temp_dir = tempfile.TemporaryDirectory(dir=str(ws))
    pdf_path = Path(temp_dir.name) / "bench_sample.pdf"

    # Generate a realistic multi-page PDF sample
    header = b"%PDF-1.4\n"
    body = b""
    for i in range(1, 10):
        body += f"{i} 0 obj\n<< /Type /Page /Contents {i+10} 0 R >>\nendobj\n".encode()
        body += f"{i+10} 0 obj\n<< /Length 60 >>\nstream\nBT /F1 12 Tf 72 712 Td (Sample page content {i} for OpenDataLoader PDF benchmark) Tj ET\nendstream\nendobj\n".encode()

    trailer = f"trailer << /Root 1 0 R /Count 9 >>\n%%EOF".encode()
    with open(pdf_path, "wb") as f:
        f.write(header + body + trailer)

    print("=== OpenDataLoader PDF 2.5.0 Benchmark ===")
    print(f"Target file: {pdf_path} ({pdf_path.stat().st_size} bytes)")

    modes = ["fast", "auto"]
    results = []

    for mode in modes:
        start_time = time.monotonic()
        res = run_opendataloader_extraction(pdf_path, mode=mode)
        elapsed_ms = (time.monotonic() - start_time) * 1000

        res_summary = {
            "mode": mode,
            "effective_mode": res.get("effective_mode"),
            "quality_state": res.get("quality_state"),
            "latency_ms": round(elapsed_ms, 2),
            "status": res.get("status"),
        }
        results.append(res_summary)
        print(f"  Mode '{mode}': {elapsed_ms:.2f} ms | state={res.get('quality_state')}")

    temp_dir.cleanup()
    print(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    run_benchmark()
