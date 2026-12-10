"""Read-only release validation, Python standard library only.

Run: python tools/validate_package.py [--compiler /path/to/luau-compile]
The optional compiler can also be supplied through LUAU_COMPILE or PATH.
This does not rebuild the place, execute Studio, or access Roblox services.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_CLASSES = {"Script", "LocalScript", "ModuleScript"}
PART_CLASSES = {"Part", "WedgePart", "CornerWedgePart", "TrussPart", "MeshPart", "SpawnLocation"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def name(node: ET.Element) -> str:
    return node.findtext('Properties/string[@name="Name"]', "")


def child(node: ET.Element | None, wanted: str) -> ET.Element | None:
    return next((item for item in node.findall("Item") if name(item) == wanted), None) if node is not None else None


def property_text(node: ET.Element | None, key: str, default: str = "") -> str:
    return node.findtext(f'Properties/*[@name="{key}"]', default) if node is not None else default


def coord(node: ET.Element, key: str = "CFrame") -> tuple[float, float, float]:
    return tuple(float(node.findtext(f'Properties/*[@name="{key}"]/{axis}', "nan")) for axis in "XYZ")


def validate(place: Path, compiler_arg: str | None) -> dict:
    checks: list[dict] = []

    def check(ok: bool, label: str, **details) -> None:
        checks.append({"name": label, "passed": bool(ok), **details})

    raw_place = place.read_bytes()
    document = ET.fromstring(raw_place)
    check(document.tag == "roblox" and document.get("version") == "4", "Roblox XML version 4")

    expected = {}
    for source in sorted((ROOT / "src").rglob("*.luau")):
        rel = source.relative_to(ROOT).as_posix()
        section = source.parent.name
        if section == "shared":
            target = ("ReplicatedStorage", "Dasher", source.stem)
            cls = "ModuleScript"
        elif section == "server":
            cls = "Script" if source.name.endswith(".server.luau") else "ModuleScript"
            target = ("ServerScriptService", source.name.removesuffix(".server.luau") if cls == "Script" else source.stem)
        elif section == "client":
            cls = "LocalScript"
            target = ("StarterPlayer", "StarterPlayerScripts", source.name.removesuffix(".client.luau"))
        else:
            check(False, "Unexpected source directory", file=rel)
            continue
        expected[target] = (source, cls)

    embedded = {}

    def walk(node: ET.Element, location: tuple[str, ...] = ()) -> None:
        for item in node.findall("Item"):
            path = location + (name(item),)
            if item.get("class") in SCRIPT_CLASSES:
                check(path not in embedded, "Unique embedded script path", path="/".join(path))
                embedded[path] = item
            walk(item, path)

    walk(document)
    check(set(embedded) == set(expected), "Exact production script allowlist and locations",
          missing=["/".join(p) for p in sorted(set(expected) - set(embedded))],
          extra=["/".join(p) for p in sorted(set(embedded) - set(expected))])
    source_hashes = []
    all_code = []
    for target, (source, cls) in expected.items():
        item = embedded.get(target)
        raw_source = source.read_bytes()
        # XML 1.0 and Path.read_text in the builder normalize CRLF/CR to LF.
        canonical = raw_source.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
        code = property_text(item, "Source").encode("utf-8")
        source_hashes.append({"file": source.relative_to(ROOT).as_posix(), "raw_sha256": sha(raw_source),
                              "canonical_sha256": sha(canonical), "embedded_sha256": sha(code),
                              "line_endings_normalized": raw_source != canonical})
        check(item is not None and item.get("class") == cls and code == canonical,
              "Embedded source bytes match canonical source", file=source.relative_to(ROOT).as_posix())
        if cls != "ModuleScript":
            check(property_text(item, "Disabled", "false") == "false", "Production entry script enabled", path="/".join(target))
        all_code.append(code.decode("utf-8"))

    workspace = child(document, "Workspace")
    storage = child(document, "ServerStorage")
    maps = child(storage, "Maps")
    templates = maps.findall("Item") if maps is not None else []
    check(len(templates) == 1 and name(templates[0]) == "CrystalRun" and templates[0].get("class") == "Model",
          "Exactly one template: CrystalRun")
    course = child(maps, "CrystalRun")
    if course is not None:
        for key in ("Start", "Finish", "FinishPad", "Bounds", "KillFloor", "Gates", "Course", "Hazards"):
            node = next((node for node in course.iter("Item") if name(node) == key), None) if key == "KillFloor" else child(course, key)
            check(node is not None, "Required map contract " + key)
            if key in ("Start", "Finish", "FinishPad", "Bounds", "KillFloor"):
                check(node is not None and node.get("class") in PART_CLASSES, "Map marker is a BasePart: " + key)
        grid = [node for node in course.iter("Item") if re.fullmatch(r"Start\d{2}", name(node))]
        check(sorted(name(node) for node in grid) == [f"Start{i:02d}" for i in range(1, 11)], "Exactly ten start slots")
        gate_folder = child(course, "Gates")
        gates = sorted(gate_folder.findall("Item") if gate_folder is not None else [], key=name)
        check([name(node) for node in gates] == [f"Gate{i:02d}" for i in range(1, 6)] and all(node.get("class") in PART_CLASSES for node in gates),
              "Exactly five ordered BasePart gates")
        if len(gates) == 5:
            z = [coord(node)[2] for node in gates]
            check(all(b < a for a, b in zip(z, z[1:])), "Gate positions advance along negative Z")
        staged = []
        invalid_markers = []
        for node in course.iter("Item"):
            marker = child(node, "CompletedStage")
            if marker is None:
                continue
            try:
                stage = int(property_text(marker, "Value"))
            except ValueError:
                stage = -1
            if marker.get("class") != "IntValue" or node.get("class") not in PART_CLASSES or not 0 <= stage <= 5:
                invalid_markers.append(name(node))
            staged.append((node, stage))
        check(not invalid_markers and {stage for _, stage in staged} == set(range(6)), "CompletedStage markers cover 0..5 without invalid values", invalid=invalid_markers)
        for stage in range(1, 6):
            model = next((node for node in course.iter("Item") if name(node) == f"Landing{stage:02d}"), None)
            landing = child(model, "Walkable")
            check(landing is not None and (landing, stage) in staged and property_text(landing, "CanCollide", "true") == "true",
                  f"Mandatory landing {stage} is collidable and awards its own stage")
        finish = child(course, "Finish")
        pad = child(course, "FinishPad")
        deck = child(child(child(course, "Course"), "FinishDeck"), "Walkable")
        check(deck is not None and property_text(deck, "CanCollide") == "true" and child(deck, "CompletedStage") is None,
              "Landing on the finish deck cannot supply a missing stage")
        if finish is not None and pad is not None and deck is not None:
            fp, ps = coord(pad), coord(pad, "size")
            cp, cs = coord(finish), coord(finish, "size")
            dp, ds = coord(deck), coord(deck, "size")
            check(cp[0] == fp[0] == dp[0] and cs[0] == ps[0] == ds[0]
                  and cp[2] == fp[2] + ps[2] / 2 == dp[2] + ds[2] / 2,
                  "Stripe and crossing plane span the full front edge without protruding over the gap")
            check(cp[1] - cs[1] / 2 == dp[1] + ds[1] / 2, "Crossing plane starts at the deck top")
            decor = [n for n in course.iter("Item") if name(n) in {"FinishCheck", "FinishPillar", "FinishHeader", "FinishSign"}]
            check(all(property_text(n, "CanCollide") == "false" and property_text(n, "CanQuery") == "false"
                      for n in [finish, pad, *decor]), "Finish markings and arch never block a dash or register as ground")

    code = "\n".join(all_code)
    node_names = [name(node) for node in document.iter("Item")]
    check(not any(re.search(r"RushQA|StudioQA|SeedOnce|Native(?:Driver|QA)|TestDriver", value, re.I) for value in node_names),
          "No QA instances or test drivers in place")
    check(not re.search(r"RushQA|RushPreview|SeedOnce|DASHER_(?:DOUBLE_DIAGNOSTIC|RUSH_QA)|_G\.(?:Rush|Dasher).*QA", code), "No appended QA fixture source")
    check(not re.search(r'SetAttribute\s*\(\s*[\"\'](?:DasherTestMode|TowerQA\w*)[\"\']', code),
          "No source enables Studio timing override flags")
    check(not any(node.get("name") == "AttributesSerialize" and node.text and node.text.strip() for node in workspace.findall("Properties/*")) if workspace is not None else False,
          "No serialized Workspace test flags")
    check(not re.search(r'action\s*==\s*[\"\']Updraft[\"\']|\bUpdraft\s*=\s*true|FireServer\s*\(\s*[\"\']Updraft[\"\']', code),
          "No active Updraft request or handler")
    config = (ROOT / "src/shared/Config.luau").read_text(encoding="utf-8")
    check(re.search(r'MapOrder\s*=\s*\{\s*[\"\']CrystalRun[\"\']\s*\}', config) is not None, "Config activates exactly CrystalRun")
    check(re.search(r'CourseVersion\s*=\s*11\b', config) is not None, "Records use course version 11")
    check(re.search(r'Version\s*=\s*[\"\']0\.11\.4-rush[\"\']', config) is not None, "Release version is 0.11.4-rush")
    check(re.search(r'DoubleJumpCooldown\s*=\s*4\b', config) is not None, "Double Jump recovery is four seconds")
    check(not re.search(r'\bUpdraft(?:Speed|Cooldown|Duration|Power)\s*=', config), "No active Updraft tuning")

    compiler = compiler_arg or os.environ.get("LUAU_COMPILE") or shutil.which("luau-compile") or shutil.which("luau-compile.exe")
    if not compiler:
        local = ROOT.parent.parent / "work/next-tools/luau/luau-compile.exe"
        if local.is_file():
            compiler = str(local)
    compile_report = {"status": "not_available", "files": 0, "errors": []}
    if compiler:
        compile_report["status"] = "passed"
        for source, _ in expected.values():
            try:
                run = subprocess.run([compiler, str(source)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, timeout=30)
                ok = run.returncode == 0
                error = run.stderr.strip()
            except (OSError, subprocess.SubprocessError) as exc:
                ok, error = False, str(exc)
            check(ok, "Luau compilation", file=source.relative_to(ROOT).as_posix())
            compile_report["files"] += 1
            if not ok:
                compile_report["status"] = "failed"
                compile_report["errors"].append({"file": source.relative_to(ROOT).as_posix(), "error": error})
    return {"passed": all(entry["passed"] for entry in checks), "checks": len(checks),
            "failed": [entry for entry in checks if not entry["passed"]],
            "place": {"file": place.name, "bytes": len(raw_place), "sha256": sha(raw_place)},
            "scripts": source_hashes, "compilation": compile_report,
            "source_comparison": "Exact UTF-8 byte comparison after XML 1.0 CRLF/CR-to-LF normalization; raw and canonical source hashes are retained.",
            "qa_scope": "No shipped QA instances, appended fixtures, or enabled timing flags. Inherited Studio-only timing readers remain dormant in production source.",
            "limits": "Static source/package validation only. Does not prove native physics, 10-player concurrency, device input, live persistence, or published availability."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--place", type=Path, default=ROOT / "Dasher.rbxlx")
    parser.add_argument("--compiler")
    args = parser.parse_args()
    report = validate(args.place, args.compiler)
    output = ROOT / "docs/package-validation.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("passed", "checks", "failed", "place", "compilation")}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
