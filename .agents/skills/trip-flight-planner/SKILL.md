---
name: trip-flight-planner
description: >-
  Plans and compares complex multi-city, open-jaw, and round-trip flights across
  aggregators and direct airline websites, checks traveler-specific visa/transit
  rules and active promo codes, ranks options into tiers (S/A/B + Top-3), and
  builds a formatted Google Doc and synchronized Markdown guide with a
  continuous trip calendar. Use when the user asks to plan a trip, find or
  compare flight routes/dates, coordinate travel dates with companions, or
  assemble a flight comparison table.
---

# Trip Flight Planner

## Overview
Complete runbook for planning multi-leg and multi-option trips for any traveler worldwide: collecting trip and document constraints upfront, searching aggregators without tripping anti-bot traps, auditing cabin/checked-baggage fees and promo codes directly on airline sites, filtering transit hubs dynamically for the traveler's passport and visa status, ranking options into `S / A / B` + overall **🥇🥈🥉 Top-3**, and generating a formatted Google Doc and synchronized Markdown guide.

> Background price-monitoring automations / scheduled sidecars are explicitly **out of scope** for this skill.

## Required Traveler Intake (Clarify Upfront)
Never assume an origin city, citizenship, visa status, currency, or baggage tier. Before running live flight searches, extract what the user already provided and ask concisely for any missing essentials:
- **Origin & Nearby Airports:** Departure city/airport(s) and whether secondary or alternative nearby airports are acceptable.
- **Destinations & Route Shape:** Destination city/cities, trip structure (round-trip, open-jaw, multi-city, optional stopovers), and target dates or flexible windows.
- **Travelers & Cabin:** Passenger count (adults/children), cabin class (Economy, Premium Economy, Business, etc.), and any companions/friend groups whose dates need alignment.
- **Passports, Visas & Residence Status:** Traveler citizenship/passport(s), existing valid visas, and any residence permits — required to verify destination entry rules, airside vs landside transit visas, and excluded transit hubs accurately.
- **Baggage Mode:** Whether to price **with checked baggage** (e.g., `20–23 kg` or a specific weight) or **carry-on / personal item only**. Set `price_col_header` accordingly (`"Price (incl. bag)"` vs `"Price (carry-on only)"`), use `🎒` for personal-item-only / bagless fares, and clearly separate **overhead carry-on (`7–10 kg`)** vs **under-seat personal item (`3–4 kg`)** in Column 3 and a cabin-bag reference table.
- **Currency, Timezone & Preferences:** Preferred pricing currency (e.g., `USD`, `EUR`, `GBP`), display timezone for the `Last updated` stamp, budget cap, max layovers/duration, preferred/excluded airlines or hubs, and any payment-method constraints.
- **Document Target & Output Formatting:**
  - **Language & Tone:** Natural, concise **English** prose (zero robotic labels; short companion initials/names when coordinating groups), **every location** written as `City (CODE)` (e.g., `Tokyo (HND)`).
  - **Last-updated status line:** Always include and refresh **`🕒 Updated: YYYY-MM-DD HH:MM (<TZ>)`** right at the top (directly under the H1 title) in both Google Docs and Markdown mirrors every time a document is created or updated.
  - **Google Doc creation:** If no doc URL/ID is given, **automatically create a new Google Doc** via `gdocs mutate create --title "<title>"` (always pass `--title`, otherwise `gdocs` creates `Untitled`; fix with `gdocs mutate rename <DOC_ID> "<title>"`).

## Dependencies
- **`gdocs`**: Document creation, batch styling (`mutate batch --replace-all`), readonly JSON export (`readonly read / list-comments / list-images`), and unquoted comments (`mutate add-comment`).
- **`gdrive`**: Search Google Drive if the user references an existing doc/folder without a link.
- **`uv`**: Always run helper scripts via `uv run` (never bare `python`/`python3`).
- **`browser` (`Model: "flash"`) & `search_web`**: Live flight search, checkout audits, promo/holiday research, and visa/transit verification.

## Quick Start
Typical user trigger:
> "Help me plan a multi-city trip to Tokyo and Seoul in April departing from New York. Compare nonstop and open-jaw flights with checked baggage, check active promos and visa rules, and build a comparison table in a Google Doc."

```bash
# Use trip-specific workspace filenames (<trip>_plan_<year>.json / <trip>_routes_<year>.md) and keep temporary build/verify JSONs in scratch/
uv run .agents/skills/trip-flight-planner/scripts/trip_doc_builder.py init-template --output trip_plan.json
uv run .agents/skills/trip-flight-planner/scripts/trip_doc_builder.py build-batch --input trip_plan.json --output scratch/.gdoc_batch.json
uv run .agents/skills/trip-flight-planner/scripts/trip_doc_builder.py build-markdown --input trip_plan.json --output travel_routes.md
gdocs mutate create --title "<Document Title>"
gdocs mutate batch <DOC_ID> --replace-all -f scratch/.gdoc_batch.json
# On Windows PowerShell, invoke `gdocs.cmd mutate add-comment` & `readonly ... --json` via `uv run python` `subprocess` (UTF-8) so emojis and non-ASCII text never corrupt
uv run .agents/skills/trip-flight-planner/scripts/trip_doc_builder.py verify-doc --doc-json scratch/doc.json --comments-json scratch/comments.json --banned-terms "<EXCLUDED_HUBS_OR_AIRLINES>" --output scratch/verify_report.json
```

## Workflow

### 1. Collect Traveler Criteria, Local Arrival Dates (`+1`), Seasons & Baggage Mode
- Confirm all missing parameters from **Required Traveler Intake** before launching searches (especially origin, dates, passport/visa/residence status, currency, and checked vs carry-on-only baggage preference).
- Separate **departure dates** from **actual local arrival dates** (`+1` on overnight flights) and organize route tables by local arrival date so hotel check-ins and meeting dates never drift by 1 day.
- **Flexible Multi-Weekend Mode (short trips ≤ 5 days across multiple candidate weekends):** Group **1 table per weekend window** (e.g., `Thu–Sun`, `Fri–Mon`, `Fri–Tue morning`), always include **1 nonstop benchmark row per weekend** to quantify direct vs 1-stop savings, and add a door-to-door ground-transfer reference table whenever secondary/low-cost airports are evaluated.
- Run `search_web` for origin and destination public holidays, school breaks, and seasonal peaks (e.g., cherry blossom windows, Golden Week, national holidays, major conferences/festivals).
- Map companion groups, shared hubs, and optional mid-trip stopovers using concise labels/initials only when coordinating multiple travelers.

### 2. Aggregator Search & Multi-City Splitting (`browser`, `Model: "flash"`)
Fan out freely across **multiple parallel `browser` subagents (`Model: "flash"`)** — split work cleanly by aggregator, date/weekend cluster, or carrier group with no artificial cap on concurrent agents. Follow the priority order below (full site notes in [references/aggregators_and_site_quirks.md](./references/aggregators_and_site_quirks.md)):
1. **#1 `Google Flights`** (`google.com/travel/flights`): Best for wide date grids, global `Multi-city`, and nonstop vs 1-stop benchmarks; zero CAPTCHA. Always check both `Best` and `Cheapest` tabs. **Trap:** the `Bags` filter checks **carry-on only, NOT checked baggage**, regional/Chinese hops often show `"Price unavailable"`, some airline deep-links can HTTP 404, and budget OTAs can reprice on click-through.
2. **#2 `Trip.com`** (`trip.com/flights/`): Best for Asia, Chinese carriers (`Air China`, `China Eastern`, `China Southern`, `Hainan`), regional LCC checked-bag bundles (`Air Macau`, `Jeju Air`, `Jin Air`, `EASTAR JET`), split-ticket combinations, and transparent kg icons (`15/20/23/32 kg`); zero CAPTCHA and often cheaper than airline sites on multi-carrier open-jaw tickets. Check promo banners for timed coupon drops.
3. **#3 Regional Specialist Aggregators (when relevant):** When a trip involves markets or domestic carriers poorly indexed by Google Flights (e.g., `Aviasales` (`aviasales.com`) for CIS/Central Asia/Eastern Europe carriers, or local regional search engines), test both through-tickets and split long-haul (`Google Flights`/`Trip.com`) + regional onward tickets. Verify payment-card acceptance and any foreign-card markups on regional OTAs.
- **Skip by default:** Avoid **`Kayak`** (hits `reCAPTCHA` quickly on Multi-city) and **`Skyscanner`** (frequent anti-bot gates).
- **Splitting & Query Rules:** Price **Ticket #1 (`Multi-city` / `Open-jaw`)** for long-haul legs separately from **Ticket #2 (`One-way`)** for regional hops (never combine long-haul network carriers with regional LCCs in one Multi-city query, which inflates prices dramatically or returns no results). Use **metropolitan city codes** (`TYO`, `SEL`, `LON`, `NYC`, `PAR`, `BJS`) instead of single airports, test full-service regional multi-city bundles (e.g., `Korean Air` via Seoul), verify all browser output against `BROWSER_HOST_FACTS`, and **never bypass CAPTCHAs**.
- **Alternative Hub Entry (Air-to-Air):** When entering a region via an alternative international gateway yields major fare savings or better schedules, compare pairing it with a same-airport domestic/regional connecting flight (with comfortable self-transfer buffer and entry eligibility confirmed).

### 3. Direct Airline Verification, Baggage Audit & Promo Codes
- Search active sales/promo codes via `search_web` for the traveler's origin market, airlines, and seasonal campaigns (Black Friday, Travel Tuesday, airline club promos, OTA coupon drops) and test codes in live checkout when applicable. Report honestly whether a discount is **already baked into live fares** vs **extra net savings** at checkout, plus non-price perks (free date change, bonus miles).
- Verify top candidates directly on airline sites for real **cabin-bag (`under-seat` vs `overhead carry-on`) and checked-bag (`Basic/Light → Standard/Saver/Classic`) fees** and **weight vs piece concepts** (e.g., short-haul `Economy Basic` fares that exclude overhead carry-ons; checkout modals that multiply bundle upsells per segment; `Qatar Airways` **`25 kg`/`30 kg` weight concept**; `Cathay Pacific Light` including `1×23 kg`; `ANA` international `2×23 kg`; `EASTAR JET` `15 kg`; LCC airport check-in fees).
- **Known direct-site shortcuts & traps** (details in [references/aggregators_and_site_quirks.md](./references/aggregators_and_site_quirks.md)):
  - Skip CAPTCHA/403-blocked `HK Express`, `Air Macau`, `Turkish Airlines` (HTTP 403 Press & Hold on date validation), `AJet` (HTTP 403 Press & Hold on load), and `Air Serbia` (Cloudflare HTTP 403) → go straight to `Google Flights`, `Trip.com`, or a verified regional aggregator.
  - Open airline homepages directly if Google Flights deep-links 404 (e.g., KLM); watch locale-specific URL 404s on `cathaypacific.com` and `ana.co.jp` (match departure region); note `finnair.com` can fail Multi-city open-jaw online even when aggregators sell it.
- **Graceful Fallback:** If an airline site fails, hits CAPTCHA, or hides bag fees, fall back automatically to the verified `Trip.com`, `Google Flights`, or regional aggregator fare matching the traveler's baggage mode and label the source in Columns 3 & 5.

### 4. Visa Guardrails, Date-Shift Math, Tiering & Explanations
- **Traveler-Specific Visa & Transit Filtering** ([references/airline_comfort_and_visas.md](./references/airline_comfort_and_visas.md)): Always verify live entry and transit rules via `search_web` for the **traveler's exact passport(s), active visas, and residence permit(s)**. Dynamically exclude hubs requiring a transit visa the traveler does not hold (e.g., UK DATV/ETA, US C-1/ESTA, Canada transit/eTA, Australia transit visa, Schengen ATV) and fragile separate-ticket self-transfers requiring landside immigration clearance unless approved. Clearly flag advance electronic authorizations (`ESTA`, `eTA`, `UK ETA`, `K-ETA`, `ETIAS`), visa lead times, passport validity requirements, and mandatory travel insurance rules. Pass excluded hubs/carriers into `verify-doc --banned-terms`.
- **Honest Date-Shift Economics:** Compare ticket savings on shifted weekday departures/returns against extra hotel nights, meals, local transit, and vacation/PTO days — explicitly call out when extra on-ground costs wipe out the fare discount.
- **Tier Ranking (recalculated independently inside each arrival-date table):** Keep `3–7` non-dominated routes per date by default (or `2–3` best options per date when the user requests a minimal shortlist; drop duplicate/dominated itineraries):
  - **`🟢 S` (Ideal):** Minimal flights (no backtracking), ideal target return without workday loss (or overwhelmingly best comfort/price value), strong schedule/companion match, clean layovers (`1.5–4h`), matches baggage requirement cleanly.
  - **`🟡 A` (Compromise):** Strong option with **1 clear compromise** (early-morning arrival, `+1–2` extra workday return, optional pricier multi-leg stopover, secondary airport, very early departure).
  - **`🔴 B` (Backup):** Backup/niche with **2+ trade-offs** (4-leg backtracking + overnight LCC + mid-week landing, high price + poor schedule, long ground transfer).
- **Overall Podium (`🥇🥈🥉`):** Pick Top-3 across **all** tables; highlight with medal in Column 1, `🥇/🥈/🥉 TOP-X OVERALL` in Column 5, and **full bold across all 5 columns** on emerald tint (`#BBF7D0`/`#ECFDF5`).
- **Column 5 (`Notes`) Standard:** Format every route concisely in natural English:
  `[Optional 🥇/🥈/🥉 Header]` + **Route/Date Badge** + **`✅ Pros:`** (key strengths justifying its tier) + **`❌ Cons:`** (specific trade-offs keeping it from a higher rank) + **`✨ Standout:`** (unique standout feature or pairing optimization).

### 5. Document Formatting Spec & Publishing (`uv run` + `gdocs`)
Eliminate walls of prose — assemble `trip_plan.json` ([references/trip_plan_schema.md](./references/trip_plan_schema.md)) and build both outputs via [scripts/trip_doc_builder.py](./scripts/trip_doc_builder.py):
1. **Header + Last-Updated Status + Minimal Legend Bar:** Keep the intro strictly clean and clutter-free:
   - **H1 title:** ONLY destination and dates (e.g., `✈️ Japan & South Korea (April 2027)`) — no origin city or extra subtitles.
   - **Last-updated status line:** Directly below the H1 title, always display **`🕒 Updated: YYYY-MM-DD HH:MM (<TZ>)`**. `trip_doc_builder.py` stamps this automatically when `updated_at` is omitted or `""`, and you MUST refresh it whenever modifying or re-pushing any doc.
   - **Minimal legend lines:** ONLY `Tiers (per date group):   S — Ideal    A — Compromise    B — Backup` (pastel `S/A/B` badges) and `Airline Comfort:  Gold • Green • Blue` (`#B8860B` / `#15803D` / `#1D4ED8`) — zero extra tails, medal explanations, or visa/baggage disclaimers here (visas & baggage notes belong in the document-level comments).
   - **Optional `Travelers:` line:** **Omitted by default**; include ONLY when coordinating multiple companions/friend groups in a specific trip.
2. **Continuous Native 7-Column Calendar (`Mon–Sun`):** Zero PNG images; seamless cross-month rows (`31 → APR 1` inside one row); red `Sat`/`Sun` headers; pastel color zones per country/stopover/return window.
3. **5-Column Synchronized Route Tables (`750pt` pageless `[30, 306, 156, 84, 174]`):**
   - **Col 1 `Tier`:** `S`/`A`/`B` + optional `🥇`/`🥈`/`🥉`.
   - **Col 2 `Full Itinerary`:** Strictly **2 lines per leg**: Line 1 `<emoji> City (CODE) [DD.MM HH:MM] → City (CODE) [DD.MM HH:MM] (+1)`, Line 2 `   ↳ nonstop / layover: City (CODE), Xh Ym  •  ⏱ Xh Ym`.
   - **Col 3 `Airlines & Details`:** Vertically aligned 2 lines per leg: Line 1 clickable colored airline (**text color only, ZERO background highlight**) + flight number; Line 2 baggage allowance + clickable gray `(provider)` domain.
   - **Col 4 `Price (incl. bag)` (or custom `price_col_header`, e.g., `Price (carry-on only)`):** Vertically aligned 2 lines per leg (`$X / round-trip`, `+ $Y / separate` or `single ticket`, `in ticket #1 / included`) + bold `Total: $Total`.
   - **Col 5 `Notes`:** Badge + `✅ Pros / ❌ Cons / ✨ Standout` (airline names automatically text-colored).
4. **Reference & Comfort Tables:** Regional direct-flights / ground-transfer / cabin-baggage matrix (`🎒` for personal-item-only fares) + 3-tier Airline Comfort table.
5. **Publishing & Clean Unquoted Comments:** Create doc via `gdocs mutate create --title "<title>"`, use trip-specific filenames (`<trip>_plan_<year>.json`, `<trip>_routes_<year>.md`) and `scratch/` for temporary batch/verify JSONs, run `build-batch` & `build-markdown`, delete old comments if updating, run `gdocs mutate batch <DOC_ID> --replace-all -f scratch/.gdoc_batch.json`, then **immediately** post 4 document-level comments (`gdocs mutate add-comment <DOC_ID> "<text>"` **without** `--quote`: Visas/Entry & Insurance, Seasonality/Date-Shift Math, Direct Baggage/Promos, Logistics Hacks), mirrored as `### General Notes` in Markdown. On Windows PowerShell, invoke `gdocs.cmd` via `uv run python` `subprocess` (UTF-8) so emojis never corrupt.

### 6. Live Audit (`verify-doc`)
Export `gdocs readonly read/list-comments --json` via `uv run python` (UTF-8 bytes) and `gdocs readonly list-images`, then run `verify-doc` with `--banned-terms` set to any transit hubs/airlines excluded for the traveler (or `""` if none). Confirm `passed=True` (`has_updated_timestamp=True`, `0` images, `0` quoted comments, `0` `bg_violations`, `0` banned strings, `sync_errors == 0`, `price_mismatches == []`, `unregistered_airlines == []`, `bold=True` across all 5 columns on all podium rows) before replying to the user.

## Utility Scripts (`uv run`)
- `init-template --output trip_plan.json` — starter JSON skeleton.
- `build-batch --input trip_plan.json --output .gdoc_batch.json` — generate `gdocs` batch JSON (never adds table-wide `table_font_family`/`table_font_size`/`table_header_*`, preserving bold & header colors).
- `build-markdown --input trip_plan.json --output travel_routes.md` — generate synchronized Markdown.
- `verify-doc --doc-json doc.json --comments-json comments.json --banned-terms "<csv>" --expected-podium 3 --expected-comments 4 --output verify_report.json` — automated live doc & comment audit (exits `1` on any failure).

## Reference Files
- [references/aggregators_and_site_quirks.md](./references/aggregators_and_site_quirks.md) — Aggregators (`Google Flights`, `Trip.com`, regional specialists), skip lists (`Kayak`, `Skyscanner`), CAPTCHA/404 traps.
- [references/airline_comfort_and_visas.md](./references/airline_comfort_and_visas.md) — Global airline color registry, baggage rules, and traveler-specific visa/transit verification checklist.
- [references/trip_plan_schema.md](./references/trip_plan_schema.md) — Complete JSON schema and Google Docs API invariants.

## Common Mistakes
- Assuming an origin airport, passport, residence permit, currency, or baggage mode instead of asking the user upfront.
- Forgetting to refresh the `🕒 Updated: YYYY-MM-DD HH:MM (<TZ>)` status line when updating an existing Google Doc (or hardcoding a stale `updated_at` string in `trip_plan.json`).
- Relying on aggregator `Light`/`Basic` preview fares or Google Flights' carry-on-only `Bags` filter instead of verifying checked-bag or overhead carry-on rules directly.
- Calling `gdocs mutate create "Title"` without `--title` (silently creates `Untitled`), or using raw PowerShell redirection `>` / bare CLI args for UTF-8 emoji JSON & comments.
- Overwriting previous trip JSON/Markdown files in a shared workspace instead of using trip-specific names (`<trip>_plan_<year>.json`, `<trip>_routes_<year>.md`) and `scratch/`.
- Putting long-haul network carriers and regional LCCs in one `Multi-city` query instead of splitting Ticket #1 + Ticket #2.
- Setting `table_font_family`, `table_font_size`, or `table_header_*` in `gdocs` `insert-table` ops (wipes all per-cell `bold` and weekend header colors).
- Using `--quote` on Google Doc comments before/with `--replace-all` (leaves orphaned comments over deleted text).
