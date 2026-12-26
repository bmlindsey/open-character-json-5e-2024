# Open Character JSON for 5e (2024)

A free, open file format for fifth-edition player characters under the 2024 rules. It is not tied to any app, so a character saved by one app can be read by another.

A character file can hold:

- **The choices**: species, background, classes, feats, spells and equipment.
- **The finished numbers**: Armor Class, skill bonuses, attacks and so on, ready to use without knowing the rules.
- **The reasons**: an optional step-by-step explanation of how each number was reached.
- **The current state of play**: Hit Points left, spell slots spent, conditions.

It can describe any 2024 character, using options from any book or from homebrew.

## A small taste

This is how a file records an Armor Class of 17 and explains it:

```json
{
  "value": 17,
  "derivation": {
    "steps": [
      { "label": "Chain Mail", "operation": "start", "value": 16 },
      { "label": "Defense", "operation": "add", "value": 1 }
    ]
  }
}
```

## Where to start

- **See complete characters** in [`examples/`](https://github.com/bmlindsey/open-character-json-5e-2024/tree/main/examples):
  - [a level 1 Fighter](examples/fighter-1.json), the simplest one
  - [a level 5 Wizard and Rogue](examples/wizard-4-rogue-1.json)
  - [a level 5 Sorcerer and Warlock](examples/sorcerer-3-warlock-2.json)
  - [a level 7 character with a homebrew species, background and class](examples/homebrew-7.json)
- **Learn what each part means** in the [specification](SPECIFICATION.md).
- **Look up a single field** in the [schema](schemas/0.1.0/character.schema.json). Many text editors can use it to suggest fields and point out mistakes as you type.

## Check a character file

You need [Python](https://www.python.org). Download this repository, open a terminal in its folder, and run:

```
pip install "jsonschema[format]"
python scripts/validate.py my-character.json
```

The checker prints `ok` or lists what is wrong. It checks that the file is complete and that its numbers agree with each other. It does not check whether the character is legal under the game rules.

To see what common mistakes look like, run `python scripts/validate.py --self-test`. It checks the examples, then tries the small changes in [`tests/cases.json`](tests/cases.json) and shows the result of each one.

## Version

This is version 0.1.0, a preview. The format can still change, and the [changelog](CHANGELOG.md) lists what has changed.

## Related projects

- [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) lists where each rule, spell, feat or condition is printed. It uses the same ids.
- [Open Rules Question JSON](https://github.com/bmlindsey/open-rules-question-json-5e-2024) describes worked rules questions, which can take numbers from a character file.

[How the three formats work together](https://github.com/bmlindsey/open-rules-question-json-5e-2024/blob/main/WORKING_TOGETHER.md) explains the connections with a full example.

## License

You may use this format for anything, under the [MIT License](LICENSE). Names and numbers from the System Reference Document stay under the CC-BY-4.0 license, as credited in the [notice](NOTICE.md). No rules text is included.

This is an independent, unofficial project. It is compatible with fifth edition.
