"""Check the shared draft and blank template without running a provider."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def main() -> None:
    matrix = (ROOT / "spec/guarantee-matrix.md").read_text(encoding="utf-8")
    protocol = (ROOT / "spec/receiver-contract.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    ids = re.findall(r"^\| (\d\d) \|", matrix, re.MULTILINE)
    require(ids == ["01", "02", "03", "04", "05", "06"], "Unexpected matrix IDs")
    found = []
    for path in sorted((ROOT / "scenarios").glob("*.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        case_id = case["id"]
        found.append(case_id)
        require(path.name.startswith(case_id + "-"), f"Wrong file ID in {path}")
        require(path.relative_to(ROOT).as_posix() in readme, f"Unlisted case {case_id}")
        for key in ("title", "policy"):
            require(isinstance(case[key], str) and bool(case[key].strip()), f"Bad {key} in {path}")
        for key in ("hooks", "steps", "checks"):
            values = case[key]
            require(isinstance(values, list) and len(values) > 0, f"Missing {key} in {path}")
            require(all(isinstance(v, str) and v.strip() for v in values), f"Bad {key} in {path}")
        for hook in case["hooks"]:
            require(f"`{hook}`" in protocol, f"Undocumented hook {hook}")
    require(found == ids, f"Scenario IDs differ from the matrix: {found}")
    for path in ROOT.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if link.startswith(("https://", "http://", "#")):
                continue
            target = (path.parent / link.split("#")[0]).resolve()
            require(target.is_relative_to(ROOT) and target.is_file(), f"Bad link {link} in {path}")
    template = json.loads((ROOT / "evidence/result-template.json").read_text(encoding="utf-8"))
    require(template["status"] == "template", "The sample must be labeled as a template")
    for key in ("outbound_writes", "distinct_accepted_effects", "reconciliation_attempts",
                "rejected_stale_worker_commits", "final_durable_state"):
        require(template[key] is None, f"Expected a blank field for {key}")
    require(template["provider_dependent_guarantees"] == [], "Unexpected guarantee claim")
    print("OK: 6 draft cases, receiver hooks, local links and blank result template.")


if __name__ == "__main__":
    main()
