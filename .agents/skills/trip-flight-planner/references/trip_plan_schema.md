# `trip_plan.json` Schema & Google Docs Formatting Checklist

## 1. JSON Schema (`trip_plan.json`)

```json
{
  "title": "✈️ Japan & South Korea (April 2027)",
  "updated_at": "",
  "price_col_header": "Price (incl. bag)",
  "legend": {
    "companions": []
  },
  "calendar": {
    "heading": "🗓️ Trip Calendar: April 2027",
    "legend": [
      {"label": "Tokyo (Apr 10–15)", "text_color": "#5B21B6", "bg_color": "#EDE9FE", "emoji": "🟪"},
      {"label": "Optional: Seoul (Apr 15–18)", "text_color": "#15803D", "bg_color": "#DCFCE7", "emoji": "🟩"},
      {"label": "Osaka / Kyoto (Apr 18–23)", "text_color": "#B91C1C", "bg_color": "#FEE2E2", "emoji": "🟥"},
      {"label": "Return Window (Apr 24–25)", "text_color": "#92400E", "bg_color": "#FEF3C7", "emoji": "🟨"}
    ],
    "days_of_week": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "weeks": [
      [
        {
          "day": 5,
          "label": "",
          "month_tag": "APR",
          "weekend": false,
          "bold": false,
          "num_color": "#94A3B8",
          "label_color": "#334155",
          "bg_color": "#FFFFFF"
        }
      ]
    ]
  },
  "route_sections": [
    {
      "heading": "⭐ Arrival Apr 10, 2027 (Sat) — departing New York Apr 9 (Fri)",
      "routes": [
        {
          "tier": "S",
          "medal": "🥇",
          "badge": "🔺 Open-jaw • 🇯🇵 Direct into Tokyo • 📅 Sun Apr 25",
          "total_price": "$1,290",
          "pros": "strong balance of price ($1,290 with 2×23 kg checked bags), nonstop outbound to Tokyo (HND), and Sunday afternoon return home.",
          "cons": "1-stop return via Tokyo (HND) from Osaka (ITM).",
          "feature": "zero backtracking and full weekend recovery before returning to work on Monday.",
          "legs": [
            {
              "emoji": "🛫",
              "from_city": "New York",
              "from_code": "JFK",
              "dep_dt": "09.04 13:25",
              "to_city": "Tokyo",
              "to_code": "HND",
              "arr_dt": "10.04 16:40",
              "duration": "14h 15m",
              "layover": null,
              "airlines": "ANA",
              "flight_no": "NH109",
              "baggage": "Economy, 2×23 kg",
              "provider": "ana.co.jp",
              "url": "",
              "price_main": "$1,290",
              "price_sub": "round-trip"
            }
          ]
        }
      ]
    }
  ],
  "reference_tables": [
    {
      "heading": "🗺️ Reference: Direct Regional Flights",
      "headers": ["Origin", "To Osaka (KIX)"],
      "col_widths": [150, 600],
      "font_size": 8.8,
      "rows": [["Seoul (ICN)", "Korean Air $165 (1h 55m, 23 kg incl.)"]]
    }
  ],
  "include_comfort_table": true,
  "comfort_table": {
    "heading": "Optional override for comfort table (for region-specific carrier lists)",
    "headers": ["Tier", "Airlines (text color)", "Economy Seat & Pitch", "Meals, IFE & Service"],
    "col_widths": [95, 190, 195, 270],
    "rows": [["🥇 Gold\n(Best)", "...", "...", "..."]],
    "row_colors": [[""], ["#FEF3C7", "#FFFDF5", "#FFFDF5", "#FFFDF5"]]
  },
  "airline_tiers": {
    "gold": [],
    "green": [],
    "blue": []
  },
  "booking_urls": {
    "customsite.com": "https://www.customsite.com/"
  },
  "doc_comments": [
    "🛂 VISAS, ENTRY & INSURANCE: ..."
  ]
}
```

### Field Notes
- **`title`**: Destination and trip dates ONLY (e.g., `"✈️ Japan & South Korea (April 2027)"`), without origin city or extra subtitles.
- **`updated_at`**: Optional override string for the `🕒 Updated:` header line. Keep omitted or empty (`""`) so `trip_doc_builder.py` automatically stamps the current local date & time (`YYYY-MM-DD HH:MM (<TZ>)`) on every `build-batch` / `build-markdown` rebuild (`verify-doc` fails if `🕒 Updated:` is missing).
- **`price_col_header`**: Optional override for Column 4 header (`"Price (incl. bag)"` by default; set to `"Price (carry-on only)"` for carry-on-only trips).
- **`legend.companions`**: Empty array `[]` by default (the `Travelers:` line is omitted unless explicitly coordinating companions via non-empty entries `{"label": "...", "note": "..."}`).
- **`medal`**: `"🥇"`, `"🥈"`, `"🥉"`, or `null`. Podium rows automatically get emerald tint (`#BBF7D0`/`#ECFDF5`) and `bold: true` on **every non-whitespace run across all 5 columns**.
- **`layover`**: String like `"Amsterdam (AMS), 2h 15m"` or `null` (renders green `nonstop`).
- **`url`**: Optional explicit booking URL on a leg; if empty, looks up `provider` in `booking_urls` (merged onto built-in airline & OTA map), defaulting to `https://www.google.com/travel/flights`.
- **`calendar.weeks`**: Each week must contain 7 day objects matching `days_of_week` (`[107]*6 + [108] = 750pt` pageless width). Continuous cross-month transition (`31` → `1` with `"month_tag": "MAY"`) belongs in the same week row. First `month_tag` defaults to `#475569` and subsequent ones to `#6D28D9` (override via `month_color`).
- **`doc_comments`**: Passed to `gdocs mutate add-comment` **without `--quote`** right after `gdocs mutate batch --replace-all`, and also rendered as `### General Notes` at the bottom of the Markdown file.

---

## 2. Google Docs Formatting Invariants
1. **No table-level font overrides:** Never add `table_font_family`, `table_font_size`, `table_header_text_color`, or `table_header_bold` on `insert-table` ops in `gdocs` batches — `gdocs` converts them into a trailing `updateTextStyle` across the entire table range, wiping all per-cell `bold` runs (`🥇🥈🥉`) and header red weekend colors (`Sat`/`Sun`).
2. **Use `rich-text` (never `insert`) for `runs` & `--title` on `create`:** Always emit `"op": "rich-text"` for multi-run paragraphs, and always pass `--title "<title>"` to `gdocs mutate create`.
3. **Line synchronization across Columns 2, 3, and 4:** Each flight leg renders strictly 2 lines separated by identical spacer newlines across Column 2 (`Full Itinerary`), Column 3 (`Airlines & Details`), and Column 4 (`Price (incl. bag)` / `Price (carry-on only)`), plus `+2` lines (`spacer` + `Total: ...`) at the bottom of Column 4. Fields inside `legs` (`layover`, `baggage`, `flight_no`, `price_main`, `price_sub`, etc.) must **never** contain `\n` newlines (otherwise `verify-doc` fails on `sync_errors`). Single-ticket rows must have `legs[0].price_main == total_price` (`verify-doc` fails on `price_mismatches`).
4. **Text-color-only airlines:** Airline names get `bold: true` + `text_color` (`#B8860B`, `#15803D`, `#1D4ED8`) and **zero** `background_color`. Every airline must be registered in defaults or `airline_tiers` (`verify-doc` fails on `unregistered_airlines` fallback `#1E293B`). Only tier pills in the subtitle and calendar legend/cells use pastel background fills.
5. **Zero embedded images:** Keep the calendar as a native 7-column Google Docs table (`images_count == 0`).
6. **Unquoted comments & Windows UTF-8 safety:** Always delete stale comments first (when updating an existing doc), run `--replace-all`, and then add document-level comments without `--quote`. On Windows PowerShell, invoke `gdocs.cmd` via `uv run python` `subprocess` (UTF-8) when capturing JSON exports or posting emoji/UTF-8 comments.
