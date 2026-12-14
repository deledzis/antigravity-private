# Aggregator Playbook, Direct Airline Quirks & Anti-Bot Traps

Empirical playbook from live browser searches so future runs go straight to reliable sources and avoid CAPTCHAs, HTTP 404 URLs, and hidden bag traps.

---

## 1. Recommended Flight Aggregators (Priority Order)
> **Parallel Subagent Tip:** Fan out freely across multiple parallel `browser` (`Model: "flash"`) subagents — do not cap at 2 agents; split cleanly by aggregator, date/weekend window, or airline group.

### #1 `Google Flights` (`https://www.google.com/travel/flights`) — Best Broad Discovery
- **Use first for:** Wide date-grid scans, global full-service `Multi-city`, nonstop vs 1-stop filtering, and quick weekend vs weekday comparisons.
- **Reliability:** Zero CAPTCHA across heavy multi-query runs. Check **both** `Best` and `Cheapest` tabs (cheapest direct LCCs sometimes appear only on `Cheapest`).
- **Known Pitfalls:**
  1. **The `Bags` filter checks CARRY-ON only, NOT checked baggage.** Never assume `Bags` filter results include a checked suitcase — always open the booking summary or verify directly on the airline / `Trip.com`.
  2. **Missing regional prices:** Frequently shows `"Price unavailable"` for Chinese or regional routes (`Air Macau`, domestic-linked hops) — cross-check on `Trip.com`.
  3. **Broken deep-links (e.g., `KLM` HTTP 404):** Clicking `Continue to book` on some airline results can land on an **HTTP 404** page — open the airline's homepage directly instead.
  4. **Weight vs piece baggage discrepancy (`Qatar Airways`):** Google Flights sometimes summarizes `"2 checked bags"`, whereas `qatarairways.com` enforces a **weight concept** on many routes (`25 kg` total on Classic, `30 kg` on Convenience).
  5. **OTA repricing:** Budget OTA links (`lastminute.com`, `Tripado`, etc.) occasionally reprice upward by `$50–$80` on the checkout page — verify final checkout totals.
  6. **Regional blind spots:** Some regional or domestic carriers (e.g., certain CIS/Central Asian carriers or ultra-LCCs like Southwest) are missing or marked `"Limited flight results"` — pair with a regional aggregator or direct airline check when flying those markets.

### #2 `Trip.com` (`https://www.trip.com/flights/`) — Best for Asia & Checked-Bag Bundles
- **Use first for:** Asian regional hops (`Air Macau`, `Jeju Air`, `Jin Air`, `EASTAR JET`, `China Eastern`, `China Southern`, `Hainan`), Chinese carrier open-jaw/round-trips (`Air China`), and transparent checked-baggage weights.
- **Reliability:** Zero CAPTCHA encountered across searches; supports clean currency switching directly in the header.
- **Coverage note:** Returns `0 flights found` on routes subject to international booking sanctions or regional inventory blocks — use a regional aggregator or split tickets when flying unsupported corridors.
- **Advantages & Quirks:**
  - Explicitly displays checked-bag weight icons (`15 kg` EASTAR JET, `20 kg` Air Macau/Peach Standard, `23 kg` full-service, or `"Included"`).
  - Often **significantly cheaper** than direct airline websites on multi-carrier or Chinese open-jaw itineraries, and combines split-ticket LCC legs cleanly.
  - Check **seasonal / campaign promo banners** on `trip.com` (e.g., timed coupon drops for flat discounts off base fare, or new-user app coupons).

### #3 Regional Specialist Aggregators (Use When Needed)
- **`Aviasales` (`https://www.aviasales.com/`):** Useful whenever a trip involves **CIS / Central Asia / Eastern Europe** carriers (`Kazakhstan`, `Uzbekistan`, `Armenia`, `Georgia`, `Azerbaijan`, `Kyrgyzstan`, etc.) that global aggregators omit or only partially index.
- **Best practice:** Compare a single through-ticket vs a **split ticket** (major gateway via `Google Flights`/`Trip.com` + regional onward leg via a regional aggregator or direct airline).
- **Payment & Transfer Traps to Filter Out:**
  - Check which payment card networks an OTA accepts and whether switching currency/region adds a foreign-card markup.
  - Watch cheapest multi-airline hits for **cross-airport city transfers** (e.g., `IST ↔ SAW`, `NRT ↔ HND`, `LHR ↔ LGW`, `JFK ↔ EWR`) that require clearing immigration, collecting bags, and 1.5–2+ hours of ground transit.
  - Watch OTA **virtual interlines / self-transfers** (flagged `"self-transfer"` / `"baggage re-check"`), which require passing passport control and re-checking luggage even when both legs are on the same carrier.

### Skip by Default (Bot Checks / Friction)
- **`Kayak`:** Frequently triggers `reCAPTCHA` security checks immediately on Multi-city loading — avoid to prevent stalling.
- **`Skyscanner`:** Frequent anti-bot challenges — skip unless the user explicitly asks for it.

---

## 2. Direct Airline Site Playbook

### Smooth & Verified (Zero CAPTCHA)
- **`https://www.klm.com/`:** Open directly (avoid broken aggregator deep-links). Shows exact `Light → Standard (+23 kg)` upgrade price. Tip for automated clicks: use `force:true` if the search button intercepts overlay clicks.
- **`https://www.qatarairways.com/`:** Clean `Multi-city` (`widget=MLC`), promo code field, exact `Classic 25 kg` / `Convenience 30 kg` weight-concept breakdown, remaining-seat counters, and complimentary date-change banners.
- **`https://www.finnair.com/`:** Reliable for round-trip fare checks (`Light → Classic`), **but `Multi-city` search can fail** (`"There are no flights available"`) even when Google Flights / OTAs sell Finnair partner open-jaw tickets.
- **`https://www.cathaypacific.com/`:** Watch regional URL paths (some country/language combinations like `/cx/en_DE.html` return **HTTP 404**; select country/language from the root homepage instead). Reveals when Economy `Light` already includes `1×23 kg` and flags non-daily schedules.
- **`https://www.airchina.com/`:** Works for round-trip checks (`2×23 kg` on many international routes), but direct `Multi-city` open-jaw pricing is often much higher than `Trip.com`.
- **`https://www.flypeach.com/en`:** Clean fare checks + clear seasonal checked-bag fee tables (`Minimum` vs `Standard`); exposes when bagless `Minimum` fares are sold out on peak dates.
- **`https://www.ana.co.jp/`:** Match the **region of departure** in the site selector (invalid region/language paths return HTTP 404, and some regional portals lock origin searches to that region).
- **`https://www.lufthansa.com/`:** Zero CAPTCHA; reveals when short-haul `Economy Basic` excludes an `8 kg` overhead carry-on (under-seat only). **Tip:** compare adding an `8 kg` cabin bag separately in the `Basic` cart vs upgrading to `Economy Light` — standalone add-ons can be cheaper. Note seasonal promo codes often apply only to specific haul lengths or travel windows.
- **`https://www.flypgs.com/en` (`Pegasus`):** Zero CAPTCHA, accepts international Visa/Mastercard directly, and prices one-way legs independently (great for open-jaw itineraries), though flight numbers stay hidden until later steps. **Traps:** (1) homepage banners may advertise higher baggage weight than specific route booking screens; (2) flight cards show `Saver` per direction, whereas the checkout upsell modal can multiply the add-on across individual segments.
- **`https://www.lot.com/`:** Clean search + promo code box (`Saver` includes `8 kg` carry-on; `Standard` adds `23 kg` checked).
- **`https://www.wizzair.com/`:** Clean search (`Basic` is under-seat only; `WIZZ Priority` adds `10 kg` overhead; checked bags priced separately; airport check-in incurs a steep fee if not completed online within the free window).

### Blocked by Anti-Bot / CAPTCHA (Do NOT Waste Time — Use `Google Flights` / `Trip.com` Fallback)
- **`HK Express` (`mybooking.hkexpress.com`):** Immediately triggers reCAPTCHA `"Challenge Validation"`. Check `Trip.com` or `Google Flights` instead.
- **`Air Macau` (`airmacau.com` / `airmacau.com.mo`):** Frequently fails DNS or hits HTTP 403 + Fengkongcloud CAPTCHA — use **`Trip.com`**, which prices `Air Macau` cleanly with `20–32 kg` checked baggage shown upfront.
- **`Turkish Airlines` (`turkishairlines.com`):** Triggers HTTP 403 `"Press & Hold"` human verification on date validation (`/availability/price-calendar/validate-with-date`) — fall back to `Trip.com` / `Google Flights`.
- **`AJet` (`ajet.com`):** Immediately triggers HTTP 403 `"Press & Hold"` CAPTCHA on page load — fall back to `Trip.com` / `Google Flights`.
- **`Air Serbia` (`airserbia.com`):** Hits Cloudflare HTTP 403 `"Performing security verification"` on initial load — fall back to `Google Flights` / `Trip.com`.
