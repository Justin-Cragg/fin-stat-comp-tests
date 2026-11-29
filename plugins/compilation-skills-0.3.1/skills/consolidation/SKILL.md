---
name: consolidation
description: Consolidate entity trial balances for a group compilation: identify intercompany balances and transactions and raise elimination journals. Use when the client sends a TB per entity, or to check a consolidated TB the client prepared.
---

# Consolidation

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).


The engine combines every entity's current TB automatically. This skill makes sure intercompany items are eliminated and explained.

## Raw entity TBs
1. `COMP tb-check "<folder>"` reports `intercompany_net` for accounts named intercompany. If it's not nil after existing eliminations, find the matching accounts in each entity.
2. Look beyond the names: management fees, recharges, intercompany sales and purchases, loans, interest and dividends between entities. Use last year's consolidation journals as a guide.
3. Raise an elimination journal per item, with both sides:
   `COMP --who "agent:consolidation" journal "<folder>" add --type elimination --reason "Eliminate intercompany installation charges" --evidence "D001 and D006 intercompany accounts" --line "KJI:4000:26000" --line "KJL:6300:-26000"`
   Give each line the note category of the line it eliminates, so the note nets the amount rather than showing an "Adjustments" line. Every run checks `consol.intercompany` (accounts named intercompany net to nil); it can't see intercompany trading booked to ordinary revenue and expense accounts, so look for those yourself.
4. If the two sides don't agree, don't force it. Raise a client query and tell the person the amount.
5. Ownership below 100% or acquisitions in the year need the person's judgement on non-controlling interests and goodwill. Ask, then raise the journals they agree.
6. Ask a reviewer to approve the eliminations.

## Consolidated TB from the client
Intake it with `--entity GROUP`. Check intercompany accounts net to nil. If they don't, ask for entity TBs or the client's elimination workings.
