# Marketplace sales for a brand: Amazon and TikTok Shop

Read whenever the data map puts a marketplace on the sales row (`setup-brand.md`, "The data map"),
typically for a brand sold through other companies' stores: card spend lands on the retailer, but where
the brand sells on Amazon or TikTok Shop the data names it, its revenue and its items sold.

**The datasets themselves** (insight ids, what a series is and is not, never adding the two marketplaces,
price as revenue ÷ items, where each keeps its category controls, and the traps) are in `carbonarc-mcp`'s
`references/datasets/marketplace.md`. Read that first. This file holds only how a brand report uses them.

## Building the benchmark on it

- **Peers are product brands on the same insight**, resolved and probed with the subject. A peer with no
  rows on a marketplace is absent there, not shrinking: say which marketplaces each peer appears on.
- **Share of the peer set, per marketplace.** Never across the two.
- **The category, for "is it us or the category".** Where a category control exists on that marketplace
  (the shared notes say where each keeps it, and how to check narrowest first), read the brand against it.
  Where none does, the peer set is the market, and the caption says so.
