---
name: consolidation
description: Consolidate entity trial balances for a group compilation: intercompany eliminations, foreign subsidiaries (translation and the translation reserve), partly owned subsidiaries (NCI and goodwill) and unrealised profit in stock. Use when the client sends a TB per entity, when a subsidiary reports in another currency or is not wholly owned, or to check a consolidated TB the client prepared.
---

# Consolidation

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.

The engine combines every entity's current TB, translates foreign subsidiaries, and takes your elimination journals. **Do the whole consolidation in the engine.** Don't build a consolidation worksheet in your own script or spreadsheet: it skips the approvals, checks and trace. If something below doesn't fit the engagement, stop and tell the person what the engine can't do, rather than going around it.

Work in this order, and check `COMP run "<folder>" --pro-forma` after each step.

## 1. Set up the group
- For each entity that reports in another currency: `COMP entity-set "<folder>" --entity RJA --currency AUD`. Intake warns when a TB looks to be in another currency.
- For each subsidiary the group owns less than 100% of: `COMP entity-set "<folder>" --entity TBS --ownership 0.75`.
- The presentation currency defaults to NZD (`entity-set --presentation-currency` to change it).

## 2. Foreign subsidiaries: translation
The subsidiary's TB, its own journals and its tax workpaper stay in its own currency. Every run translates it: profit or loss at the average rate, assets and liabilities at the closing rate, equity at historical rates. The difference goes to the foreign currency translation reserve (`bs.fctr`).

```
COMP --who "agent:consolidation" fx "<folder>" set --entity RJA --closing 1.112 --average 1.104 \
  --historical "31000=1.085" --amount "32000=-53129.73" --source "PY workpapers; RBNZ rates"
```
- Rates are **presentation currency per one unit of the subsidiary's currency** (NZD per AUD, about 1.1). If the source quotes it the other way (AUD per NZD, about 0.9), add `--inverse`.
- `--historical ACCOUNT=RATE` for share capital (the rate when it was issued) and for a dividend (the rate on the day it was declared).
- `--amount ACCOUNT=AMOUNT` for opening retained earnings: its translated balance brought forward from last year's translation workings, debit positive (a credit balance is negative).
- The run checks `fx.rates.<ENT>` (rates set) and `fx.historical.<ENT>` (no equity account left at the closing rate). Compare the translation reserve with last year's closing reserve plus this year's movement.
- A subsidiary's foreign currency payables or receivables (an AUD company owing NZD to its NZ parent) are revalued at closing rate in the subsidiary's books first: a correcting journal in its own currency. Do this before you eliminate intercompany balances, or they won't net to nil.

## 3. Intercompany balances and trading
1. `COMP tb-check "<folder>"` reports `intercompany_net` for accounts named intercompany. Find the matching accounts in each entity.
2. Look beyond the names: management fees, rent, recharges, intercompany sales and purchases, loans and current accounts, interest and dividends between entities. Use last year's consolidation journals as a guide.
3. Raise an elimination journal per item, with both sides:
   `COMP --who "agent:consolidation" journal "<folder>" add --type elimination --reason "Eliminate management fees TPH to RJL" --evidence "D001 and D002 intercompany accounts" --line "TPH:210:264000" --line "RJL:6300:-264000"`
   Lines on a foreign subsidiary are in the **presentation currency** in an elimination journal (they aren't translated). Give each line the note category of the line it eliminates.
4. If the two sides don't agree, find out why (timing, a missed revaluation, cash in transit). Don't force it or write it off. Raise a client query and tell the person the amount. A small difference left by translation goes to the translation reserve (`bs.fctr` as the account), with your working as evidence.
5. Dividends from a subsidiary to the parent: eliminate the parent's dividend income against the subsidiary's dividend (its retained earnings account with the dividends role).

## 4. Unrealised profit in stock
Stock one entity holds that it bought from another includes the seller's margin. Eliminate it: profit in closing stock = stock held × margin ÷ (1 + margin) for a cost-plus price. Dr the seller's cost of sales, Cr inventory, as an elimination journal; and the opening one through opening retained earnings if last year's stock was eliminated too. The tax effect (deferred tax asset) is a second elimination line if the framework needs it.

## 5. Partly owned subsidiaries: acquisition, goodwill and NCI
- **Acquisition entry** (roll it forward from last year's consolidation journals): Dr the subsidiary's share capital and its retained earnings at acquisition, Dr goodwill (`bs.goodwill`), Cr the parent's investment account, Cr NCI at acquisition (`bs.nci`). Use the subsidiary's own retained earnings account (with the `re_opening` role), so the equity statement opening balance picks it up.
- **Opening NCI share of post-acquisition retained earnings**: Dr the subsidiary's retained earnings account, Cr `bs.nci`, from last year's NCI working.
- **This year's NCI share of profit**: `COMP nci "<folder>"` shows the subsidiary's profit and the NCI share; `COMP --who "agent:consolidation" nci "<folder>" --propose` raises (or amends) the journal, Dr `pl.np_nci` (profit attributable to NCI, shown below profit for the year), Cr `bs.nci`. Run it again after any journal changes the subsidiary's profit.
- **Fair value adjustments at acquisition are shared with NCI.** Amortisation of acquired intangibles (customer relationships, brands) and the deferred tax on it is a group journal, but it is the subsidiary's profit as the group sees it, so NCI bears its share. Raise it as an elimination journal with lines on the subsidiary (`--entity TBS`) and a reason that says what it is ("Amortisation of TBS customer relationships acquired, net of deferred tax"). `nci` then counts it: its output shows `own_profit`, `fair_value_adjustments` (by journal) and `profit`, and `--propose` books the NCI share of the total. Don't raise a separate NCI journal for the amortisation. If `nci` picks up a journal that isn't a fair value adjustment, or misses one, set it: `COMP --who "<reviewer>" nci "<folder>" --entity TBS --exclude EJ-07` (or `--include`). Unrealised profit, intercompany and dividend journals are never counted. A hand-raised NCI journal already in the register counts towards what is booked, so `--propose` only raises the difference.
- Dividends paid by the subsidiary: the NCI share comes out of `bs.nci`, the group share is eliminated against the parent's dividend income.
- Goodwill impairment, new fair value adjustments at acquisition and the NCI measurement method (proportionate share or fair value) need the person's judgement: ask, then raise the journals they agree.
- Checks: `consol.nci_profit.<ENT>` (the share of profit is booked) and `consol.nci.<ENT>` (NCI in equity = NCI share of the subsidiary's net assets). A difference left in the second is goodwill or fair value adjustments attributed to NCI, which a reviewer explains.

## 6. Ask a reviewer to approve the eliminations
Never approve them yourself (adjustments-register skill). Show the person `COMP run "<folder>" --pro-forma` with them applied.

## Consolidated TB from the client
Intake it with `--entity GROUP`. Check intercompany accounts net to nil. If they don't, ask for entity TBs or the client's elimination workings.

## What the engine doesn't do yet
Other comprehensive income is not a separate statement: the translation reserve movement shows in the balance sheet and the cash flow ("Effect of foreign currency translation"); describe it in the equity note. Tell the person if the framework needs a statement of comprehensive income.
