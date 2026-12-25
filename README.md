# Open Character JSON for 5e (2024)

An open JSON format for fifth-edition player characters under the 2024 rules. It belongs to no application. Version 0.1.0, working draft.

- [`SPECIFICATION.md`](SPECIFICATION.md): what every section means
- [`schemas/0.1.0/character.schema.json`](schemas/0.1.0/character.schema.json): the JSON Schema
- [`examples/`](https://github.com/bmlindsey/open-character-json-5e-2024/tree/main/examples): a level 1 Fighter, a Wizard 4 / Rogue 1, a Sorcerer 3 / Warlock 2, and a level 7 character built entirely from homebrew
- [`tests/cases.json`](https://github.com/bmlindsey/open-character-json-5e-2024/blob/main/tests/cases.json): small changes to the examples, each with the finding it must give
- [`CHANGELOG.md`](CHANGELOG.md) and [`NOTICE.md`](NOTICE.md)

To check a record:

```
pip install "jsonschema[format]"
python scripts/validate.py examples/fighter-1.json
python scripts/validate.py --self-test
```

The last command checks the examples and the test cases. GitHub runs it on every pull request and on every change to `main`.

It can describe any 2024 character, from any source. The project itself publishes names and identifiers only, never rules text. See section 10 of the specification.

## Related projects

- [Open Rules Reference JSON](https://github.com/bmlindsey/open-rules-reference-json-5e-2024) lists where each rule, spell, feat or condition is printed. It uses the same ids.
- [Open Rules Question JSON](https://github.com/bmlindsey/open-rules-question-json-5e-2024) describes worked rules questions, which can take numbers from a character record.

Licensed under the [MIT License](LICENSE). Material from the SRD stays under CC-BY-4.0, as credited in [`NOTICE.md`](NOTICE.md).

This is an independent, unofficial project. It is compatible with fifth edition.
