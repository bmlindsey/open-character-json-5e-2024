# Open Character JSON Specification for 5e (2024)

Version 0.1.0, working draft, 24 December 2026

Open Character JSON is a file format for one fifth-edition player character under the 2024 rules. A record holds three things: the choices that made the character, the finished numbers, and, where the writer supplies it, an explanation of how each number was reached. A simple reader can show the numbers without knowing the rules. A teaching tool can show the reasoning.

The format belongs to no application, and it can describe any 2024 character: any class, subclass, species, feat, spell or item, from any book or from homebrew. This project publishes names and identifiers only, never rules text. Section 10 explains what is safe to publish and what may go in a private record.

- Structure is defined by [`schemas/0.1.0/character.schema.json`](schemas/0.1.0/character.schema.json) (JSON Schema Draft 2020-12), where every field has a description.
- Meaning is defined by this document. If the two conflict, that is a defect in one of them.
- Complete records are in [`examples/`](https://github.com/bmlindsey/open-character-json-5e-2024/tree/main/examples).

**Must**, **should** and **may** mark requirements, recommendations and permissions. Bastions are not covered.

**The lists in this document are recommendations, not limits.** Anyone may use their own books, kinds, words and data. Using the recommended names makes a record easier for other applications to read, and nothing more. Section 3 says how to add your own, and names the few things that are fixed.

## 1. A record at a glance

| Section | Required | What it holds |
| --- | --- | --- |
| `$schema` | | Location of the schema, for editors |
| `format`, `schemaVersion`, `ruleset` | yes | What kind of file this is |
| `id` | yes | Stable identifier of the character |
| `meta` | | Dates, revision counter, writing application |
| `sources` | yes | Every rules source the record refers to |
| `identity` | yes | Name, looks, personality, story |
| `species` | yes | Species and size |
| `background` | yes | Background |
| `progression` | yes | Classes, levels, subclasses, experience, level history |
| `abilities` | | Base scores and each permanent change |
| `proficiencies` | yes | Saves, skills, tools, weapons, armor, languages |
| `feats` | yes | Every feat |
| `features` | yes | Class, subclass and species features |
| `options` | | Picks made within features |
| `weaponMasteries` | | Weapons whose mastery property is usable |
| `spellcasting` | | Ways of casting, and the spells in each |
| `resources` | | Limited uses, points and charges |
| `equipment` | | Items and coins |
| `companions` | | Familiars, mounts and other linked creatures |
| `forms` | | Other shapes the character can take |
| `statistics` | yes | The finished numbers |
| `adjustments` | | Permanent exceptions to the normal rules |
| `state` | | What changes during play |
| `content` | | Details of options, so a reader needs no rules data |
| `extensions` | | Application data |

## 2. Chosen, granted, calculated, current

Each value in a record is one of four kinds.

| Kind | Examples | Where |
| --- | --- | --- |
| **Chosen** by the player | class, feat, skill picks, prepared spells | origin, progression, `feats`, `options`, `spellcasting` |
| **Granted** by a rule with no choice | saving throw proficiencies, always-prepared spells | the same sections, marked by `origin` |
| **Calculated** from the others | Armor Class, save DC, skill bonuses | `statistics` |
| **Current** during play | Hit Points left, slots spent | `state` |

**Choices and grants are both stored.** Grants could be worked out from the class and level, but only by software that has the rules content. Storing them keeps a homebrew class readable everywhere. The cost is some repetition.

**Each choice is recorded once.** A chosen skill is in `proficiencies`, not also in `options`. A Fighting Style feat is in `feats`. `options` is only for picks that have no other home.

**Calculated values are required.** They are what the writer reports, and a reader may show them as they are. The writer must update them, and any explanations, whenever something they depend on changes. A reader that finds a mismatch should report it and must not silently correct it. To depart from the normal rules on purpose, a writer uses `adjustments`, so an odd number always has a reason beside it.

**Absent means "not recorded".** It never means zero, false or none. An empty list means "none". The schema has no default values.

## 3. Common building blocks

### Content references

A spell, feat, class or item is named by a reference:

```json
{ "id": "srd-5.2:spell/fire-bolt", "name": "Fire Bolt" }
```

The `id` has the form `source:kind/slug`. More segments may follow, as in `srd-5.2:feature/fighter/second-wind`.

- `source` must be a key in the record's `sources`.
- `kind` says what sort of thing it is, so that the Shield spell and a shield on your arm have different ids. The recommended kinds are below.
- `slug` is the English name in lowercase, with apostrophes and commas removed and other gaps turned into single hyphens. "Naming the same thing the same way" below has the details.
- `name` should be included. It may be in any language. The `id` decides identity.

The source prefix `srd-5.2` is reserved for the System Reference Document 5.2 family, including 5.2.1. Skill ids always use it, for example `srd-5.2:skill/stealth`.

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
| `area-of-effect`, `attitude`, `hazard`, `ability`, `sense`, `rule` | Other rules terms. A record rarely needs them, but [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) uses them |

`option` covers Metamagic, Eldritch Invocations, maneuvers, lineages, ancestries and any similar list, so a new kind of list never needs a new kind of id. Any other lowercase word is also valid.

### Recommended source prefixes

Two applications can match the same option only if they use the same prefix. These are recommended for the SRD and the three core rulebooks. The table holds titles only. Every other source is up to the user, and any other prefix is equally valid.

| Prefix | Source |
| --- | --- |
| `srd-5.2` | System Reference Document 5.2 family |
| `phb-2024` | Player's Handbook (2024) |
| `dmg-2024` | Dungeon Master's Guide (2024) |
| `mm-2024` | Monster Manual (2024 rules, published 2025) |

- **The SRD comes first.** An option that is in the SRD when it first gets an id should use `srd-5.2`, even when the user owns the handbook. Otherwise the same spell would have two ids.
- **Then the first 2024-rules book.** An option printed in several books should use the earliest one.
- **Any other book** can use any prefix. Its title as a slug is an easy choice.
- **Homebrew** can use any prefix that is not in this table. A distinctive one, such as the name of the setting or a domain you control (`com.example.tides`), is less likely to clash with someone else's.

### Naming the same thing the same way

Two records can be compared only when they give the same option the same id. This is advice for writers, and a record that does not follow it is still valid.

| Instead of | Use | Why |
| --- | --- | --- |
| `srd-5.2:spell/light-spell` | `srd-5.2:spell/light` | The slug is the whole name and nothing else. The kind already says that it is a spell |
| `srd-5.2:feat/magic-initiate-wizard` | `srd-5.2:feat/magic-initiate` | A choice made within an option is recorded as a choice, not in the id |
| `srd-5.2:feature/second-wind` | `srd-5.2:feature/fighter/second-wind` | The class keeps features with the same name apart |
| `srd-5.2:feat/example-feat`, for a feat that is not in the SRD | `phb-2024:feat/example-feat` | `srd-5.2` is only for what the SRD contains |

**The name.**

- Use the name as the source prints it, in the singular or plural it uses there. Leave out notes about the character, such as a quantity, a level, or how it was gained.
- Replace accented letters with plain ones, and write `&` as `and` and a `+` before a number as `plus`.
- When the SRD has the option under a different name from the handbook, use the SRD's name in the id. `name` may show the other one.

**The segments in the middle.** They say what an option belongs to:

| What it is | Form |
| --- | --- |
| Subclass | `subclass/<class>/<subclass>` |
| Class feature | `feature/<class>/<feature>` |
| Subclass feature | `feature/<class>/<subclass>/<feature>` |
| Species or creature trait | `trait/<species or creature>/<trait>` |
| Pick from a feature's list | `option/<list>/<pick>` |

Spells, feats, items and the other kinds need none. A feature gained again or improved at a later level keeps its one id. The new numbers are in `statistics` and `resources`.

**One id however it was gained.** The Light spell has the same id from a class, a feat or an item. Its `source` or `origin` tells them apart. The class list picked for Magic Initiate goes in the `list` of its entry in `spellcasting.sources`, and a feat taken twice has two entries with different keys.

**Before using `srd-5.2`, look the option up in the SRD.** It leaves out many handbook options, including most subclasses, backgrounds and feats. A feature or trait takes the prefix of the book it is printed in, so a handbook subclass of an SRD class is `phb-2024:subclass/fighter/example-subclass`.

**An id does not change.** Once an option has a correct id, it keeps it. If a later SRD adds an option that was first in the handbook, the id still starts with `phb-2024`. Only an id that was wrong from the start is corrected. [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) follows the same rule and lists the ids it has corrected.

**Reprints and changes.** A reprint or an erratum keeps the id, and the source's `version` can say which printing was used. A new version that works differently, or your own variant, gets an id under its own source, and `basedOn` in `content` can name the original.

**The id is not a citation.** It says what the option is. The book and page where you read it go in `citation` in `content`, even when that is not the source in the id.

### Your own words

Many fields hold a word from a recommended list, such as `carry: "worn"` or `recovery.on: "long-rest"`. Any of them also accepts a word of your own, written as `prefix:word`:

```json
{ "on": "tidebound:high-tide", "amount": "all", "note": "Once per tide, while standing in the sea" }
```

The prefix is what tells a deliberate addition from a spelling mistake. A reader that does not know the word should show it, with any note beside it. Extra ability scores, movement modes, senses and coins work the same way: add a `prefix:word` member next to the standard ones.

There is no upper limit on levels, ability scores, spell levels or die sizes.

**What is fixed.** The names of the format's own fields, the arithmetic steps in a derivation, the three `prepared` values and the three `rights` values. Readers depend on these to understand a record correctly. The six standard abilities and 18 standard skills must be present, and more may be added. Anything that fits nowhere else can go in `extensions`, which is allowed on almost every object.

### Costs

`costs` lists the ways to pay for using a feature, option, spell or attack. Each entry is a separate choice.

```json
[{ "pay": "resource", "resource": "channel-divinity", "amount": 1 }, { "pay": "spell-slot", "minimumSlotLevel": 2 }]
```

`pay` is `resource`, `spell-slot`, `pact-slot`, `hit-die`, `item`, `free` or `other`. When the amount can vary, `amount` is the smallest and `maximumAmount` the largest.

| `pay` | Also needs | May have |
| --- | --- | --- |
| `resource` | `resource`, the key of the pool | `amount`, `maximumAmount` |
| `item` | `item`, the key of the item used up | `amount`, `maximumAmount` |
| `spell-slot`, `pact-slot` | | `minimumSlotLevel` (absent means any level), `amount`, `maximumAmount` |
| `hit-die` | | `amount`, `maximumAmount` |
| `free` | | nothing to count |

Every kind may have a `note`. `other`, and words of your own, may use any of the fields. When two things are paid at the same time, the second goes in `also`:

```json
[{ "pay": "spell-slot", "minimumSlotLevel": 1, "also": [{ "pay": "resource", "resource": "sorcery-points", "amount": 2 }] }]
```

Section 5 says how this works for spells, under `spellcasting`.

### Origins

An `origin` says what granted an entry:

```json
{ "kind": "feat", "id": "srd-5.2:feat/magic-initiate", "characterLevel": 1, "entry": "magic-initiate" }
```

`characterLevel` is the total level at which it was gained. `entry` points to the `key` of one feat, option, feature, item, companion or form in this record. It is needed when the same feat was taken twice.

The standard kinds are `class`, `subclass`, `species`, `background`, `feat`, `feature`, `spell`, `item`, `creature`, `creation` (a general rule of character creation) and `other` (such as a GM award). `spell` is for what a spell brought, such as a familiar:

```json
{ "kind": "spell", "id": "srd-5.2:spell/find-familiar" }
```

### Keys

A `key` is a name that is local to the record and unique within it. Fields that hold a key: `entry`, `containedIn`, `item`, `resource` (also inside a cost), `form`, `companion`, `carriedBy`, and `source` inside `spellcasting` and `state.concentration`.

### Statistics and derivations

A calculated number is an object with a `value` and an optional `derivation`:

```json
{
  "value": 17,
  "derivation": {
    "steps": [
      { "label": "Chain Mail", "operation": "start", "value": 16, "source": { "id": "srd-5.2:armor/chain-mail", "name": "Chain Mail" } },
      { "label": "Defense", "operation": "add", "value": 1, "source": { "id": "srd-5.2:feat/defense", "name": "Defense" } }
    ],
    "alternatives": [
      { "label": "Unarmored", "value": 11, "explanation": "10 plus the Dexterity modifier. Not used because the character wears armor." }
    ],
    "explanation": "Heavy armor sets a fixed Armor Class, so the Dexterity modifier is not used. The Defense feat adds 1 while armor is worn."
  }
}
```

Every number in `statistics` that a rule works out has this shape, and so does the maximum of a pool. Skills, `saveDcs` and `featureValues` hold `value` and `derivation` beside their other fields. Plain numbers are used only for facts and counts: the total level, Hit Point Dice, Challenge Rating, dice such as `2d6`, the reach and range of an attack, quantities, and everything in `state`.

Steps are applied from first to last. The first must be `start`, and the final result must equal `value` exactly.

| Operation | Effect on the running value |
| --- | --- |
| `start` | Begin with this number |
| `add`, `subtract`, `multiply`, `divide` | Ordinary arithmetic, with no rounding of its own. Dividing by 0 is not allowed |
| `at-least` | Raise it to this number if it is lower |
| `at-most` | Lower it to this number if it is higher |
| `set` | Replace it |

`round` applies after the step it is on. `down` goes to the next lower whole number and `up` to the next higher one, so -0.5 rounds down to -1. Units do not change between steps: a distance in feet stays in feet.

`input` is a [JSON Pointer](https://www.rfc-editor.org/rfc/rfc6901) to the place in the record where the number is stored, and the two must match. It must lead to a number, outside any derivation, that does not itself depend on the value being explained. Positions in a list are written `0`, `1`, `2` and so on. A writer that reorders a list must update the pointers into it. `alternatives` lists methods that were available but not used.

A derivation describes a calculation that has already been done. It is never a formula to run. Steps that add up show that the arithmetic is right, not that the right rule was used. `label` and `explanation` are the writer's own words, not quoted rules text.

## 4. Sections: who and what

### `$schema`, `format`, `schemaVersion`, `ruleset`

`format` is always `open-character-json`. `schemaVersion` is the exact version of this specification, currently `0.1.0`. `ruleset` is always `5e-2024`. The ruleset names the game rules and the version names the file format, and they change separately. `$schema` is optional and only helps editors.

### `id`

A UUID created with the character. It must stay the same through edits, level-ups and moves between applications. A deliberate copy should get a new one.

### `meta`

Facts about the file, not the character: `createdAt`, `modifiedAt`, a `revision` counter raised on each save, and the `generator` that wrote it.

### `sources`

One entry per source prefix used anywhere in the record, with a name, the rules edition it was written for, and optionally a version, address, authors, publisher and license.

```json
{
  "srd-5.2": { "name": "System Reference Document 5.2.1", "version": "5.2.1", "ruleset": "5e-2024", "license": "CC-BY-4.0" },
  "lanternworks": { "name": "Lanternworks", "version": "1.0.0", "ruleset": "5e-2024", "homebrew": true }
}
```

**The rules edition is always clear for each option.** Every id names its source, and every source must state its `ruleset`. A 2024 class with an older subclass and a homebrew feat therefore uses three sources, and each part shows its own edition. Older books are marked `"ruleset": "5e-2014"`. Homebrew states the edition it was written for.

### `identity`

Name, player, pronouns, alignment, faith, appearance, personality, backstory and notes. Only the name is required. Nothing here affects a calculation.

### `species`

The species, the character's `size` and its `creatureType`. Creature type matters at the table because some spells work only on Humanoids, and some species are not Humanoids. Size is stored because some species, such as Human and Tiefling, let the player choose it. A lineage, legacy or ancestry goes in `options`, and the traits go in `features`.

### `background`

Only the reference. What the background gives is recorded where it belongs, with an origin of kind `background`: ability increases in `abilities`, its feat in `feats`, its skills and tool in `proficiencies`. A custom background works the same way as a published one.

### `progression`

`classes` has one entry per class, with its level and, once chosen, its subclass. Total level is the sum.

`history` is optional. It has one entry per character level in the order gained, with the class and the Hit Point result of that level. It matters in two cases:

- The first class decides the full starting proficiencies and the maximum Hit Points at level 1. Later classes give a reduced set.
- A rolled Hit Point result cannot be worked out again.

In `history`, `hitPoints.value` is the die result alone. The Constitution modifier is left out because a later change to it applies to every level.

`method` is `xp` or `milestone`.

### `abilities`

Where the scores came from: how they were generated, the `base` scores, and in `changes` each permanent change in the order it happened. Under the 2024 rules the first changes come from the background, not the species.

```json
[
  { "ability": "strength", "operation": "add", "value": 2, "maximum": 20, "origin": { "kind": "background", "id": "srd-5.2:background/soldier" } },
  { "ability": "charisma", "operation": "subtract", "value": 1, "minimum": 1, "origin": { "kind": "other", "note": "A bargain with a hag" } }
]
```

- `add` raises the score. `maximum` is the limit of that one increase, and it varies: 20 for backgrounds and Ability Score Improvement, 30 for Epic Boon feats, 25 for the level 20 Barbarian and Monk features. An increase never lowers a score that is already above its maximum.
- `subtract` lowers the score for good. `minimum` is its limit. A temporary lowering goes in `state.abilityReductions`.
- `set` replaces the score.
- `maximum` or `minimum` is left out only when there is no limit.

The section is optional, but it is all or nothing: a record that has it must list every permanent change.

**Scores set by an item.** A score that depends on wearing something, such as an Amulet of Health, is not a permanent change. The derivation of the score starts at the base score, applies the permanent changes, and then shows the item as a further step with its `source`. An award from the GM is an entry in `adjustments`.

## 5. Sections: what the character can do

### `proficiencies`

Six lists: `savingThrows`, `skills`, `tools`, `weapons`, `armor` and `languages`. There is one entry per grant. A Rogue with Stealth from the class and Expertise in it has two entries, and the higher `rank` applies. This keeps the reason for each one.

Weapons and armor may name a group, such as `srd-5.2:weapon-group/martial`, or a single item. `armor` covers what the 2024 rules call armor training.

### `feats`

Every feat, whatever it came from: Origin, General, Fighting Style and Epic Boon. Ability Score Improvement is a feat in the 2024 rules, so it is listed here, and the increases it gives are in `abilities` with an `entry` pointing back. Each feat has a `key` because some can be taken more than once.

### `features`

The class, subclass and species features the character has now, by reference. Feats and options are not repeated here. `summary` is for the writer's own short description. `costs` says what using the feature spends.

### `options`

Picks within a feature that have no section of their own: a species lineage, Divine Order, Metamagic, Eldritch Invocations, known Wild Shape forms and so on. `feature` is what offered the choice, and `selected` is what was picked. A pick can lead to another, linked through `key` and `entry`:

```json
[
  { "key": "agonizing-blast", "feature": { "id": "srd-5.2:feature/warlock/eldritch-invocations" }, "selected": [{ "id": "srd-5.2:option/eldritch-invocations/agonizing-blast" }], "origin": { "kind": "feature", "id": "srd-5.2:feature/warlock/eldritch-invocations", "characterLevel": 3 } },
  { "feature": { "id": "srd-5.2:option/eldritch-invocations/agonizing-blast" }, "selected": [{ "id": "srd-5.2:spell/eldritch-blast" }], "origin": { "kind": "feature", "entry": "agonizing-blast" } }
]
```

When nothing suitable has an id, a selection may be a plain `value`. Many 2024 picks can be changed after a rest, and `changes` says when.

A choice can be blank on purpose. The entry then has `unselected` in place of `selected`, with a `reason`: `chosen-on-use` for a pick made each time the feature is used, `not-yet-chosen`, `declined` or `unknown`. A reader can then tell a deliberate blank from missing data.

### `weaponMasteries`

The kinds of weapon whose mastery property the character can use now. This is the player's choice, separate from the property itself, which belongs to the weapon. The usable property is shown on each attack in `statistics.attacks`.

### `spellcasting`

`sources` lists each separate way of casting, with its ability. There is one per spellcasting class, and one for each species, feat or item that grants spells.

- `spellcasting`: the class feature that shares slots between classes.
- `pact-magic`: the Warlock's separate slots.
- `granted`: spells from elsewhere that bring no slots.

`spells` lists every spell under the source it comes from. Under the 2024 rules a prepared spell belongs to one class and uses that class's ability, so a spell available through two sources appears twice.

`prepared` is `chosen` for spells that count against the limit, `always` for those that do not, and `none` for the rest, such as unprepared spells in a spellbook. Cantrips have level 0 and no `prepared` field. A source may leave out `ability`, since some items cast spells without using the character's own.

`costs` on a spell lists **every** way to pay for casting it, spell slots included. A spell from a feat that can be cast once for free, and after that with slots, has both:

```json
[{ "pay": "resource", "resource": "free-detect-magic" }, { "pay": "spell-slot", "minimumSlotLevel": 1 }]
```

- A spell that an item casts with its own charges lists only the charges. That tells a reader that slots cannot be used.
- Give the slot's `minimumSlotLevel`, which is normally the level of the spell.
- `costs` may be left out when there is nothing special to say: a leveled spell that is cast only with a slot of its level or higher, of either kind, or a cantrip that costs nothing.
- Casting a spell as a Ritual uses no slot, and is not listed here. Neither are material components.

Numbers of slots are in `statistics`. Slots spent are in `state`.

### `resources`

Each limited pool is defined once: maximum, unit, and how it comes back. Features and spells point to it by key, and `state` records how much is spent. Item charges are pools too.

Several 2024 features return one use on a Short Rest and all on a Long Rest, so `recovery` is a list:

```json
[{ "on": "short-rest", "amount": 1 }, { "on": "long-rest", "amount": "all" }]
```

Some uses can also be bought back by spending something else. That is a recovery entry with `"on": "payment"` and a `cost`. `unit` says what the pool holds: uses, points, charges, dice or Hit Points.

### `equipment`

`items` is a flat list. An item has a reference, a name of its own, or both. `carry` is `worn`, `held`, `carried` or `stored`, where `stored` means left somewhere else. `containedIn` puts an item in a container. `base` names the ordinary item under a magic one. `attuned` marks attunement.

`currency` counts the five coin types separately.

### `companions`

Familiars, mounts, summoned creatures and other companions, by name and reference. `statistics` holds the creature's finished numbers, for characters whose play depends on it, such as a Ranger with an animal companion. `document` can point to a full record elsewhere.

`selected` holds picks made when the creature was gained or summoned, such as a variant or a damage type. `slotLevel` is the level of the spell slot that summoned it, when its numbers depend on that. Its Hit Points now, spent Hit Point Dice and conditions are in `state.companions`. An item it carries has `carriedBy`.

### `forms`

Other shapes the character can take, such as Wild Shape forms, with the numbers used while in that shape. `state.activeForm` holds the key of the form in use. `retained` says what the character keeps while in it, such as Hit Points or class features. A reference or a name is enough. `statistics` is optional, for forms and for companions, and when it is present the numbers are the finished ones, after the character's own scores, proficiencies and Armor Class have been taken into account. They are not a copy of the creature's own numbers.

### Creature statistics

Companions and forms use the same `statistics` block, and its numbers have the same shape as the character's own, so each can have a derivation. Every field is optional, including `jumpDistances`, which matter for a form that jumps with its own Strength. The recommended minimum is what a table needs to run a turn: `creatureType`, `size`, `armorClass`, `hitPointMaximum`, `speeds`, `abilities` and `attacks`.

- Use `attacks` for whatever rolls to hit, and for effects that deal damage on a failed save. What else happens goes in the attack's `effects`, in your own words.
- Other traits, actions and reactions are listed by reference in `traits` and explained in `content`.
- An ability with limited uses gets a pool in the top-level `resources`, with an origin of kind `creature`. An attack points to the pool through `costs`. For a trait, the pool's own `ref` names the trait. An ability that may come back on a die roll has a `roll` in its recovery:

```json
[{ "on": "turn", "amount": "all", "roll": { "die": "d6", "minimum": 5 } }]
```

- A language the creature understands but cannot speak has `"speaks": false`.

## 6. Sections: numbers and play

### `statistics`

The finished numbers for the character as equipped and attuned now, before anything temporary. Always required: total level, Proficiency Bonus, all six scores and modifiers, all six saves, all 18 skills, Passive Perception, Hit Point maximum, Armor Class, Initiative, Speed and Hit Point Dice. Extra skills from homebrew may be added.

The rest appear when they apply: jump distances, senses, resistances and other defenses, spellcasting numbers for each source, slots, attunement limit, carrying capacity, feature numbers and attacks. A character with no spells leaves the spell fields out. Three of these matter most for judging a situation at the table:

- `rollModifiers` lists lasting effects that are not a fixed bonus, such as Advantage on certain saving throws. `when` says in plain words when each applies.
- `saveDcs` lists the Difficulty Classes of features that are not spells. `ref` is the feature, `ability` is what the DC is based on, and `saves` is what the target rolls. Two entries in `saves` mean the target chooses. When one feature has several DCs, each gets its own entry with a `name` or a `when`.
- `featureValues` lists numbers and dice that a feature gives and no other field holds.

```json
{
  "saveDcs": [{ "ref": { "id": "srd-5.2:action/unarmed-strike" }, "name": "Grapple or Shove", "ability": "strength", "saves": ["strength", "dexterity"], "value": 13 }],
  "featureValues": [
    { "ref": { "id": "srd-5.2:feature/rogue/sneak-attack" }, "value": 2, "die": "d6" },
    { "ref": { "id": "srd-5.2:feature/barbarian/rage" }, "name": "Rage Damage", "value": 2, "when": "While raging" },
    { "ref": { "id": "srd-5.2:feature/monk/martial-arts" }, "value": 1, "die": "d6" }
  ]
}
```

In `featureValues`, `value` is the number of dice when there is a `die`, so the first entry is 2d6. `unit` says what is measured when the name does not make it clear. A number that has a home elsewhere stays there and is not repeated: the die of a limited pool, such as Bardic Inspiration, is the `die` of that pool in `resources`.

`jumpDistances` holds the `running` and `standing` distances of a `longJump` and a `highJump`, in feet. `runUp` is how many feet the character must move immediately before a jump to use the running distances.

```json
{
  "longJump": { "running": { "value": 15 }, "standing": { "value": 7 } },
  "highJump": { "running": { "value": 5 }, "standing": { "value": 2 } },
  "runUp": { "value": 10 }
}
```

- The numbers are finished ones. A lasting feature that changes them, such as one that uses Dexterity in place of Strength or shortens the run-up, is already included and should appear in the derivation.
- They say what the character is capable of, not what a particular turn allows. The movement left, the room for a run-up, obstacles and the landing belong to the situation.
- `highJump` is the height of the leap. It does not include how far the character can reach above their head.
- A temporary change, such as from a spell, goes in `state.effective`.

`attacks` is one flat list of the attacks the character normally uses. It is not split into saved equipment sets. The recommended practice:

- Give each way of attacking its own entry. A dagger used in melee and a dagger thrown are two entries: the first has a `reach`, the second a `range`.
- Set `type`, such as `melee-weapon` or `ranged-spell`. For a weapon it is the category the weapon belongs to, however it is used.
- Set `mode` to `melee` or `ranged` for weapons, Unarmed Strikes and creature attacks. It says how this attack is made. `melee-spell` and `ranged-spell` already say it.
- Set `ready` to true when the attack works with what is held now, and to false when the character must first draw or change something.
- List weapon `properties` by reference, and the `mastery` only when the character can use it.
- When a damage part lists several damage types, one of them is chosen.

Rules can ask about the weapon or about the attack, so a record needs both answers:

| Attack | `type` | `mode` |
| --- | --- | --- |
| Greatsword | `melee-weapon` | `melee` |
| Javelin or handaxe, thrown | `melee-weapon` | `ranged` |
| Dart, thrown | `ranged-weapon` | `ranged` |
| Longbow | `ranged-weapon` | `ranged` |

The Archery feat needs a Ranged weapon, so it helps the dart and not the thrown javelin. A rule about ranged attacks applies to both.

An attack may have an attack bonus, a saving throw, or both. `effects` lists what else happens on a hit or a failed save, in the writer's own words. `armorClass` always describes what is worn and held now.

Skill entries hold `ability`, `training`, `value` and an optional `derivation`. `ability` is the one normally used for the skill.

### `adjustments`

Permanent exceptions, such as a GM award, each with a target and a reason. The target is a finished number in `statistics`, in the statistics of a companion or form, or the maximum of a pool. Adjustments are **already included** in `statistics`. A reader must not add them again. Only a reader that recalculates everything applies them itself. The matching derivation should show the same step.

### `state`

Everything that changes during play. A record without `state` says nothing about the character's current condition, and must not be read as "at full health".

- Hit Points store what is left. Slots, dice and pools store what is **spent**, so a level-up that raises a maximum needs no change here.
- `hitPoints.maximumReduction` is a temporary lowering of the maximum.
- `exhaustion` is the level, from 0 to 6 under the 2024 rules. Homebrew may go higher. The other conditions are in `conditions`.
- `spellSlots.created` counts extra slots made by a feature, such as a Sorcerer's, that have not been spent.
- `activeEffects` lists temporary effects that are not conditions, such as Rage or a spell on the character, with any change to rolls.
- A pool in `resources` can hold `rolls`: dice that were rolled earlier and kept for later use.
- `companions` holds the current Hit Points, conditions and effects of each companion.
- `effective` lists current values that differ from `statistics`, for example Speed under Exhaustion. For current play, `effective` wins over `statistics`. It can point to the same numbers as an adjustment, once each. It may also give a Speed or a sense that the character normally lacks, such as `/statistics/speeds/fly/value` while a spell lasts.
- `recordedAt` and `note` say which moment the state describes.

State never changes `statistics`. A lasting change, such as a new item or level, does.

### `content`

Details of the options in the record, keyed by content id. This is what lets a reader explain a feature it has never heard of. An entry may describe homebrew or published content, and needs only a name.

| Field | Holds |
| --- | --- |
| `summary` | What it does, in the writer's own words |
| `mechanics` | How it works, as fields |
| `citation` | Where the full rule is printed: `book` and `heading`, and optionally `chapter`, `entry`, `page` and `endPage` |
| `description` | Full text, which must come with `rights` |
| `rights` | Whether that text may be passed on: `original`, `open-license` or `personal` |
| `authors` | Who made it, when the source does not already say |
| `basedOn`, `data` | The content it is a variant of, and any further detail in the writer's own shape |

In a `citation`, `book` is `srd-5.2.1`, `phb-2024`, `dmg-2024`, `mm-2024`, `basic-rules-2024`, or a code of your own such as `tidebound:harbor-guide`. The fields mean the same as in [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024), so a place can be copied from one to the other. Leave out a page that nobody has looked up.

What granted an option is not repeated here. It is the `origin` of the feat, feature, option or item in the record, for homebrew as for anything else.

Writers should include an entry with a `summary` or `mechanics` for each option that readers are unlikely to know, and for every homebrew option.

```json
{
  "tidebound:feature/bellwarden/undertow-form": {
    "name": "Undertow Form",
    "summary": "Become a body of dark water.",
    "mechanics": { "activations": [{ "type": "bonus-action" }], "duration": { "unit": "minute", "amount": 1 } }
  }
}
```

Every field in `mechanics` is optional. Which ones to fill in depends on what the entry is:

| Entry | Recommended fields |
| --- | --- |
| Spell | `spellLevel`, `school`, `activations`, `range`, `components`, `duration`, `requiresConcentration`, `ritual`, then `save`, `damage` or `healing` |
| Something you activate | `activations`, `range` or `area`, `duration`, `save`, `effects` |
| Something always on | `rollModifiers`, `effects`, `requirements` |
| Something that adds to a hit | `activations` with its `trigger`, `oncePer`, `damage`, `effects` |

What a use costs is in `costs` on the feature, option or spell, because it depends on the character. `effects` is a list of short sentences in the writer's own words, for whatever the other fields cannot say. A tool that explains rulings should show those sentences as they are, and use the fields to decide which rules apply.

### `extensions`

Application data, under a reverse-DNS name the application controls, such as `com.example.sheet`. Extensions are allowed on every object except content references and simple maps such as ability scores and slots.

An extension must not change the meaning of a standard field, and a record must make sense without it. An application that saves a record must keep extensions it does not understand, or tell the user what was lost.

## 7. Versions

The specification uses Semantic Versioning. A released version never changes, and neither does the address of its schema. Version 0.1.0 is not released yet, so its schema may still change.

| Change | From 1.0.0 onward | During 0.x |
| --- | --- | --- |
| Patch | Corrections only | Corrections only |
| Minor | New optional fields only | May break records, with migration notes |
| Major | May break records, with migration notes | |

The recommended lists in sections 3 to 6 can grow in later versions without breaking any record.

Each schema accepts only its own exact `schemaVersion`. A validator must therefore choose the schema by the version in the record. A reader may still open a newer record within the same major version. It should ignore fields it does not know and keep them when saving.

## 8. Conformance

There are three separate questions, and this specification covers the first two.

1. **Structure.** Does the record pass the JSON Schema?
2. **Consistency.** Does it pass the rules below, which a schema cannot check?
3. **Legality.** Could this character be built under the rules? Not covered, on purpose. A record is never rejected for breaking a game rule.

Checking is the writer's job. **A reader does not need to validate anything or know the rules.** It may take `statistics` at face value.

A consistent record meets all of these:

1. It is valid JSON. No object repeats a member name, and there are no values such as `NaN`.
2. Every `key` is unique, and every field that holds a key matches one in the right section.
3. The source of every content id is in `sources`.
4. The steps of every derivation give its `value`. The first step, and only the first, is `start`.
5. Every `input` leads to a number equal to the one in its step. No number depends on itself, directly or through others.
6. Every `target` in `adjustments` and `state.effective` is a finished number, as described in section 6, and its new value is of the same type.
7. `statistics.characterLevel` equals the sum of class levels and the number of Hit Point Dice. No class is listed twice.
8. If `history` is present, it matches the class levels.
9. Each ability modifier is half of the score minus 10, rounded down, unless an adjustment changes it.
10. If `abilities` is present, the base score and permanent changes give the final score, after any adjustment. When the score has a derivation, it starts at the base score and reaches the result of the changes before any other step.
11. `statistics.spellcasting` has exactly one entry for each spellcasting source.
12. No container is inside itself.
13. `maximumAmount` is not below `amount`.
14. In `state`, no pool, companion or `effective` target is listed twice.
15. In a `citation`, `endPage` is higher than `page`.

**Warnings.** Some differences are usually mistakes but can be right for a homebrew or unusual character. A checker should report them, and must not reject the record for them:

- A skill's `training` differs from the highest rank granted in `proficiencies`. `half` with no grant is normal.
- A skill or saving throw bonus differs from the modifier plus the proficiency, and has no derivation or adjustment.
- A step in the derivation of an ability score goes beyond the permanent changes and names no `source`.
- Current Hit Points, or spent dice, slots or pools, are above the maximum in force now. A maximum in `state.effective` counts.
- A weapon attack has a `range` and no `mode`, so it is unclear whether it is a melee or a ranged attack.
- Exhaustion is above 6, a count of Death Saving Throws is above 3, or the character is both dead and stable.

`python scripts/validate.py record.json` checks structure and these rules, and prints the warnings. It is a check for this project's own files, not a rules engine.

## 9. Stricter uses, such as teaching

An application may ask for more than this specification does. A learning tool would reasonably accept only records that also have `abilities`, `progression.history`, and a `derivation` with an `explanation` on every number. That is the application's own rule. A record without them is still valid, and the format needs no special mode.

With those three present, any number can be traced back to a decision. In the [level 5 example](examples/wizard-4-rogue-1.json), Arcana +10 leads to Expertise from Scholar and to Intelligence 18. The 18 leads to the base score of 15, the Sage background and Ability Score Improvement.

## 10. What may be published

This section describes the project's policy. It is not legal advice.

**What this project publishes.** The specification, schema, examples and tests contain names, identifiers and numbers of game options, and homebrew written for this project. They contain no rules text. Every published option they name is in SRD 5.2.1, which is available under CC-BY-4.0 and is credited in [`NOTICE.md`](NOTICE.md). Contributions must follow the same rule. The project's own work is under the [MIT License](LICENSE).

**Options outside the SRD.** Most subclasses, feats and backgrounds are in books that are not openly licensed. A record can still use them. It names the option, gives the source, and holds the player's choices and the resulting numbers:

```json
{ "id": "example-book:subclass/fighter/example-subclass", "name": "Example Subclass" }
```

**What a user may add.** A private record may hold more, in `content`. A `summary` and `effects` must be in the writer's own words. Copied text belongs only in `description`, with its `rights`:

- `original` or `open-license` text may travel with the record, with any `attribution` it needs.
- `personal` text is for that user alone. An application must remove it before it publishes or shares the record, and should say that it did.

The rest of the record still works after the text is removed.

**Names and marks.** The format does not use the game's trademarks in its name, and applications should not suggest that its publisher endorses them. The SRD permits the phrases "compatible with fifth edition" and "5E compatible".
