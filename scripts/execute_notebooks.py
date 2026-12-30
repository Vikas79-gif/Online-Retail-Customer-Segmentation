"""Execute and persist the project notebook without Jupyter magics."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import os
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def execute(path: Path) -> dict[str, object]:
    notebook = json.loads(path.read_text(encoding="utf-8"))
    namespace = {"__name__": "__notebook__"}; execution_count = 0
    original_cwd = Path.cwd(); started = time.perf_counter()
    try:
        os.chdir(path.parent)
        for cell in notebook.get("cells", []):
            if cell.get("cell_type") != "code": continue
            execution_count += 1; stream = io.StringIO(); source = "".join(cell.get("source", []))
            try:
                with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
                    exec(compile(source, str(path), "exec"), namespace)
                output = stream.getvalue()
                cell["outputs"] = [] if not output else [{"name": "stdout", "output_type": "stream", "text": output.splitlines(keepends=True)}]
            except Exception as error:
                cell["outputs"] = [{"ename": type(error).__name__, "evalue": str(error), "output_type": "error", "traceback": traceback.format_exc().splitlines()}]
                cell["execution_count"] = execution_count
                path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
                raise
            cell["execution_count"] = execution_count
    finally:
        os.chdir(original_cwd)
    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    project = path.parents[1]; metrics = project / "reports" / "metrics.json"
    return {
        "project": project.name, "status": "passed", "duration_seconds": round(time.perf_counter() - started, 3),
        "notebook_cells": len(notebook["cells"]), "code_cells": execution_count,
        "code_cells_with_outputs": sum(bool(cell.get("outputs")) for cell in notebook["cells"] if cell.get("cell_type") == "code"),
        "notebook": str(path.relative_to(ROOT)), "metrics": str(metrics.relative_to(ROOT)),
        "metrics_sha256": hashlib.sha256(metrics.read_bytes()).hexdigest(),
        "figures": [str(item.relative_to(ROOT)) for item in sorted((project / "reports" / "figures").glob("*.png"))],
        "tables": [str(item.relative_to(ROOT)) for item in sorted((project / "reports" / "tables").glob("*.csv"))],
    }


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", help="Project slug (default: single project)")
    args = parser.parse_args()
    if args.project:
        paths = [ROOT / "projects" / args.project / "notebooks" / "01_end_to_end_analysis.ipynb"]
    else:
        paths = sorted((ROOT / "projects").glob("*/notebooks/01_end_to_end_analysis.ipynb"))
    for path in paths:
        if not path.is_file(): raise FileNotFoundError(path)
    for path in paths:
        execute(path); print(f"PASS {path.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
