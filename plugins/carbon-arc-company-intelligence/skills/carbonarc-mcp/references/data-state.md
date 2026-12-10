# Known catalog traps

> Part of `carbonarc-mcp`. Read before you commit to an insight id. These traps live in the catalog
> itself, not in any one dataset; a dataset's own traps are in its notes (`references/dataset-notes.md`).
> The card panel's notes, for example, are in `references/datasets/card-panel.md`.

---

- **The look-alike insight trap.** Several insights share an *identical* `insight_label` and `topic_label` while belonging to different panels with different freshness, geography and population. Confirm the panel behind an insight ID with `data_library` before using it, never select on label alone. Using a stale look-alike produces a report that is confidently out of date and looks completely current. Always check: is this panel live, what is its geographic availability, what is its population, and is there a fresher sibling.
  **The card family is where this bites hardest:** several US card panels publish insights with
  character-for-character identical labels (`references/datasets/card-panel.md`, "Which insights", lists
  the live ids and the frozen ones). Selecting on label alone is a guess. Run `data_library` on the insight
  id and read `tearsheet_name`, `frequency` and `history` **before the first billed call**; `frequency:
  Historic`, or a `history` that ends at a fixed past date, means the panel is frozen and a report built on
  it will look current while being a year or more stale.
- **A listed insight is not proof of rows.** `get_filter_options` and `get_insights_from_entity` can list an
  insight for an entity that returns no rows when pulled. `ontology` (topics per entity) is the better free
  check; a pull is the proof.
- **The spend may sit on a sibling brand node.** A company often has several brand nodes, and the one with
  the familiar product name can carry a sliver of the spend while a sibling (the company name, say) carries
  the rest. Before choosing a node for any per-brand read, put every sibling in the one feasibility
  probe (it already takes several entities) and take the node that carries the spend; name the others in
  the setup record.
- **Frozen panels.** Some panels are historic-only and stop at a fixed date. Label any read from them as historical, and prefer the live sibling for current work. A frozen panel that is larger than its live sibling can still serve as a **second asset through its end date**: compare totals and rank order with the live series (`ca-core` `gating.md` §9), never as the spine, and never past the date it stops.
