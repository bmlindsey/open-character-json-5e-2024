# Changelog

## 0.1.0 (unreleased)

First working draft: specification, schema, four examples, and tests.

Changes to the draft since it was first published on 24 December 2026. A record written before them needs these edits:

| Before | Now |
| --- | --- |
| `modifier: 3` in ability scores | `modifier: { "value": 3 }`, and pointers to it end in `/modifier/value` |
| Plain numbers in `spellSlots`, `pactSlots`, `senses`, `carryingCapacity`, `attunementLimit` and `attacksPerAction` | `{ "value": … }`, with an optional `derivation` |
| `abilities.increases`, with `amount` | `abilities.changes`, with `operation` and `value` |
| `save: { "ability": "wisdom", "dc": 13 }` | `save: { "abilities": ["wisdom"], "dc": { "value": 13 } }` |
| `save` in `statistics.saveDcs` | `saves`, a list |
| `retained` inside a form's `statistics` | `retained` on the form itself |

New and optional: `statistics.jumpDistances`, `statistics.featureValues`, `name` and `when` in `saveDcs`, `also` in a cost, and `divide` in a derivation. A cost must now name its pool or item. Numbers that cannot be negative, such as a Hit Point maximum, are checked.
