# .terraphim/visitor-roles — homepage assembly knowledge graph

Separate from `.terraphim/thesaurus.json` (the "Terraphim Engineer" role used
by the site search demo). These five concepts feed the homepage assemble
WASM (`static/assemble/`), which maps visitor signals to one of five
audience roles plus the default page.

## Layout

- `kg/` — one markdown note per visitor role; heading is the normalised
  term, `synonyms::` lists surface forms matched against the "What are you
  working on?" box.
- `thesaurus.json` — compiled from `kg/`; role name "Visitor Roles".
  Concept ids 200-204 map to roles via `data/assemble/policy.json`.

## Reproduce

```bash
terraphim-grep "rust cargo wasm" --haystack all --paths . \
  --thesaurus .terraphim/visitor-roles/thesaurus.json -n 5 --json
# expect: rust engineer
```
