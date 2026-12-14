# Airline Comfort Tiers, Baggage Rules & Visa Verification Framework

## 1. Comfort Color System (Text Color Only)
Never apply background highlight (`backgroundColor`) to airline names — color **text only** (`foregroundColor` + `bold`).

| Tier | Color Hex | Airlines Included | Economy Seat & Service Profile |
| :--- | :--- | :--- | :--- |
| 🥇 **Gold** (Best) | `#B8860B` | `ANA`, `Korean Air`, `Cathay Pacific`, `Asiana Airlines`, `Emirates`, `Qatar Airways`, `JAL`, `Singapore Airlines`, `EVA Air`, `Air New Zealand`, `STARLUX Airlines` | `32–34"` pitch (up to `34"` on ANA/Korean/Asiana long-haul), `~17.5–18.5"` width, large HD/4K IFE (some w/ Bluetooth), full hot meals & dependable baggage handling. |
| 🟢 **Green** (Good) | `#15803D` | `Lufthansa`, `SWISS`, `Austrian`, `Finnair`, `KLM`, `Air France`, `British Airways`, `Virgin Atlantic`, `Iberia`, `SAS`, `TAP Air Portugal`, `ITA Airways`, `Delta`, `United`, `American Airlines`, `Air Canada`, `Alaska Airlines`, `JetBlue`, `LATAM`, `Qantas`, `Air China`, `China Southern`, `China Eastern`, `Hainan Airlines`, `Xiamen Airlines`, `Juneyao`, `Air Macau`, `China Airlines`, `THAI`, `Turkish Airlines`, `Etihad`, `Vietnam Airlines`, `Malaysia Airlines`, `Philippine Airlines`, `Air India`, `Air Astana`, `Uzbekistan Airways`, `AZAL`, `Air Serbia`, `LOT Polish Airlines`, `Aegean Airlines`, `Georgian Airways`, `airBaltic`, `Aeroflot`, `S7 Airlines`, `Belavia` | Standard `30–32"` pitch (`3-3-3` comfort on widebody A350/787 fleets; denser `3-4-3` on many 777s), seatback IFE & hot meals on long-haul (select full-service carriers also serve hot meals on medium-haul routes), cabin or checked bag included depending on fare family. |
| 🔵 **Blue** (LCC) | `#1D4ED8` | `HK Express`, `Peach Aviation`, `EASTAR JET`, `Jeju Air`, `Jin Air`, `T'way Air`, `Spring Airlines`, `Spring Japan`, `Jetstar`, `ZIPAIR`, `Scoot`, `AirAsia`, `Cebu Pacific`, `IndiGo`, `Ryanair`, `easyJet`, `Wizz Air`, `Vueling`, `Eurowings`, `Transavia`, `Norwegian`, `Norse Atlantic`, `Pegasus Airlines`, `AJet`, `SunExpress`, `flydubai`, `FLYONE Armenia`, `Southwest`, `Frontier`, `Spirit`, `Allegiant`, `Pobeda`, `Ural Airlines`, `Utair`, `Azimuth`, `Red Wings`, `Nordwind`, `Smartavia`, `FlyArystan`, `SCAT` | Tight `28–30"` pitch, thin/non-reclining seats on many ultra-LCCs, no seatback IFE, buy-on-board food/water, strict carry-on weight/sizer checks (many base fares allow an under-seat personal item only) & paid checked bags unless bundled. |

*(Extend via `airline_tiers` in `trip_plan.json` for any carrier outside this list.)*

---

## 2. Verified Baggage & Pricing Quirks
- **KLM / Air France (`klm.com`, `airfrance.com`):** Aggregators preview Economy `Light` (no checked bag). Direct upgrade `Light → Standard (+1×23 kg)` typically adds `$130–$150` / `€120–€140` round-trip.
- **Qatar Airways (`qatarairways.com`):** Aggregators often summarize `2 checked bags`, whereas on many routes Qatar uses a **weight concept**: `Economy Classic` includes **`25 kg` total** checked baggage (multiple pieces allowed within weight), `Convenience` includes **`30 kg`**, `Comfort` **`35 kg`** (piece concept still applies on Americas/select routes — verify on the fare screen).
- **Cathay Pacific (`cathaypacific.com`):** Economy `Light` frequently includes **`1×23 kg`** checked bag on long-haul routes; verify exact fare summary and non-daily operating days.
- **Lufthansa Group (`Lufthansa` / `Austrian` / `SWISS`):** Long-haul Economy `Basic`/`Classic` vs `Light` varies sharply by corridor (North Atlantic `Light` is bagless; some Asia fares include `1×23 kg`). On short/medium-haul `Economy Basic`, watch for under-seat-only (`4 kg`) restrictions — adding an `8 kg` overhead bag separately in cart can beat upgrading to `Light`.
- **ANA / JAL (`ana.co.jp`, `jal.co.jp`):** International Economy tickets commonly include **`2×23 kg`** checked baggage.
- **Korean Air (`koreanair.com`):** Regional multi-city itineraries via Seoul on one ticket can cost less than two separate one-ways and include `23 kg` checked baggage.
- **Asian LCCs on `Trip.com` (`Air Macau`, `Jeju Air`, `Jin Air`, `EASTAR JET`, `Peach Aviation`, `Jetstar`):**
  - `Air Macau` frequently includes `20 kg` (`32 kg` on select `Trip.com` fares).
  - `EASTAR JET` checked-bag bundles are typically **`15 kg`** (verify if the traveler packs a `20–23 kg` suitcase).
  - `Jetstar` base fares do **not** include overhead-bin carry-on (under-seat personal item only) unless upgraded.
  - Peak-season LCC flights can sell out bagless base fares early, leaving only `Standard (20 kg)` or higher bundles.
- **Europe / Middle East / North America Carry-On vs Under-Seat Traps:**
  - **Full overhead trolley (`7–10 kg`) + personal item usually included even in lowest tier:** `Turkish Airlines` (`EcoFly`), `LOT Polish Airlines` (`Saver`), `Air Serbia` (`Light`), `Delta`/`American` Main Cabin (note US Basic Economy rules vary: `United Basic Economy` excludes overhead carry-on on domestic/short-haul flights, whereas `Delta`/`American` Basic Economy generally allow 1 overhead carry-on).
  - **Under-seat personal item ONLY in lowest tier (overhead trolley costs extra!):**
    - `Ryanair`, `easyJet`, `Wizz Air`, `Vueling`, `Frontier`, `Spirit`, `United Basic Economy` (domestic/short-haul), `Lufthansa` short-haul `Economy Basic`, `Pegasus Light`, `AJet Basic`.
    - Always check **online check-in deadlines** on ultra-LCCs (`Ryanair`, `Wizz Air`), where airport check-in fees can reach `$50–$65` per direction.
    - On `Pegasus`, verify checkout totals carefully — `Saver` bundle upsells shown per direction on flight cards can multiply across individual segments in the checkout modal.

---

## 3. Traveler-Specific Visa, Transit & Entry Verification Framework
> **Never hardcode assumptions about citizenship or visas.** Always ask the traveler for their **passport(s), existing valid visas, and residence permit(s)** upfront, then verify live rules via `search_web` for every destination AND every transit hub in the candidate itineraries.

### A. Airside Transit vs Landside Self-Transfer
- **Single-ticket airside transit:** Bags are checked through and the traveler stays inside the international transit zone. Still verify whether the transit country requires an **Airside Transit Visa (ATV / DATV)** for the traveler's passport — and whether an existing visa/residence permit (e.g., valid US/Canada/Schengen/UK visa) grants an exemption.
- **Separate-ticket self-transfer (or airport swap):** Treated as **full entry into the transit country** because the traveler must pass immigration, collect luggage, and re-check in (or travel between airports). Exclude unless the traveler has confirmed visa-free entry or holds a valid visa for that country, AND allow a generous buffer (`≥4h` same-airport; generally avoid cross-airport transfers like `IST ↔ SAW`, `NRT ↔ HND`, `LHR ↔ LGW`).

### B. High-Scrutiny Transit Checkpoints to Always Verify
Always check live requirements for the traveler's passport/visa combination before keeping routes through:
- **United States (`JFK`, `EWR`, `SFO`, `LAX`, `ORD`, `IAH`, etc.):** The US has **no sterile international transit zone** — every transiting passenger clears US immigration and requires either visa-free/ESTA eligibility, a valid US visa (e.g., B1/B2 or C-1 transit visa), or a US/Canadian passport.
- **Canada (`YYZ`, `YVR`, `YUL`):** Requires an `eTA`, valid Canadian visa/transit visa, or qualifying Transit Without Visa (TWOV) program eligibility.
- **United Kingdom (`LHR`, `LGW`, `MAN`, `STN`):** Check whether the traveler requires a **UK ETA** (for visa-exempt nationals) or a **Direct Airside Transit Visa (DATV)** / Visitor in Transit visa (and verify exact exemption criteria if relying on a third-country visa/residence permit).
- **Schengen Area (`FRA`, `MUC`, `AMS`, `CDG`, `ZRH`, `VIE`, `HEL`, `WAW`, `MAD`, `FCO`):** Single-hub international-to-international airside transfers generally need no Schengen visa unless the passport is on the Schengen Airport Transit Visa (ATV) list — **however, double-Schengen connections** (e.g., `JFK → FRA → AMS → NRT`) require clearing Schengen entry immigration on the intra-Schengen leg!
- **Australia & New Zealand (`SYD`, `MEL`, `AKL`):** Verify transit visa / `ETA` / `NZeTA` requirements even for short airside layovers.
- **Asia Hubs (`TPE`, `PEK`/`PVG`/`CAN`, `ICN`, `HND`/`NRT`, `HKG`, `SIN`, `DOH`, `DXB`, `AUH`, `IST`):** Check 24h/240h Transit Without Visa (TWOV) policies for Mainland China, airside baggage through-check rules at Taipei (`TPE`), and overnight airport-closure rules (e.g., terminals that close overnight forcing landside entry).

### C. Destination Entry & Compliance Checks
For every destination country on the itinerary, verify and summarize in **Document Comment #1 (`🛂 VISAS, ENTRY & INSURANCE`)**:
1. **Visa / Electronic Authorization:** Visa-free stay duration vs required advance e-Visa or electronic authorization (`ESTA`, `eTA`, `UK ETA`, `K-ETA`, `ETIAS`, `NZeTA`, `Japan eVISA`, etc.), fee, and minimum application lead time (e.g., `≥72h` or `2–4 weeks`).
2. **Passport Validity & Blank Pages:** Minimum validity beyond entry or departure date (commonly `3` or `6` months) and required blank pages.
3. **Mandatory Travel Insurance / Entry Forms:** Flag countries enforcing mandatory medical insurance minimums at border control (e.g., Schengen `€30,000` rule, Georgia `30,000 GEL` rule, etc.) or digital arrival cards (e.g., Japan Visit Japan Web, Singapore SG Arrival Card, Malaysia MDAC, Korea Q-CODE/e-Arrival).
4. **Excluded Hubs List:** Compile every transit hub or airline excluded for the traveler into the `--banned-terms` argument passed to `verify-doc` so zero invalid routes slip into the published document.
