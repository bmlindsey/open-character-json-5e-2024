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
| `type: "ranged-weapon"` for a thrown Melee weapon, such as a javelin or handaxe | `type: "melee-weapon"` with `mode: "ranged"`. A dart stays `ranged-weapon` |
| One attack entry with both a `reach` and a `range` | Two entries, with `mode: "melee"` and `mode: "ranged"` |
| `costs` on a spell left out the normal spell slot | `costs` lists every way to pay. Add `{ "pay": "spell-slot", "minimumSlotLevel": … }` where slots also work |
| Origin kind `other` for something a spell brought | Origin kind `spell` |
| `retained` inside a form's `statistics` | `retained` on the form itself |
| Steps `minimum` and `maximum` in a derivation | `at-least` and `at-most`, as in Open Rules Question JSON |
| `publication` in a `citation` of `content` | `book`, with a book code such as `phb-2024`. `heading` is required |

New and optional: `mode` on an attack, `statistics.jumpDistances`, `statistics.featureValues`, `name` and `when` in `saveDcs`, `also` in a cost, and `divide` in a derivation. A cost must now name its pool or item. Numbers that cannot be negative, such as a Hit Point maximum, are checked.

The recommended kinds in section 3 now include the ones that Open Rules Reference JSON uses for rules terms. An id stays the same when a later SRD adds the option.

The naming advice in section 3 is more detailed. It is still advice, so no id has become invalid, but ids that differ from it are worth correcting.
