#!/usr/bin/env python3
"""Check Open Character JSON files.

Usage: python scripts/validate.py character.json [more.json ...]
       python scripts/validate.py --self-test
Needs: pip install "jsonschema[format]"

Each file is checked against the JSON Schema, then against the rules in
section 8 of SPECIFICATION.md. Things that are unusual but allowed are printed
as warnings, and never make a file fail. Whether a character is legal under
the game rules is not checked.

--self-test checks the examples, then the sample mistakes in tests/cases.json.
"""
import copy
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError, validators

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "0.1.0" / "character.schema.json"
CASES = ROOT / "tests" / "cases.json"
ABILITIES = ("strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma")
FREE_FORM = ("extensions", "data")

# Fields that hold a key, and the sections the key may be in
KEY_FIELDS = {
    "entry": ("feats", "options", "features", "equipment/items", "companions", "forms"),
    "containedIn": ("equipment/items",),
    "item": ("equipment/items",),
    "resource": ("resources",),
    "form": ("forms",),
    "companion": ("companions",),
    "carriedBy": ("companions",),
    "source": ("spellcasting/sources",),
}
# Numbers that an adjustment or a current value may change
TARGETS = re.compile(r"/((companions|forms)/\d+/)?statistics/.+|/resources/\d+/maximum/value")
# Current values that may be given even when statistics has no such number, as with a Fly Speed from a spell
GAINED = re.compile(r"/((companions|forms)/\d+/)?statistics/(speeds/(walk|burrow|climb|fly|swim|[^/]+:[^/]+)|senses/(darkvision|blindsight|tremorsense|truesight|telepathy|[^/]+:[^/]+))/value")


def no_duplicates(pairs):
    names = [name for name, _ in pairs]
    if len(names) != len(set(names)):
        raise ValueError("duplicate member name")
    return dict(pairs)


def no_constant(text):
    raise ValueError(f"{text} is not a JSON number")


def finite(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError(f"{text} is too large")
    return number


def parse(text):
    return json.loads(text, object_pairs_hook=no_duplicates, parse_constant=no_constant, parse_float=finite)


def load(path):
    return parse(Path(path).read_text(encoding="utf-8"))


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


def step_into(node, part):
    """Follow one part of a JSON Pointer (RFC 6901). Raise LookupError if it leads nowhere."""
    part = part.replace("~1", "/").replace("~0", "~")
    if isinstance(node, dict):
        return node[part]
    if isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]*", part):
        return node[int(part)]
    raise LookupError(part)


def resolve(doc, pointer):
    node = doc
    for part in pointer.split("/")[1:]:
        node = step_into(node, part)
    return node


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def exact(number):
    """The number as written, so that 0.1 is one tenth."""
    return Fraction(str(number))


def run_steps(steps):
    """Return the running value after each step."""
    totals, total = [], Fraction(0)
    for index, step in enumerate(steps):
        operation, value = step["operation"], exact(step["value"])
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
        elif operation == "divide":
            total /= value
        elif operation == "at-least":
            total = max(total, value)
        elif operation == "at-most":
            total = min(total, value)
        if "round" in step:
            total = Fraction(math.floor(total) if step["round"] == "down" else math.ceil(total))
        totals.append(total)
    return totals


def permanent_score(ability, abilities):
    """The base score with every permanent change applied in order."""
    total = abilities["base"][ability]
    for change in abilities.get("changes", []):
        if change["ability"] != ability:
            continue
        operation, value = change["operation"], change["value"]
        if operation == "set":
            total = value
        elif operation == "add":
            # A change never moves a score that is already past its limit
            total = max(total, min(total + value, change.get("maximum", math.inf)))
        else:
            total = min(total, max(total - value, change.get("minimum", -math.inf)))
    return total


def find_cycle(graph):
    """Return one list of nodes that depend on each other in a circle, or None."""
    done = set()

    def visit(node, trail):
        if node in trail:
            return trail[trail.index(node):] + [node]
        if node in done:
            return None
        for following in graph.get(node, ()):
            cycle = visit(following, trail + [node])
            if cycle:
                return cycle
        done.add(node)
        return None

    for start in graph:
        cycle = visit(start, [])
        if cycle:
            return cycle
    return None


def consistency(doc):
    """Return (problems, warnings) for a record that has passed the schema."""
    problems, warnings, keys = [], [], {}
    objects = list(walk(doc))
    stats, progression, state = doc["statistics"], doc["progression"], doc.get("state", {})
    adjustments = {}
    for change in doc.get("adjustments", []):
        adjustments.setdefault(change["target"], []).append(change)

    def check(ok, path, message):
        if not ok:
            problems.append(f"{path}: {message}")

    def expect(ok, path, message):
        if not ok:
            warnings.append(f"{path}: {message}")

    def only_once(values, path, what):
        for value in sorted({v for v in values if values.count(v) > 1}):
            check(False, path, f"{what} '{value}' is listed twice")

    # Local keys and the references to them
    for path, obj in objects:
        if "key" in obj:
            check(obj["key"] not in keys, path, f"key '{obj['key']}' is already used")
            keys.setdefault(obj["key"], path)
    for path, obj in objects:
        for field, sections in KEY_FIELDS.items():
            if isinstance(obj.get(field), str):
                section = keys.get(obj[field], "").strip("/").rpartition("/")[0]
                check(section in sections, f"{path}/{field}", f"no entry in {' or '.join(sections)} has key '{obj[field]}'")

    # Content ids
    ids = [(path, obj["id"]) for path, obj in objects if path and "id" in obj]
    ids += [("/content", i) for i in doc.get("content", {})] + [("/statistics/skills", i) for i in stats["skills"]]
    for path, content_id in ids:
        check(content_id.split(":")[0] in doc["sources"], path, f"source of '{content_id}' is not in sources")

    # Printed places
    for content_id, entry in doc.get("content", {}).items():
        place = entry.get("citation", {})
        if "endPage" in place:
            check(place["endPage"] > place["page"], f"/content/{content_id}/citation", "endPage is not higher than page")

    # Costs
    for path, obj in objects:
        if "maximumAmount" in obj:
            check(obj["maximumAmount"] >= obj["amount"], path, "maximumAmount is below amount")

    # Derivations: arithmetic, inputs, and no value that depends on itself
    derived = {path: obj["derivation"]["steps"] for path, obj in objects if "derivation" in obj}
    running, depends = {}, {}
    for path, steps in derived.items():
        value = resolve(doc, path)["value"]
        try:
            running[path] = run_steps(steps)
            check(running[path][-1] == value, path, f"steps give {running[path][-1]}, value is {value}")
        except ValueError as error:
            check(False, path, str(error))
        for index, step in enumerate(steps):
            if "input" not in step:
                continue
            here, pointer = f"{path}/derivation/steps/{index}", step["input"]
            try:
                found = resolve(doc, pointer)
            except LookupError:
                check(False, here, f"input '{pointer}' does not exist")
                continue
            if not is_number(found):
                check(False, here, f"input '{pointer}' is not a number")
            elif any(pointer.startswith(f"{other}/derivation/") for other in derived):
                check(False, here, "input is inside a derivation, not a recorded number")
            else:
                check(exact(found) == exact(step["value"]), here, f"input holds {found}, step says {step['value']}")
                depends.setdefault(path, []).append(pointer.rpartition("/")[0])
    cycle = find_cycle(depends)
    check(not cycle, cycle[0] if cycle else "", f"depends on itself: {' -> '.join(cycle or [])}")

    # Adjustments and current values: what they change must be a finished number
    def check_target(path, change, gained=None):
        target = change["target"]
        try:
            found = resolve(doc, target)
        except LookupError:
            check(gained and gained.fullmatch(target), path, f"target '{target}' does not exist")
            found = 0
        allowed = TARGETS.fullmatch(target) and "/derivation/" not in target
        check(allowed and is_number(found), path, f"target '{target}' is not a finished number")
        whole = "/extensions/" not in target and not target.endswith("/challengeRating")
        check(not whole or exact(change["value"]).denominator == 1, path, "value must be a whole number")

    for index, change in enumerate(doc.get("adjustments", [])):
        check_target(f"/adjustments/{index}", change)
    for index, change in enumerate(state.get("effective", [])):
        check_target(f"/state/effective/{index}", change, GAINED)

    # Levels
    levels = {c["class"]["id"]: c["level"] for c in progression["classes"]}
    check(len(levels) == len(progression["classes"]), "/progression/classes", "a class is listed twice")
    check(sum(levels.values()) == stats["characterLevel"], "/statistics/characterLevel", "is not the sum of class levels")
    check(sum(stats["hitDice"].values()) == stats["characterLevel"], "/statistics/hitDice", "count is not the character level")
    if "history" in progression:
        counted = {}
        for level in progression["history"]:
            counted[level["class"]["id"]] = counted.get(level["class"]["id"], 0) + 1
        check(counted == levels, "/progression/history", "does not match progression.classes")

    # Ability scores and modifiers
    for ability, entry in stats["abilities"].items():
        path = f"/statistics/abilities/{ability}/score"
        if ability not in doc.get("abilities", {}).get("base", {}):
            continue
        base, score = doc["abilities"]["base"][ability], entry["score"]["value"]
        total, changes = permanent_score(ability, doc["abilities"]), adjustments.get(f"{path}/value", [])
        if path not in derived:
            for change in changes:
                total = change["value"] if change["operation"] == "set" else total + change["value"]
            check(total == score, path, f"base and changes give {total}, score is {score}")
        elif path in running:
            check(running[path][0] == base, path, f"derivation starts at {running[path][0]}, base score is {base}")
            if total not in running[path]:
                check(False, path, f"derivation never reaches {total}, the result of base and changes")
            elif not changes:
                for step in derived[path][running[path].index(total) + 1:]:
                    known = "source" in step or step.get("input", "").startswith("/abilities/")
                    expect(known, path, f"step '{step['label']}' is not in abilities and names no source")
    creatures = [(f"/{section}/{index}/statistics", creature.get("statistics", {})) for section in ("companions", "forms") for index, creature in enumerate(doc.get(section, []))]
    for root, numbers in [("/statistics", stats)] + creatures:
        for ability, entry in numbers.get("abilities", {}).items():
            path = f"{root}/abilities/{ability}/modifier"
            if ability in ABILITIES and f"{path}/value" not in adjustments:
                check(entry["modifier"]["value"] == (entry["score"]["value"] - 10) // 2, path, "does not fit the score")

    # Attacks: a range alone does not say how the attack is made
    for root, numbers in [("/statistics", stats)] + creatures:
        for index, attack in enumerate(numbers.get("attacks", [])):
            unclear = attack.get("type") in ("melee-weapon", "ranged-weapon") and "range" in attack and "mode" not in attack
            expect(not unclear, f"{root}/attacks/{index}", "has a range and no mode, so it may be a melee or a ranged attack")

    # Proficiency: only compared where nothing explains a difference
    bonus, proficiencies = stats["proficiencyBonus"]["value"], doc["proficiencies"]
    added = {"none": 0, "half": bonus // 2, "proficient": bonus, "expertise": 2 * bonus}

    def plain(path, entry, ability, training):
        if "derivation" not in entry and f"{path}/value" not in adjustments and ability in stats["abilities"] and training in added:
            total = stats["abilities"][ability]["modifier"]["value"] + added[training]
            expect(entry["value"] == total, path, f"modifier and training give {total}, value is {entry['value']}, and nothing explains it")

    for skill, entry in stats["skills"].items():
        path = f"/statistics/skills/{skill.replace('~', '~0').replace('/', '~1')}"
        training = entry["training"]
        if "skills" in proficiencies and training in added:
            ranks = {grant["rank"] for grant in proficiencies["skills"] if grant["ref"]["id"] == skill}
            if ranks <= {"proficient", "expertise"}:
                fitting = ("expertise",) if "expertise" in ranks else ("proficient",) if ranks else ("none", "half")
                expect(training in fitting, path, f"training is '{training}', recorded grants give '{fitting[0]}'")
        plain(path, entry, entry["ability"], training)
    if "savingThrows" in proficiencies:
        proficient = {grant["ability"] for grant in proficiencies["savingThrows"]}
        for ability, entry in stats["savingThrows"].items():
            if ability != "extensions":
                plain(f"/statistics/savingThrows/{ability}", entry, ability, "proficient" if ability in proficient else "none")

    # Spellcasting and containers
    sources = [s["key"] for s in doc.get("spellcasting", {}).get("sources", [])]
    covered = [s["source"] for s in stats.get("spellcasting", [])]
    check(set(sources) == set(covered), "/statistics/spellcasting", "does not cover every spellcasting source")
    only_once(covered, "/statistics/spellcasting", "source")
    holders = {i["key"]: i.get("containedIn") for i in doc.get("equipment", {}).get("items", [])}
    for key in holders:
        seen, current = set(), key
        while current is not None and current not in seen:
            seen.add(current)
            current = holders.get(current)
        check(current is None, "/equipment/items", f"'{key}' is inside itself")

    # State: a repeated entry is a mistake, an amount past its limit is only unusual
    only_once([e["target"] for e in state.get("effective", [])], "/state/effective", "target")
    only_once([r["resource"] for r in state.get("resources", [])], "/state/resources", "pool")
    only_once([c["companion"] for c in state.get("companions", [])], "/state/companions", "companion")
    current = {e["target"]: e["value"] for e in state.get("effective", [])}

    def limit(pointer):
        """The value in force now, or None when it is not recorded."""
        try:
            return current.get(pointer, resolve(doc, pointer))
        except LookupError:
            return None

    def within(amount, maximum, path, what):
        expect(maximum is None or amount <= maximum, path, f"{what} is {amount}, the maximum is {maximum}")

    def check_vitals(vitals, path, root):
        points = vitals.get("hitPoints")
        if points:
            pointer = f"{root}/hitPointMaximum/value"
            maximum = limit(pointer)
            if maximum is not None and pointer not in current:
                maximum -= points.get("maximumReduction", 0)
            within(points["current"], maximum, f"{path}/hitPoints", "current")
        for die, spent in vitals.get("hitDiceSpent", {}).items():
            if limit(f"{root}/hitDice") is not None:
                within(spent, limit(f"{root}/hitDice/{die}") or 0, f"{path}/hitDiceSpent", f"spent {die}")
        within(vitals.get("exhaustion", 0), 6, f"{path}/exhaustion", "level")

    form = keys.get(state.get("activeForm", {}).get("form"))
    own = "/statistics" if form is None or limit(f"{form}/statistics/hitPointMaximum/value") is None else f"{form}/statistics"
    check_vitals({k: v for k, v in state.items() if k == "hitPoints"}, "/state", own)
    check_vitals({k: v for k, v in state.items() if k != "hitPoints"}, "/state", "/statistics")
    for index, companion in enumerate(state.get("companions", [])):
        if companion["companion"] in keys:
            check_vitals(companion, f"/state/companions/{index}", f"{keys[companion['companion']]}/statistics")
    for index, pool in enumerate(state.get("resources", [])):
        if pool["resource"] in keys:
            within(pool["spent"], limit(f"{keys[pool['resource']]}/maximum/value"), f"/state/resources/{index}", "spent")
    slots = state.get("spellSlots", {})
    for level, spent in slots.get("spent", {}).items():
        within(spent, limit(f"/statistics/spellSlots/{level}/value") or 0, "/state/spellSlots/spent", f"level {level}")
    if "pactSpent" in slots:
        within(slots["pactSpent"], limit("/statistics/pactSlots/count/value") or 0, "/state/spellSlots/pactSpent", "spent")
    for name, count in state.get("deathSaves", {}).items():
        if name != "extensions":
            within(count, 3, f"/state/deathSaves/{name}", "count")
    expect(not (state.get("dead") and state.get("stable")), "/state", "is both dead and stable")
    return problems, warnings


def whole_pattern(validator, pattern, instance, schema):
    """In Python a final $ also allows a line break after it. JSON Schema does not."""
    if isinstance(instance, str) and not re.search(re.sub(r"\$$", r"\\Z", pattern), instance):
        yield ValidationError(f"{instance!r} does not match {pattern!r}")


SchemaValidator = validators.extend(Draft202012Validator, {"pattern": whole_pattern})


def check_text(text, validator):
    """Return the findings by kind: json, structure, consistency and warning."""
    found = {"json": [], "structure": [], "consistency": [], "warning": []}
    try:
        doc = parse(text)
    except ValueError as error:
        found["json"].append(f"not usable JSON: {error}")
        return found
    found["structure"] = [f"{e.json_path}: {e.message}" for e in validator.iter_errors(doc)]
    if not found["structure"]:
        found["consistency"], found["warning"] = consistency(doc)
    return found


def apply_changes(doc, changes):
    """Apply 'add', 'replace' and 'remove' operations, as in JSON Patch (RFC 6902)."""
    doc = copy.deepcopy(doc)
    for change in changes:
        parent, _, last = change["path"].rpartition("/")
        node, name = resolve(doc, parent), last.replace("~1", "/").replace("~0", "~")
        if isinstance(node, list):
            name = len(node) if name == "-" else int(name)
        if change["op"] == "add":
            node.insert(name, change["value"]) if isinstance(node, list) else node.update({name: change["value"]})
            continue
        node[name]  # must already be there
        if change["op"] == "replace":
            node[name] = change["value"]
        else:
            del node[name]
    return doc


def self_test(validator):
    """Every example must be clean, and every case must give the finding it names and no other kind."""
    failed = False
    examples = sorted((ROOT / "examples").glob("*.json"))
    cases = load(CASES)
    kinds = {case["expect"] for case in cases}
    if not examples or kinds != {"valid", "json", "structure", "consistency", "warning"}:
        print("FAIL examples or a kind of case is missing")
        failed = True

    def report(name, found, kind, message):
        nonlocal failed
        others = [text for other, texts in found.items() if other != kind for text in texts]
        texts = found.get(kind, [])
        # A schema can report one mistake several ways. The other checks must report only the one named.
        hit = any if kind == "structure" else all
        good = not others and (kind == "valid" or bool(texts) and hit(message in text for text in texts))
        failed |= not good
        print(f"{'ok  ' if good else 'FAIL'} {name}: {'valid' if good and kind == 'valid' else (others + texts or ['nothing found'])[0][:150]}")

    for path in examples:
        report(f"examples/{path.name}", check_text(path.read_text(encoding="utf-8"), validator), "valid", "")
    for case in cases:
        text = json.dumps(apply_changes(load(ROOT / "examples" / case["base"]), case.get("changes", [])))
        if "replaceText" in case:
            old, new = case["replaceText"]
            if text.count(old) != 1:
                raise ValueError(f"{case['name']}: the text to replace must appear once")
            text = text.replace(old, new)
        report(case["name"], check_text(text, validator), case["expect"], case.get("message", ""))
    print(f"{len(examples)} examples, {len(cases)} cases")
    return int(failed)


def main(arguments):
    schema = load(SCHEMA)
    Draft202012Validator.check_schema(schema)
    validator = SchemaValidator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    if arguments == ["--self-test"]:
        return self_test(validator)
    failed = False
    for path in arguments:
        found = check_text(Path(path).read_text(encoding="utf-8"), validator)
        problems = found["json"] + found["structure"] + found["consistency"]
        failed |= bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {path}")
        for problem in problems:
            print(f"     {problem}")
        for warning in found["warning"]:
            print(f"     warning: {warning}")
    return int(failed)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
