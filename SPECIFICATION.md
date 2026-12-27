# Open Character JSON Specification for 5e (2024)

Version 0.1.0 (preview)

Open Character JSON is a file format for one fifth-edition player character under the 2024 rules. A character file can hold three things:

- the choices that made the character, such as class, feats and spells
- the finished numbers, such as Armor Class and skill bonuses
- an explanation of how each number was reached, if the file's author adds one

An app that only wants to show a character sheet can read the numbers without knowing the rules. A teaching app can also show the reasoning behind them.

The format is not tied to any app. It can describe any 2024 character: any class, subclass, species, feat, spell or item, from any book or from homebrew. The files published here contain names and numbers only, never rules text. Section 10 explains what is safe to publish and what belongs in a private file.

**Where to find things**

- This document explains what everything means.
- The [schema](schemas/0.1.0/character.schema.json) lists every field with a short description. Software can use it to check a file automatically. It is written in JSON Schema Draft 2020-12.
- The [examples](https://github.com/bmlindsey/open-character-json-5e-2024/tree/main/examples) are complete character files.

**Words used in this document**

| Word | Meaning |
| --- | --- |
| Record | One character file |
| Writer | A person or app that creates or saves a record |
| Reader | A person or app that opens a record |
| Must | Required |
| Should | Recommended, but not required |
| May | Allowed |

**The lists in this document are recommendations, not limits.** You can use your own books, categories, words and data. The recommended names only make a record easier for other apps to understand. Section 3 explains how to add your own, and lists the few things that are fixed.

The format does not cover Bastions.

## 1. A record at a glance

| Section | Required | What it holds |
| --- | --- | --- |
| `$schema` | | Where the schema is, for text editors that can use it |
| `format`, `schemaVersion`, `ruleset` | yes | What kind of file this is |
| `id` | yes | A permanent identifier for the character |
| `meta` | | Dates, a save counter, and the app that wrote the file |
| `sources` | yes | Every book or other source the record uses |
| `identity` | yes | Name, looks, personality, story |
| `species` | yes | Species and size |
| `background` | yes | Background |
| `progression` | yes | Classes, levels, subclasses, experience, level history |
| `abilities` | | Starting ability scores and each permanent change |
| `proficiencies` | yes | Saving throws, skills, tools, weapons, armor, languages |
| `feats` | yes | Every feat |
| `features` | yes | Class, subclass and species features |
| `options` | | Choices made within features |
| `weaponMasteries` | | Weapons whose mastery property the character can use |
| `spellcasting` | | Ways of casting, and the spells in each |
| `resources` | | Limited uses, points and charges |
| `equipment` | | Items and coins |
| `companions` | | Familiars, mounts and other linked creatures |
| `forms` | | Other shapes the character can take |
| `statistics` | yes | The finished numbers |
| `adjustments` | | Permanent exceptions to the normal rules |
| `state` | | What changes during play |
| `content` | | Details of options, so a reader needs no rulebook data |
| `extensions` | | Extra data belonging to one app |

## 2. Four kinds of information

Everything about a character is one of four kinds.

| Kind | Examples | Where it goes |
| --- | --- | --- |
| **Chosen** by the player | class, feat, skill picks, prepared spells | `species`, `background`, `progression`, `feats`, `options`, `spellcasting` and similar sections |
| **Granted** by a rule, with no choice | saving throw proficiencies, always-prepared spells | the same sections, with an `origin` that says what granted it |
| **Calculated** from the others | Armor Class, save DC, skill bonuses | `statistics` |
| **Current** during play | Hit Points left, slots spent | `state` |

**Record both choices and grants.** An app with the full rules could work out the grants from the class and level, but other apps could not. Storing them means any app can read any class, homebrew included. The cost is a little repetition.

**Record each choice once.** A chosen skill goes in `proficiencies`, and not also in `options`. A Fighting Style feat goes in `feats`. Use `options` only for choices that have no other home.

**The finished numbers are required.** A reader may show them exactly as they are. When something changes, the writer must update every number that depends on it, and any explanation of that number. A reader that finds a mismatch should say so, and must not quietly correct it. To break the normal rules on purpose, use `adjustments`, so that the reason sits beside the unusual number.

**Missing means "not recorded".** It never means zero, false or none. An empty list means "none". The schema does not fill in any default values.

## 3. Common building blocks

### Content references

A spell, feat, class or item is named by a reference:

```json
{ "id": "5e-2024:spell/fire-bolt", "name": "Fire Bolt" }
```

The `id` has the form `source:kind/slug`. It can have more parts, as in `5e-2024:feature/fighter/second-wind`.

- `source` says whose content it is, such as the core rules or your own setting. It must be listed in the record's `sources`.
- `kind` is the type of thing. It gives the Shield spell and the shield on your arm different ids.
- `slug` is the English name in lowercase. Remove apostrophes and commas, and turn other gaps into single hyphens. More detail is under "Naming the same thing the same way" below.
- `name` is the name to show people. It should be included, and may be in any language. When two references are compared, only the `id` counts.

The source prefix `5e-2024` is reserved for the official 2024 core rules. The ids of the 18 standard skills always use it, as in `5e-2024:skill/stealth`.

A reader that does not recognize an id must keep it, and should show the name.

### Recommended kinds

| Kind | Used for |
| --- | --- |
| `class`, `subclass`, `species`, `background`, `feat` | The main building choices |
| `feature` | What a class or subclass gives |
| `trait` | What a species or creature has |
| `option` | Anything picked from a feature's own list, with the list in the middle: `option/metamagic/subtle-spell` |
| `spell`, `spell-school` | Spells and schools of magic |
| `skill`, `tool`, `language` | Proficiencies |
| `weapon`, `armor`, `gear`, `magic-item` | Equipment |
| `weapon-group`, `armor-group` | Groups, such as Martial weapons or Heavy armor |
| `weapon-property`, `mastery` | Weapon properties and mastery properties |
| `condition`, `damage-type`, `creature-type`, `creature`, `action` | Rules terms, creatures and actions |
| `area-of-effect`, `attitude`, `hazard`, `ability`, `sense`, `rule` | Other rules terms. A character rarely needs them, but [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) uses them |

`option` covers Metamagic, Eldritch Invocations, maneuvers, lineages, ancestries and any similar list. Any other lowercase word is also valid as a kind.

### Recommended source prefixes

Two apps can recognize the same option only if they use the same prefix for its source. The schema accepts any prefix, so this is advice.

| Prefix | Source |
| --- | --- |
| `5e-2024` | Anything printed in the official 2024 core rules: the Player's Handbook, Dungeon Master's Guide, Monster Manual and System Reference Document (SRD) |
| Any other prefix | Everything else, such as other books and homebrew |

**The prefix says whose rules they are.** `5e-2024` does not say which book prints an option, or that its text may be copied. The book goes in a `citation`, described under `content` in section 6. Section 10 covers what may be shared.

For another book, the title written as a slug is an easy choice. For homebrew, a distinctive prefix is less likely to clash with someone else's, such as the name of your setting or a web domain you control (`com.example.tides`).

### Naming the same thing the same way

Two records can be compared only when they use the same id for the same option. This is advice. A record that does not follow it is still valid.

| Instead of | Use | Why |
| --- | --- | --- |
| `5e-2024:spell/light-spell` | `5e-2024:spell/light` | The slug is only the name. The kind already says that it is a spell |
| `5e-2024:feat/magic-initiate-wizard` | `5e-2024:feat/magic-initiate` | A choice made within an option is recorded as a choice, not in the id |
| `5e-2024:feature/second-wind` | `5e-2024:feature/fighter/second-wind` | Including the class keeps apart features that share a name |
| `players-handbook:spell/shield` | `5e-2024:spell/shield` | All the core rules share one prefix, whichever book you read |

**Writing the name**

- Use the name as the source prints it, singular or plural. Leave out details about the character, such as a quantity, a level or how it was gained.
- Replace accented letters with plain ones. Write `&` as `and`, and a `+` before a number as `plus`.
- For the core rules, take the name from the Player's Handbook if it is there. Otherwise, use the core book that prints it. The SRD prints a few options under a different name, which `name` may show.

**The middle parts** say what an option belongs to:

| What it is | Form |
| --- | --- |
| Subclass | `subclass/<class>/<subclass>` |
| Class feature | `feature/<class>/<feature>` |
| Subclass feature | `feature/<class>/<subclass>/<feature>` |
| Species or creature trait | `trait/<species or creature>/<trait>` |
| Pick from a feature's list | `option/<list>/<pick>` |

Spells, feats, items and the other kinds need no middle part. A feature that improves at a later level keeps the same id. Its new numbers are in `statistics` and `resources`.

**The id does not depend on how the option was gained.** The Light spell has the same id whether it comes from a class, a feat or an item. Its `source` or `origin` tells them apart. The class list picked for Magic Initiate goes in the `list` of its entry in `spellcasting.sources`. A feat taken twice has two entries with different keys.

**A feature or trait takes the prefix of the source that adds it.** A homebrew subclass of a core class is `tidebound:subclass/fighter/example-subclass`.

**A correct id does not change from version 1.0.0 on.** Before version 1.0.0 of this specification, the id for an option may still change, and the [changelog](CHANGELOG.md) explains each change. From 1.0.0 on, an id stays the same. Only an id that was wrong from the start is corrected.

[Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) follows the same rule, but counts from version 1.0.0 of each collection of references. It lists an old id in `formerIds` or explains the change in the changelog.

**Reprints and variants.** A reprint or a printed correction keeps the id. For a source that is a single book, `version` can say which printing was used. A new version that works differently, or your own variant, gets an id under its own source. `basedOn` in `content` can name the original.

**The id does not say where you read the rule.** The book and page go in `citation` in `content`.

### Your own words

Many fields take a word from a recommended list, such as `carry: "worn"` or `recovery.on: "long-rest"`. All of them also accept a word of your own, written as `prefix:word`:

```json
{ "on": "tidebound:high-tide", "amount": "all", "note": "Once per tide, while standing in the sea" }
```

The prefix shows that the word is deliberate and not a spelling mistake. A reader that does not know the word should show it, with any note beside it. You can add extra ability scores, movement types, senses and coins in the same way, with a `prefix:word` name next to the standard ones.

There is no upper limit on levels, ability scores, spell levels or die sizes.

**What is fixed.** Readers rely on these, so they cannot be changed:

- the names of the format's own fields
- the arithmetic operations in a derivation
- the three `prepared` values and the three `rights` values
- the six standard abilities and 18 standard skills, which must be present. You may add more

Anything that fits nowhere else can go in `extensions`, which is allowed on almost every object.

### Costs

`costs` lists the ways to pay for using a feature, option, spell or attack. Each entry is a separate choice. This feature can be paid for with one use of Channel Divinity, or with a level 2 spell slot:

```json
[{ "pay": "resource", "resource": "channel-divinity", "amount": 1 }, { "pay": "spell-slot", "minimumSlotLevel": 2 }]
```

`pay` says what is spent. When the amount can vary, `amount` is the smallest and `maximumAmount` is the largest.

| `pay` | Also needs | May have |
| --- | --- | --- |
| `resource` | `resource`, the key of the pool | `amount`, `maximumAmount` |
| `item` | `item`, the key of the item used up | `amount`, `maximumAmount` |
| `spell-slot`, `pact-slot` | | `minimumSlotLevel` (if missing, any level works), `amount`, `maximumAmount` |
| `hit-die` | | `amount`, `maximumAmount` |
| `free` | | nothing to count |
| `other`, or a word of your own | | any of these fields |

Every kind may have a `note`. When two things are paid together, the second goes in `also`:

```json
[{ "pay": "spell-slot", "minimumSlotLevel": 1, "also": [{ "pay": "resource", "resource": "sorcery-points", "amount": 2 }] }]
```

Section 5 explains how this works for spells, under `spellcasting`.

### Origins

An `origin` says what gave the character something:

```json
{ "kind": "feat", "id": "5e-2024:feat/magic-initiate", "characterLevel": 1, "entry": "magic-initiate" }
```

- `characterLevel` is the character's total level when it was gained.
- `entry` is the `key` of one feat, option, feature, item, companion or form in this record. It is needed when the same feat was taken twice, to say which one is meant.

The standard kinds are `class`, `subclass`, `species`, `background`, `feat`, `feature`, `spell`, `item`, `creature`, `creation` (a general rule of character creation) and `other` (such as a GM award). Use `spell` for something a spell brought, such as a familiar:

```json
{ "kind": "spell", "id": "5e-2024:spell/find-familiar" }
```

### Keys

A `key` is a short name for one entry, so that other parts of the same record can point to it. Each key must be used only once in a record. These fields hold a key:

- `entry`, `containedIn`, `item`, `form`, `companion` and `carriedBy`
- `resource`, including inside a cost
- `source`, inside `spellcasting` and `state.concentration`

### Finished numbers and how they were reached

A calculated number has a `value`. It may also have a `derivation`, which shows step by step how the value was reached:

```json
{
  "value": 17,
  "derivation": {
    "steps": [
      { "label": "Chain Mail", "operation": "start", "value": 16, "source": { "id": "5e-2024:armor/chain-mail", "name": "Chain Mail" } },
      { "label": "Defense", "operation": "add", "value": 1, "source": { "id": "5e-2024:feat/defense", "name": "Defense" } }
    ],
    "alternatives": [
      { "label": "Unarmored", "value": 11, "explanation": "10 plus the Dexterity modifier. Not used because the character wears armor." }
    ],
    "explanation": "Heavy armor sets a fixed Armor Class, so the Dexterity modifier is not used. The Defense feat adds 1 while armor is worn."
  }
}
```

Every number in `statistics` that a rule works out has this shape, and so does the maximum of a pool. Skills, `saveDcs` and `featureValues` hold `value` and `derivation` beside their other fields.

Plain numbers are used only for facts and counts. These are the total level, Hit Point Dice, Challenge Rating, dice such as `2d6`, the reach and range of an attack, quantities, and everything in `state`.

**Steps** are applied in order. The first must be `start`, and the last result must equal `value` exactly.

| Operation | What it does to the running total |
| --- | --- |
| `start` | Begins with this number |
| `add`, `subtract`, `multiply`, `divide` | Ordinary arithmetic, with no rounding. Dividing by 0 is not allowed |
| `at-least` | Raises the total to this number if it is lower |
| `at-most` | Lowers the total to this number if it is higher |
| `set` | Replaces the total |

**Rounding.** `round` applies after the step it is on. `down` goes to the next lower whole number and `up` to the next higher one, so -0.5 rounds down to -1.

**Units** stay the same between steps. A distance in feet stays in feet.

**`input`** points to the place in the record where a step's number is stored, and the two numbers must match. It is written as a [JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901), which is a path such as `/statistics/proficiencyBonus/value`. It must lead to a number outside any derivation, and that number must not itself depend on the value being explained. Positions in a list are written `0`, `1`, `2` and so on. A writer that reorders a list must update the pointers into it.

**`alternatives`** lists methods that were available but not used.

**`label` and `explanation`** are the writer's own words, not quoted rules text.

A derivation describes a calculation that is already done. It is never a formula to run. Steps that add up show that the arithmetic is right. They do not prove that the right rule was used.

## 4. Sections: who and what

### `$schema`, `format`, `schemaVersion`, `ruleset`

- `format` is always `open-character-json`.
- `schemaVersion` is the exact version of this specification that the record follows, such as `0.1.0`.
- `ruleset` is always `5e-2024`. It names the game rules, while `schemaVersion` names the file format.
- `$schema` is optional. It only helps text editors.

### `id`

A UUID (a long, randomly made identifier) created with the character. It must stay the same through edits, level-ups and moves between apps. A deliberate copy of the character should get a new one.

### `meta`

Facts about the file, not the character:

- `createdAt` and `modifiedAt` are dates.
- `revision` is a counter that goes up by one on each save.
- `generator` is the app that wrote the file.

### `sources`

One entry for each source prefix used in the record. Each has a name and the rules edition it was written for. It can also have a version, web address, authors, publisher and license.

```json
{
  "5e-2024": { "name": "Core Rulebooks (2024)", "ruleset": "5e-2024" },
  "lanternworks": { "name": "Lanternworks", "version": "1.0.0", "ruleset": "5e-2024", "homebrew": true }
}
```

**The core rules have one entry.** `5e-2024` covers all the core books and the SRD. Do not give it the SRD's license, because it also covers books that are not openly licensed.

**The rules edition is always clear.** Every id names its source, and every source must state its `ruleset`. A character can combine a 2024 class, an older subclass and a homebrew feat. That record has three sources, and each part shows its own edition. Older books are marked `"ruleset": "5e-2014"`. Homebrew states the edition it was written for.

### `identity`

Name, player, pronouns, alignment, faith, appearance, personality, backstory and notes. Only the name is required. Nothing here affects a calculation.

### `species`

The species, with the character's `size` and `creatureType`.

- Creature type matters because some spells work only on Humanoids, and some species are not Humanoids.
- Size is recorded because some species, such as Human and Tiefling, let the player choose it.

A lineage, legacy or ancestry goes in `options`. Species traits go in `features`.

### `background`

Only the name of the background. What it gives goes in the matching sections, with an origin of kind `background`:

- ability increases in `abilities`
- its feat in `feats`
- its skills and tool in `proficiencies`

A custom background works the same way as a published one.

### `progression`

`classes` has one entry per class, with its level and, once chosen, its subclass. The total level is the sum.

`method` is `xp` or `milestone`.

`history` is optional. It has one entry per character level, in the order gained, with the class and the Hit Point result of that level. It matters in two cases:

- The first class decides the full starting proficiencies and the maximum Hit Points at level 1. Later classes give fewer proficiencies.
- A rolled Hit Point result cannot be worked out again.

In `history`, `hitPoints.value` is the die result alone. The Constitution modifier is left out, because a change to it applies to every level.

### `abilities`

Where the ability scores came from: how they were generated, the `base` scores, and each permanent change in the order it happened. Under the 2024 rules the first changes come from the background, not the species.

```json
[
  { "ability": "strength", "operation": "add", "value": 2, "maximum": 20, "origin": { "kind": "background", "id": "5e-2024:background/soldier" } },
  { "ability": "charisma", "operation": "subtract", "value": 1, "minimum": 1, "origin": { "kind": "other", "note": "A bargain with a hag" } }
]
```

- `add` raises the score. `maximum` is the limit of that one increase: 20 for backgrounds and Ability Score Improvement, 30 for Epic Boon feats, and 25 for the level 20 Barbarian and Monk features. An increase never lowers a score that is already above its maximum.
- `subtract` lowers the score for good. `minimum` is its limit. A temporary lowering goes in `state.abilityReductions`.
- `set` replaces the score.
- Leave out `maximum` or `minimum` only when there is no limit.

The section is optional. If you include it, it must list every permanent change.

**Scores set by an item.** A score that depends on wearing something, such as an Amulet of Health, is not a permanent change. Its derivation starts at the base score, applies the permanent changes, and then shows the item as a further step with its `source`. An award from the GM goes in `adjustments`.

## 5. Sections: what the character can do

### `proficiencies`

Six lists: `savingThrows`, `skills`, `tools`, `weapons`, `armor` and `languages`.

There is one entry for each time a proficiency was granted, which keeps the reason for each one. A Rogue with Stealth from the class and Expertise in it has two entries, and the higher `rank` applies.

Weapons and armor may name a group, such as `5e-2024:weapon-group/martial`, or a single item. `armor` covers what the 2024 rules call armor training.

### `feats`

Every feat, whatever it came from: Origin, General, Fighting Style and Epic Boon.

Ability Score Improvement is a feat in the 2024 rules, so it is listed here. The increases it gives are in `abilities`, with an `entry` that points back to the feat. Each feat has a `key` because some can be taken more than once.

### `features`

The class, subclass and species features the character has now. Feats and options are not repeated here.

- `summary` is a short description in the writer's own words.
- `costs` says what using the feature spends.

### `options`

Choices within a feature that have no section of their own, such as a species lineage, Divine Order, Metamagic, Eldritch Invocations or known Wild Shape forms.

`feature` is what offered the choice, and `selected` is what was picked. One pick can lead to another. Link them with `key` and `entry`, as with this Eldritch Invocation and the cantrip chosen for it:

```json
[
  { "key": "agonizing-blast", "feature": { "id": "5e-2024:feature/warlock/eldritch-invocations" }, "selected": [{ "id": "5e-2024:option/eldritch-invocations/agonizing-blast" }], "origin": { "kind": "feature", "id": "5e-2024:feature/warlock/eldritch-invocations", "characterLevel": 3 } },
  { "feature": { "id": "5e-2024:option/eldritch-invocations/agonizing-blast" }, "selected": [{ "id": "5e-2024:spell/eldritch-blast" }], "origin": { "kind": "feature", "entry": "agonizing-blast" } }
]
```

If nothing suitable has an id, a selection may be a plain `value`. Many 2024 choices can be changed after a rest, and `changes` says when.

**Blank choices.** When nothing is picked, use `unselected` in place of `selected`, with a `reason`. A reader can then tell a deliberate blank from missing data.

| Reason | Meaning |
| --- | --- |
| `chosen-on-use` | The pick is made each time the feature is used |
| `not-yet-chosen` | The player has not decided |
| `declined` | The player chose to pick nothing |
| `unknown` | The writer does not know |

### `weaponMasteries`

The kinds of weapon whose mastery property the character can use now. This is the player's choice. The property itself belongs to the weapon, and each attack in `statistics.attacks` shows the one that can be used.

### `spellcasting`

`sources` lists each separate way of casting, with its ability. There is one for each spellcasting class, and one for each species, feat or item that grants spells.

| Kind | Used for |
| --- | --- |
| `spellcasting` | The class feature whose slots are shared between classes |
| `pact-magic` | The Warlock's separate slots |
| `granted` | Spells from elsewhere that bring no slots |

A source may leave out `ability`, since some items cast spells without using the character's own.

`spells` lists every spell under the source it comes from. Under the 2024 rules a prepared spell belongs to one class and uses that class's ability, so a spell available through two sources appears twice.

| `prepared` | Meaning |
| --- | --- |
| `chosen` | Counts against the number of prepared spells |
| `always` | Always prepared, and does not count |
| `none` | Not prepared, such as an unprepared spell in a spellbook |

Cantrips have level 0 and no `prepared` field.

**What a spell costs.** `costs` on a spell lists **every** way to pay for casting it, spell slots included. A spell from a feat that can be cast once for free, and after that with slots, has both:

```json
[{ "pay": "resource", "resource": "free-detect-magic" }, { "pay": "spell-slot", "minimumSlotLevel": 1 }]
```

- A spell that an item casts with its own charges lists only the charges. That tells a reader that slots cannot be used.
- Give the slot's `minimumSlotLevel`, which is normally the level of the spell.
- `costs` may be left out in two cases: a cantrip that costs nothing, and a leveled spell that is cast only with a slot of its level or higher, of either kind.
- Casting a spell as a Ritual uses no slot and is not listed here. Material components are not listed here either.

The number of slots is in `statistics`. Slots spent are in `state`.

### `resources`

Each limited pool is described once: its maximum, what it counts, and how it comes back. Features and spells point to it by key, and `state` records how much is spent. Item charges are pools too.

Several 2024 features return one use on a Short Rest and all on a Long Rest, so `recovery` is a list:

```json
[{ "on": "short-rest", "amount": 1 }, { "on": "long-rest", "amount": "all" }]
```

Some uses can also be bought back by spending something else. That is a recovery entry with `"on": "payment"` and a `cost`.

`unit` says what the pool holds: uses, points, charges, dice or Hit Points.

### `equipment`

`items` is a single list of everything owned. An item has a reference, a name of its own, or both.

- `carry` is `worn`, `held`, `carried` or `stored`. `stored` means left somewhere else.
- `containedIn` puts an item in a container.
- `base` names the ordinary item under a magic one.
- `attuned` says whether the character is attuned to it.

`currency` counts the five coin types separately.

### `companions`

Familiars, mounts, summoned creatures and other companions.

- `statistics` holds the creature's finished numbers. It is useful for characters whose play depends on the creature, such as a Ranger with an animal companion.
- `document` can point to a full record elsewhere.
- `selected` holds choices made when the creature was gained or summoned, such as a variant or a damage type.
- `slotLevel` is the level of the spell slot that summoned it, when its numbers depend on that.

The creature's current Hit Points, spent Hit Point Dice and conditions are in `state.companions`. An item it carries has `carriedBy`.

### `forms`

Other shapes the character can take, such as Wild Shape forms. Each needs only a reference or a name.

- `statistics` is optional. It holds the finished numbers used while in that shape, with the character's own scores, proficiencies and Armor Class already taken into account. It is not a copy of the creature's own numbers.
- `retained` says what the character keeps while in the shape, such as Hit Points or class features.

`state.activeForm` holds the key of the form in use.

### Creature statistics

Companions and forms use the same `statistics` block. Its numbers have the same shape as the character's own, so each can have a derivation. Every field is optional, including `jumpDistances`, which matter for a form that jumps with its own Strength.

To run a creature's turn, a table usually needs `creatureType`, `size`, `armorClass`, `hitPointMaximum`, `speeds`, `abilities` and `attacks`.

- Use `attacks` for whatever rolls to hit, and for effects that deal damage on a failed save. Anything else that happens goes in the attack's `effects`, in your own words.
- List other traits, actions and reactions by reference in `traits`, and explain them in `content`.
- Give an ability with limited uses a pool in the record's main `resources`, with an origin of kind `creature`. An attack points to the pool through `costs`. For a trait, the pool's own `ref` names the trait.
- A language the creature understands but cannot speak has `"speaks": false`.

An ability that may come back on a die roll has a `roll` in its recovery. This one returns on a 5 or 6:

```json
[{ "on": "turn", "amount": "all", "roll": { "die": "d6", "minimum": 5 } }]
```

## 6. Sections: numbers and play

### `statistics`

The finished numbers for the character with the equipment and attunement they have now, before any temporary effects.

**Always required:** total level, Proficiency Bonus, all six ability scores and modifiers, all six saving throws, all 18 skills, Passive Perception, Hit Point maximum, Armor Class, Initiative, Speed and Hit Point Dice. You may add extra skills from homebrew.

**Included when they apply:** jump distances, senses, resistances and other defenses, spellcasting numbers for each source, slots, attunement limit, carrying capacity, feature numbers and attacks. A character with no spells leaves the spell fields out.

**Skills.** Each has `ability`, `training`, `value` and an optional `derivation`. `ability` is the one normally used for the skill.

**Armor Class.** `armorClass` always describes what is worn and held now.

#### Roll modifiers, save DCs and feature numbers

- `rollModifiers` lists lasting effects that are not a fixed bonus, such as Advantage on certain saving throws. `when` says in plain words when each applies.
- `saveDcs` lists the Difficulty Classes of features that are not spells. `ref` is the feature, `ability` is what the DC is based on, and `saves` is what the target rolls. Two entries in `saves` mean the target chooses. When one feature has several DCs, each gets its own entry with a `name` or a `when`.
- `featureValues` lists numbers and dice that a feature gives and no other field holds.

```json
{
  "saveDcs": [{ "ref": { "id": "5e-2024:action/unarmed-strike" }, "name": "Grapple or Shove", "ability": "strength", "saves": ["strength", "dexterity"], "value": 13 }],
  "featureValues": [
    { "ref": { "id": "5e-2024:feature/rogue/sneak-attack" }, "value": 2, "die": "d6" },
    { "ref": { "id": "5e-2024:feature/barbarian/rage" }, "name": "Rage Damage", "value": 2, "when": "While raging" },
    { "ref": { "id": "5e-2024:feature/monk/martial-arts" }, "value": 1, "die": "d6" }
  ]
}
```

In `featureValues`, `value` is the number of dice when there is a `die`, so the first entry above is 2d6. `unit` says what is measured when the name does not make it clear.

Do not repeat a number that has a home elsewhere. For example, the size of a Bardic Inspiration die is the `die` of its pool in `resources`.

#### Jump distances

`jumpDistances` holds the `running` and `standing` distances of a `longJump` and a `highJump`, in feet. `runUp` is how many feet the character must move immediately before a jump to use the running distances.

```json
{
  "longJump": { "running": { "value": 15 }, "standing": { "value": 7 } },
  "highJump": { "running": { "value": 5 }, "standing": { "value": 2 } },
  "runUp": { "value": 10 }
}
```

- The numbers already include any lasting feature that changes them, such as one that uses Dexterity in place of Strength or shortens the run-up. The derivation should show that feature.
- They say what the character is capable of, not what a particular turn allows. The movement left, the room for a run-up, obstacles and the landing depend on the situation.
- `highJump` is the height of the leap. It does not include how far the character can reach above their head.
- A temporary change, such as from a spell, goes in `state.effective`.

#### Attacks

`attacks` is one list of the attacks the character normally uses. It is not split into sets of equipment. The recommended practice:

- Give each way of attacking its own entry. A dagger used in melee and a dagger thrown are two entries: the first has a `reach`, the second a `range`.
- Set `type`, such as `melee-weapon` or `ranged-spell`. For a weapon it is the category the weapon belongs to, however it is used.
- Set `mode` to `melee` or `ranged` for weapons, Unarmed Strikes and creature attacks. It says how this attack is made. `melee-spell` and `ranged-spell` already say it.
- Set `ready` to true when the attack works with what is held now, and to false when the character must first draw or change something.
- List weapon `properties` by reference, and the `mastery` only when the character can use it.
- When a damage part lists several damage types, one of them is chosen.

`type` and `mode` are separate because some rules ask about the weapon and others ask about the attack:

| Attack | `type` | `mode` |
| --- | --- | --- |
| Greatsword | `melee-weapon` | `melee` |
| Javelin or handaxe, thrown | `melee-weapon` | `ranged` |
| Dart, thrown | `ranged-weapon` | `ranged` |
| Longbow | `ranged-weapon` | `ranged` |

For example, the Archery feat needs a Ranged weapon, so it helps the dart and not the thrown javelin. A rule about ranged attacks applies to both.

An attack may have an attack bonus, a saving throw, or both. `effects` lists what else happens on a hit or a failed save, in the writer's own words.

### `adjustments`

Permanent exceptions to the normal rules, such as a GM award. Each has a target and a reason. The target is a finished number in `statistics`, a finished number in the statistics of a companion or form, or the maximum of a pool.

Adjustments are **already included** in `statistics`, so a reader must not add them again. Only an app that recalculates everything from the start applies them itself. If the number has a derivation, it should show the same step.

### `state`

Everything that changes during play. If a record has no `state`, the character's current condition is unknown. Do not read it as "at full health".

- **Hit Points** store what is left. **Slots, dice and pools** store what is **spent**, so a level-up that raises a maximum needs no change here.
- `hitPoints.maximumReduction` is a temporary lowering of the maximum.
- `exhaustion` is the level, from 0 to 6 under the 2024 rules. Homebrew may go higher. The other conditions are in `conditions`.
- `spellSlots.created` counts extra slots made by a feature, such as a Sorcerer's, that have not been spent.
- `activeEffects` lists temporary effects that are not conditions, such as Rage or a spell on the character, with any change to rolls.
- A pool in `resources` can hold `rolls`: dice that were rolled earlier and kept for later use.
- `companions` holds the current Hit Points, conditions and effects of each companion.
- `recordedAt` and `note` say which moment the state describes.

**Temporary numbers.** `effective` lists current values that differ from `statistics`, such as Speed under Exhaustion. During play, use the value in `effective` and not the one in `statistics`. It can point to the same numbers as an adjustment, once each. It may also give a Speed or a sense that the character normally lacks, such as `/statistics/speeds/fly/value` while a spell lasts.

State never changes `statistics`. A lasting change, such as a new item or level, does.

### `content`

Details of the options in the record, listed by content id. This lets a reader explain a feature it has never heard of. An entry may describe homebrew or published content, and needs only a name.

| Field | Holds |
| --- | --- |
| `summary` | What it does, in the writer's own words |
| `mechanics` | How it works, split into fields that software can use |
| `citation` | Where the full rule is printed: `book` and `heading`, and optionally `chapter`, `entry`, `page` and `endPage` |
| `description` | Full text, which must come with `rights` |
| `rights` | Whether that text may be passed on: `original`, `open-license` or `personal` |
| `authors` | Who made it, when the source does not already say |
| `basedOn` | The content it is a variant of |
| `data` | Any further detail, in a layout of the writer's choosing |

You should include an entry with a `summary` or `mechanics` for every homebrew option, and for any other option that readers are unlikely to know.

```json
{
  "tidebound:feature/bellwarden/undertow-form": {
    "name": "Undertow Form",
    "summary": "Become a body of dark water.",
    "mechanics": { "activations": [{ "type": "bonus-action" }], "duration": { "unit": "minute", "amount": 1 } }
  }
}
```

**Citations.** `book` is `srd-5.2.1`, `phb-2024`, `dmg-2024`, `mm-2024`, `basic-rules-2024`, or a code of your own such as `tidebound:harbor-guide`. The fields mean the same as in [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024), so a citation can be copied from one to the other. Leave out a page number that nobody has looked up.

**Mechanics.** Every field in `mechanics` is optional. Which ones to fill in depends on what the entry is:

| Entry | Recommended fields |
| --- | --- |
| Spell | `spellLevel`, `school`, `activations`, `range`, `components`, `duration`, `requiresConcentration`, `ritual`, then `save`, `damage` or `healing` |
| Something you activate | `activations`, `range` or `area`, `duration`, `save`, `effects` |
| Something always on | `rollModifiers`, `effects`, `requirements` |
| Something that adds to a hit | `activations` with its `trigger`, `oncePer`, `damage`, `effects` |

`effects` is a list of short sentences in the writer's own words, for whatever the other fields cannot say. An app that explains rulings should show those sentences as they are, and use the other fields to decide which rules apply.

**What does not go here.** What granted an option is in the `origin` of the feat, feature, option or item. What a use costs is in `costs` on the feature, option or spell, because it depends on the character.

### `extensions`

Extra data that belongs to one app. It goes under a web domain the app controls, written backwards, such as `com.example.sheet`. Extensions are allowed on every object except content references and simple lists of numbers such as ability scores and slots.

An extension must not change the meaning of a standard field, and a record must make sense without it. An app that saves a record must keep extensions it does not understand, or tell the user what was lost.

## 7. Versions

Version numbers follow [Semantic Versioning](https://semver.org). They have three parts: major, minor and patch.

**Version 0.1.0 is a preview, and its schema can still change.** The [changelog](CHANGELOG.md) lists what has changed. Once a version is final, neither it nor the web address of its schema ever changes.

| Change | From 1.0.0 onward | Before 1.0.0 |
| --- | --- | --- |
| Patch, such as 0.1.0 to 0.1.1 | Corrections only | Corrections only |
| Minor, such as 0.1.0 to 0.2.0 | New optional fields only | Older records may need edits, which the changelog explains |
| Major, such as 1.0.0 to 2.0.0 | Older records may need edits, which the changelog explains | |

New words in the recommended lists in sections 3 to 6 never make an existing record invalid.

Each schema accepts only its own exact `schemaVersion`, so an app that checks records must use the schema that matches the version in the record. An app may still open a newer record with the same major version. It should ignore fields it does not know, and keep them when saving.

## 8. Checking a record

There are three separate questions to ask about a record. This specification covers the first two.

1. **Structure.** Does the record pass the JSON Schema?
2. **Consistency.** Does it follow the rules below, which a schema cannot check?
3. **Legality.** Could this character be built under the game rules? This is not covered, on purpose. A record is never rejected for breaking a game rule.

Checking is the writer's job. **A reader does not need to check anything or know the rules.** It may trust `statistics` as written.

To check a record, run `python scripts/validate.py record.json`. It checks the structure and the rules below, and prints any warnings.

### Rules

A consistent record meets all of these:

1. It is valid JSON. No object repeats a field name, and there are no values such as `NaN`.
2. Every `key` is used once, and every field that holds a key matches one in the right section.
3. The source of every content id is in `sources`.
4. The steps of every derivation give its `value`. The first step, and only the first, is `start`.
5. Every `input` leads to a number equal to the one in its step. No number depends on itself, directly or through others.
6. Every `target` in `adjustments` and `state.effective` is a finished number, as described in section 6, and its new value is of the same type.
7. `statistics.characterLevel` equals the sum of class levels and the number of Hit Point Dice. No class is listed twice.
8. If `history` is present, it matches the class levels.
9. Each ability modifier is the score minus 10, then halved and rounded down, unless an adjustment changes it.
10. If `abilities` is present, the base score and permanent changes give the final score, after any adjustment. When the score has a derivation, it starts at the base score and reaches the result of the changes before any other step.
11. `statistics.spellcasting` has exactly one entry for each spellcasting source.
12. No container is inside itself.
13. `maximumAmount` is not below `amount`.
14. In `state`, no pool, companion or `effective` target is listed twice.
15. In a `citation`, `endPage` is higher than `page`.

### Warnings

Some differences are usually mistakes but can be right for a homebrew or unusual character. An app that checks records should report them, and must not reject the record for them:

- A skill's `training` differs from the highest rank granted in `proficiencies`. `half` with no grant is normal.
- A skill or saving throw bonus differs from the modifier plus the proficiency, and has no derivation or adjustment.
- A step in the derivation of an ability score goes beyond the permanent changes and names no `source`.
- Current Hit Points, or spent dice, slots or pools, are above the maximum in force now. A maximum in `state.effective` counts.
- A weapon attack has a `range` and no `mode`, so it is unclear whether it is a melee or a ranged attack.
- Exhaustion is above 6, a count of Death Saving Throws is above 3, or the character is both dead and stable.

## 9. Apps that need more, such as teaching tools

An app may ask for more than this specification does. A teaching app might accept only records that also have `abilities`, `progression.history`, and a `derivation` with an `explanation` on every number. That is the app's own rule. A record without them is still valid.

With those three present, any number can be traced back to a decision. In the [level 5 example](examples/wizard-4-rogue-1.json), Arcana +10 leads to Expertise from Scholar and to Intelligence 18. The 18 leads to the base score of 15, the Sage background and Ability Score Improvement.

## 10. What may be published

This section describes how the files here were made and what to consider when sharing your own. It is not legal advice.

**What is published here.** The specification, schema, examples and tests contain names, ids and numbers of game options, and homebrew written for the examples. They contain no rules text. Every published game option they name is in SRD 5.2.1 (the System Reference Document), which is available under the CC-BY-4.0 license and is credited in [`NOTICE.md`](NOTICE.md). Everything else is under the [MIT License](LICENSE).

**Options outside the SRD.** Most subclasses, feats and backgrounds are in books that are not openly licensed. A record can still use them. It names the option, gives the source, and holds the player's choices and the resulting numbers:

```json
{ "id": "5e-2024:subclass/fighter/example-subclass", "name": "Example Subclass" }
```

An id does not show whether an option is in the SRD. Ids for the core rules all start with `5e-2024`, including options from books that are not openly licensed. Before you share rules text, check the SRD itself.

**What you may add to your own records.** A private record may hold more, in `content`. A `summary` and `effects` must be in the writer's own words. Copied text belongs only in `description`, with its `rights`:

| `rights` | What it means |
| --- | --- |
| `original` | The author of the entry wrote it. It may be shared with the record |
| `open-license` | Its license allows sharing. Include any `attribution` the license needs |
| `personal` | It is for that user alone. An app must remove it before it publishes or shares the record, and should say that it did |

The rest of the record still works after the text is removed.

**Names and trademarks.** The format does not use the game's trademarks in its name, and apps should not suggest that the game's publisher endorses them. The SRD permits the phrases "compatible with fifth edition" and "5E compatible".
