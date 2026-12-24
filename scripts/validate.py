#!/usr/bin/env python3
"""Check Open Character JSON records. Repository quality checks only.

Usage: python scripts/validate.py record.json [more.json ...]
       python scripts/validate.py --self-test
Needs: pip install "jsonschema[format]"

Structure is checked against the JSON Schema, then the consistency rules in
SPECIFICATION.md section 8. Whether a character is legal is not checked.
"""
import json
import math
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "0.1.0" / "character.schema.json"
ABILITIES = ("strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma")
FREE_FORM = ("extensions", "data")


def no_duplicates(pairs):
    names = [name for name, _ in pairs]
    if len(names) != len(set(names)):
        raise ValueError("duplicate member name")
    return dict(pairs)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)


def walk(node, path=""):
    """Yield (path, object) for every object, skipping free-form data."""
    if isinstance(node, dict):
        yield path, node
        for name, value in node.items():
            if name not in FREE_FORM:
                yield from walk(value, f"{path}/{name.replace('~', '~0').replace('/', '~1')}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk(value, f"{path}/{index}")


def resolve(doc, pointer):
    node = doc
    for part in pointer.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def run_steps(steps):
    total = 0
    for index, step in enumerate(steps):
        operation, value = step["operation"], step["value"]
        if (operation == "start") != (index == 0):
            raise ValueError("'start' must be the first step and only the first")
        if operation in ("start", "set"):
            total = value
        elif operation == "add":
            total += value
        elif operation == "subtract":
            total -= value
        elif operation == "multiply":
            total *= value
        elif operation == "minimum":
            total = max(total, value)
        elif operation == "maximum":
            total = min(total, value)
        if "round" in step:
            total = math.floor(total) if step["round"] == "down" else math.ceil(total)
    return total


def consistency(doc):
    problems, keys = [], {}
    objects = list(walk(doc))
    stats, progression = doc["statistics"], doc["progression"]

    def check(ok, path, message):
        if not ok:
            problems.append(f"{path}: {message}")

    # Local keys and the references to them
    for path, obj in objects:
        if "key" in obj:
            check(obj["key"] not in keys, path, f"key '{obj['key']}' is already used")
            keys[obj["key"]] = path

    def points_to(path, key, section):
        check(keys.get(key, "").startswith(section), path, f"no entry in {section or 'the record'} has key '{key}'")

    for path, obj in objects:
        for field, section in (("entry", ""), ("containedIn", "/equipment/items"), ("item", "/equipment/items"), ("resource", "/resources"), ("form", "/forms"), ("companion", "/companions"), ("carriedBy", "/companions")):
            if isinstance(obj.get(field), str):
                points_to(f"{path}/{field}", obj[field], section)
        if isinstance(obj.get("source"), str):
            points_to(f"{path}/source", obj["source"], "/spellcasting/sources")

    # Content ids
    ids = [(path, obj["id"]) for path, obj in objects if path and "id" in obj]
    ids += [("/content", i) for i in doc.get("content", {})] + [("/statistics/skills", i) for i in stats["skills"]]
    for path, content_id in ids:
        check(content_id.split(":")[0] in doc["sources"], path, f"source of '{content_id}' is not in sources")

    # Derivations and pointers
    for path, obj in objects:
        if "derivation" in obj:
            try:
                total = run_steps(obj["derivation"]["steps"])
                check(total == obj["value"], path, f"steps give {total}, value is {obj['value']}")
            except ValueError as error:
                check(False, path, str(error))
        for field in ("input", "target"):
            if field in obj:
                try:
                    found = resolve(doc, obj[field])
                except (KeyError, IndexError, ValueError, TypeError):
                    check(False, path, f"{field} '{obj[field]}' does not exist")
                    continue
                if field == "input":
                    check(found == obj["value"], path, f"input holds {found!r}, step says {obj['value']}")

    # Levels, scores and modifiers
    levels = {c["class"]["id"]: c["level"] for c in progression["classes"]}
    check(len(levels) == len(progression["classes"]), "/progression/classes", "a class is listed twice")
    check(sum(levels.values()) == stats["characterLevel"], "/statistics/characterLevel", "is not the sum of class levels")
    check(sum(stats["hitDice"].values()) == stats["characterLevel"], "/statistics/hitDice", "count is not the character level")
    if "history" in progression:
        counted = {}
        for level in progression["history"]:
            counted[level["class"]["id"]] = counted.get(level["class"]["id"], 0) + 1
        check(counted == levels, "/progression/history", "does not match progression.classes")
    for ability in ABILITIES:
        entry = stats["abilities"][ability]
        path, score = f"/statistics/abilities/{ability}", entry["score"]["value"]
        check(entry["modifier"] == (score - 10) // 2, path, "modifier does not fit the score")
        if "abilities" in doc and "derivation" not in entry["score"]:
            total = doc["abilities"]["base"][ability]
            for rise in doc["abilities"].get("increases", []):
                if rise["ability"] == ability:
                    total = max(total, min(total + rise["amount"], rise["maximum"]))
            check(total == score, path, f"base and increases give {total}, score is {score}")

    for section in ("companions", "forms"):
        for index, creature in enumerate(doc.get(section, [])):
            for ability, entry in creature.get("statistics", {}).get("abilities", {}).items():
                if ability in ABILITIES:
                    check(entry["modifier"] == (entry["score"]["value"] - 10) // 2, f"/{section}/{index}/statistics/abilities/{ability}", "modifier does not fit the score")

    # Spellcasting and containers
    sources = {s["key"] for s in doc.get("spellcasting", {}).get("sources", [])}
    check(sources == {s["source"] for s in stats.get("spellcasting", [])}, "/statistics/spellcasting", "does not cover every spellcasting source")
    holders = {i["key"]: i.get("containedIn") for i in doc.get("equipment", {}).get("items", [])}
    for key in holders:
        seen, current = set(), key
        while current is not None and current not in seen:
            seen.add(current)
            current = holders.get(current)
        check(current is None, "/equipment/items", f"'{key}' is inside itself")
    return problems


def check_file(path, validator):
    """Return (structural problems, consistency problems)."""
    try:
        doc = load(path)
    except ValueError as error:
        return [f"not usable JSON: {error}"], []
    structural = [f"{e.json_path}: {e.message}" for e in validator.iter_errors(doc)]
    return structural, [] if structural else consistency(doc)


def main(arguments):
    schema = load(SCHEMA)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    failed = False
    if arguments == ["--self-test"]:
        groups = (("examples", False, False), ("tests/invalid", True, False), ("tests/semantic", False, True))
        for folder, want_structural, want_consistency in groups:
            for path in sorted((ROOT / folder).glob("*.json")):
                structural, semantic = check_file(path, validator)
                good = bool(structural) == want_structural and bool(semantic) == want_consistency
                failed |= not good
                print(f"{'ok  ' if good else 'FAIL'} {folder}/{path.name}: {(structural + semantic or ['valid'])[0][:150]}")
        return int(failed)
    for path in arguments:
        structural, semantic = check_file(path, validator)
        failed |= bool(structural or semantic)
        print(f"{'FAIL' if structural or semantic else 'ok  '} {path}")
        for problem in structural + semantic:
            print(f"     {problem}")
    return int(failed)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
