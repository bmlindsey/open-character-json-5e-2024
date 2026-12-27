# Changelog

This page lists what has changed in the format, and how to update a character file you already have.

## 0.1.0 (preview)

The first version: the specification, the schema, four example characters and a checker.

### Updating an older file

The preview was first published on 24 December 2026 and has changed since. If you made a character file with an earlier copy, make these edits:

| If your file has | Change it to |
| --- | --- |
| Ids that start with `srd-5.2:`, `phb-2024:`, `dmg-2024:` or `mm-2024:` | The same ids starting with `5e-2024:`. For example, `srd-5.2:spell/shield` becomes `5e-2024:spell/shield`. This includes the 18 skill ids, and any path that contains one |
| `srd-5.2`, `phb-2024`, `dmg-2024` or `mm-2024` in `sources` | One entry for all of them: `"5e-2024": { "name": "Core Rulebooks (2024)", "ruleset": "5e-2024" }`. Leave out `license`, `version` and `url` |
| `book: "srd-5.2.1"` in a `citation` | The code of the core book that prints the rule, such as `phb-2024`, with that book's `heading` and `page`. Or remove the `citation`, which is optional |
| `modifier: 3` in ability scores | `modifier: { "value": 3 }`. Paths that point to it now end in `/modifier/value` |
| Plain numbers in `spellSlots`, `pactSlots`, `senses`, `carryingCapacity`, `attunementLimit` or `attacksPerAction` | `{ "value": … }`. You may add a `derivation` |
| `abilities.increases`, with `amount` | `abilities.changes`, with `operation` and `value` |
| `save: { "ability": "wisdom", "dc": 13 }` | `save: { "abilities": ["wisdom"], "dc": { "value": 13 } }` |
| `save` in `statistics.saveDcs` | `saves`, which is a list |
| `type: "ranged-weapon"` for a thrown Melee weapon, such as a javelin or handaxe | `type: "melee-weapon"` with `mode: "ranged"`. A dart stays `ranged-weapon` |
| One attack with both a `reach` and a `range` | Two attacks, one with `mode: "melee"` and one with `mode: "ranged"` |
| `costs` on a spell that leaves out the normal spell slot | `costs` that lists every way to pay. Where slots also work, add `{ "pay": "spell-slot", "minimumSlotLevel": … }` |
| `costs` that do not say which pool or item is used | `costs` that name the pool in `resource` or the item in `item` |
| Origin kind `other` for something a spell brought | Origin kind `spell` |
| `retained` inside a form's `statistics` | `retained` on the form itself |
| Derivation steps `minimum` and `maximum` | `at-least` and `at-most` |
| `publication` in a `citation` | `book`, with a book code such as `phb-2024`. `heading` is now required |

The other book codes in a `citation` do not change: `phb-2024`, `dmg-2024` and `mm-2024` are still correct there. Homebrew and other publishers keep their own prefixes.

The System Reference Document (SRD) is no longer a separate source or book code, because the core books print the same rules. If the Player's Handbook and the SRD print different names for an option, its id now uses the handbook's name. Check these ids by hand, because changing the prefix is not enough.

### New optional fields

- `mode` on an attack
- `statistics.jumpDistances` and `statistics.featureValues`
- `name` and `when` in `saveDcs`
- `also` in a cost
- `divide` as a step in a derivation

### Other changes

- Numbers that cannot be negative, such as a Hit Point maximum, are now checked.
- The recommended kinds in section 3 of the specification include the ones that Open Rules Reference JSON uses for rules terms.
- Section 3 gives more detailed advice on naming. Ids that do not follow it are still valid.
- Ids may still change before version 1.0.0. From 1.0.0 on, a correct id stays the same.
