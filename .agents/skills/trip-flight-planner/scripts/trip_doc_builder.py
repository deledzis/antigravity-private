"""Reusable CLI helper for building and verifying trip-flight-planner Google Docs and Markdown."""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROW_BG = {
    "S": ["#DCFCE7", "#F0FDF4", "#F0FDF4", "#F0FDF4", "#F0FDF4"],
    "A": ["#FEF3C7", "#FFFDF0", "#FFFDF0", "#FFFDF0", "#FFFDF0"],
    "B": ["#FEE2E2", "#FFF5F5", "#FFF5F5", "#FFF5F5", "#FFF5F5"],
}
MEDAL_BG = ["#BBF7D0", "#ECFDF5", "#ECFDF5", "#ECFDF5", "#ECFDF5"]
TIER_TEXT = {"S": "#15803D", "A": "#B45309", "B": "#B91C1C"}

ROUTE_HEADER = ["Tier", "Full Itinerary", "Airlines & Details", "Price (incl. bag)", "Notes"]
ROUTE_COL_WIDTHS = [30, 306, 156, 84, 174]  # Total = 750pt pageless

BODY_FONT = "Inter"
HEADING_FONT = "Montserrat"

SINGLE_TICKET_PREFIXES = ("in ticket", "included", "single ticket")

DEFAULT_GOLD_AIRLINES = [
    "Cathay Pacific", "Korean Air", "Asiana Airlines", "Qatar Airways",
    "Singapore Airlines", "EVA Air", "ANA", "Asiana", "Cathay", "Emirates",
    "Qatar", "JAL", "Air New Zealand", "STARLUX Airlines", "STARLUX",
]
DEFAULT_GREEN_AIRLINES = [
    "Turkish Airlines", "Vietnam Airlines", "Hainan Airlines",
    "Xiamen Airlines", "China Southern", "China Eastern", "Lufthansa",
    "Air France", "Air China", "Air Macau", "China Airlines", "Austrian", "SWISS",
    "Finnair", "KLM", "Hainan", "Xiamen", "Juneyao", "Turkish",
    "THAI", "Etihad", "Qantas", "Iberia", "British Airways", "Virgin Atlantic",
    "SAS", "TAP Air Portugal", "ITA Airways", "Delta Air Lines", "Delta",
    "United Airlines", "United", "American Airlines", "Air Canada",
    "Alaska Airlines", "JetBlue", "LATAM", "Malaysia Airlines",
    "Philippine Airlines", "Air India",
    "Uzbekistan Airways", "Air Astana", "S7 Airlines", "Aeroflot", "AZAL", "Belavia",
    "Air Serbia", "LOT Polish Airlines", "LOT", "Aegean Airlines", "Aegean",
    "Georgian Airways", "Azerbaijan Airlines", "airBaltic", "Air Dolomiti",
    "Discover Airlines", "Rossiya",
]
DEFAULT_BLUE_AIRLINES = [
    "Spring Airlines", "Peach Aviation", "Spring Japan", "HK Express",
    "EASTAR JET", "T'way Air", "Jeju Air", "Jin Air", "EASTAR",
    "Spring", "Peach", "Jetstar", "ZIPAIR", "Scoot", "AirAsia",
    "Cebu Pacific", "IndiGo", "Ryanair", "easyJet", "Vueling",
    "Transavia", "Norwegian", "Norse Atlantic", "Southwest", "Frontier",
    "Spirit", "Allegiant",
    "Ural Airlines", "Red Wings", "FlyArystan", "Smartavia", "Nordwind",
    "Pobeda", "Azimuth", "Utair", "SCAT",
    "Pegasus Airlines", "Pegasus", "AJet", "Wizz Air", "FLYONE Armenia",
    "FlyOne", "SunExpress", "Eurowings", "flydubai", "Flydubai",
]

DEFAULT_BOOKING_URLS = {
    "klm.com": "https://www.klm.com/",
    "airfrance.com": "https://www.airfrance.com/",
    "finnair.com": "https://www.finnair.com/",
    "lufthansa.com": "https://www.lufthansa.com/",
    "austrian.com": "https://www.austrian.com/",
    "swiss.com": "https://www.swiss.com/",
    "britishairways.com": "https://www.britishairways.com/",
    "virginatlantic.com": "https://www.virginatlantic.com/",
    "delta.com": "https://www.delta.com/",
    "united.com": "https://www.united.com/",
    "aa.com": "https://www.aa.com/",
    "aircanada.com": "https://www.aircanada.com/",
    "qatarairways.com": "https://www.qatarairways.com/",
    "etihad.com": "https://www.etihad.com/",
    "emirates.com": "https://www.emirates.com/",
    "singaporeair.com": "https://www.singaporeair.com/",
    "cathaypacific.com": "https://www.cathaypacific.com/",
    "airchina.com": "https://www.airchina.com/",
    "turkishairlines.com": "https://www.turkishairlines.com/",
    "ana.co.jp": "https://www.ana.co.jp/",
    "jal.co.jp": "https://www.jal.co.jp/",
    "evaair.com": "https://www.evaair.com/",
    "koreanair.com": "https://www.koreanair.com/",
    "ceair.com": "https://us.ceair.com/",
    "hainanairlines.com": "https://www.hainanairlines.com/",
    "flypeach.com": "https://www.flypeach.com/en",
    "hkexpress.com": "https://www.hkexpress.com/en-hk/",
    "eastarjet.com": "https://www.eastarjet.com/",
    "flyscoot.com": "https://www.flyscoot.com/",
    "airserbia.com": "https://www.airserbia.com/en",
    "flypgs.com": "https://www.flypgs.com/en",
    "ajet.com": "https://ajet.com/en",
    "lot.com": "https://www.lot.com/",
    "aegeanair.com": "https://en.aegeanair.com/",
    "georgian-airways.com": "https://georgian-airways.com/",
    "airbaltic.com": "https://www.airbaltic.com/",
    "wizzair.com": "https://www.wizzair.com/",
    "ryanair.com": "https://www.ryanair.com/",
    "easyjet.com": "https://www.easyjet.com/",
    "azal.az": "https://www.azal.az/en/",
    "flyone.eu": "https://flyone.eu/",
    "sunexpress.com": "https://www.sunexpress.com/",
    "Trip.com": "https://www.trip.com/flights/",
    "trip.com": "https://www.trip.com/flights/",
    "Aviasales": "https://www.aviasales.com/",
    "aviasales.com": "https://www.aviasales.com/",
    "Google Flights": "https://www.google.com/travel/flights",
}


def build_airline_registry(plan: dict) -> tuple[dict[str, str], re.Pattern]:
    colors = {}
    tiers = plan.get("airline_tiers", {})
    for a in DEFAULT_GOLD_AIRLINES + tiers.get("gold", []):
        colors[a] = "#B8860B"
    for a in DEFAULT_GREEN_AIRLINES + tiers.get("green", []):
        colors[a] = "#15803D"
    for a in DEFAULT_BLUE_AIRLINES + tiers.get("blue", []):
        colors[a] = "#1D4ED8"
    all_names = sorted(colors.keys(), key=len, reverse=True)
    pattern = re.compile(
        r"(?<![A-Za-z0-9./-])(" + "|".join(re.escape(a) for a in all_names) + r")(?![A-Za-z0-9.-])"
    )
    return colors, pattern


def build_booking_urls(plan: dict) -> dict[str, str]:
    urls = dict(DEFAULT_BOOKING_URLS)
    urls.update(plan.get("booking_urls", {}))
    return urls


def get_route_header(plan: dict) -> list[str]:
    hdr = list(ROUTE_HEADER)
    custom_price_hdr = plan.get("price_col_header")
    if custom_price_hdr:
        hdr[3] = custom_price_hdr
    return hdr


def format_updated_at(plan: dict | None = None) -> str:
    custom = (plan or {}).get("updated_at")
    if isinstance(custom, str) and custom.strip():
        return custom.strip()
    now = datetime.now().astimezone()
    tz_name = (now.tzname() or "").strip()
    if tz_name and re.fullmatch(r"[A-Za-z]{2,5}", tz_name):
        tz_label = tz_name
    else:
        offset = now.utcoffset()
        if offset is not None:
            total_mins = int(offset.total_seconds() // 60)
            if total_mins == 0:
                tz_label = "UTC"
            else:
                sign = "+" if total_mins >= 0 else "-"
                h, m = divmod(abs(total_mins), 60)
                tz_label = f"UTC{sign}{h:02d}:{m:02d}"
        else:
            tz_label = "UTC"
    return f"{now.strftime('%Y-%m-%d %H:%M')} ({tz_label})"


def validate_plan(plan: dict, airline_colors: dict[str, str]) -> list[str]:
    """Return non-fatal warnings for unregistered airlines, price mismatches, leg newlines, or calendar cell counts."""
    warnings = []
    for si, sec in enumerate(plan.get("route_sections", []), 1):
        for ri, route in enumerate(sec.get("routes", []), 1):
            legs = route.get("legs", [])
            for leg in legs:
                for fld in (
                    "from_city", "to_city", "dep_dt", "arr_dt", "duration",
                    "layover", "airlines", "flight_no", "baggage", "provider",
                    "price_main", "price_sub",
                ):
                    val = leg.get(fld)
                    if isinstance(val, str) and "\n" in val:
                        warnings.append(f"[WARN] S{si}.R{ri}: Newline in leg.{fld} breaks verify-doc line sync")
                for part in leg.get("airlines", "").split(" / "):
                    part = part.strip()
                    if part and part not in airline_colors:
                        warnings.append(f"[WARN] S{si}.R{ri}: Unregistered airline '{part}' (falls back to #1E293B; add to airline_tiers)")
            if legs:
                is_single_ticket = all(
                    leg.get("price_main", "").strip().lower().startswith(SINGLE_TICKET_PREFIXES)
                    for leg in legs[1:]
                )
                first_main = legs[0].get("price_main", "").strip()
                total_p = route.get("total_price", "").strip()
                if is_single_ticket and re.sub(r"\s+", "", first_main) != re.sub(r"\s+", "", total_p):
                    warnings.append(f"[WARN] S{si}.R{ri}: Single-ticket price mismatch leg1='{first_main}' vs total_price='{total_p}'")
    cal = plan.get("calendar")
    if cal:
        exp_days = len(cal.get("days_of_week", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]))
        for wi, wk in enumerate(cal.get("weeks", []), 1):
            if len(wk) != exp_days:
                warnings.append(f"[WARN] calendar.weeks[{wi}] has {len(wk)} cells (expected {exp_days})")
    return warnings


def make_airline_runs(
    text: str,
    airline_colors: dict[str, str],
    airline_re: re.Pattern,
    font_size: float = 9.2,
    base_bold: bool = False,
    base_color: str = "#1E293B",
) -> list[dict]:
    runs = []
    pos = 0
    for m in airline_re.finditer(text):
        if m.start() > pos:
            runs.append({
                "text": text[pos:m.start()],
                "bold": base_bold,
                "font_family": BODY_FONT,
                "font_size": font_size,
                "text_color": base_color,
            })
        runs.append({
            "text": m.group(1),
            "bold": True,
            "font_family": BODY_FONT,
            "font_size": font_size,
            "text_color": airline_colors[m.group(1)],
        })
        pos = m.end()
    if pos < len(text):
        runs.append({
            "text": text[pos:],
            "bold": base_bold,
            "font_family": BODY_FONT,
            "font_size": font_size,
            "text_color": base_color,
        })
    return runs or [{"text": text, "bold": base_bold, "font_family": BODY_FONT, "font_size": font_size, "text_color": base_color}]


def _leg_spacer(runs: list[dict]) -> None:
    runs.append({"text": "\n", "bold": False, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#475569"})
    runs.append({"text": "\n", "bold": False, "font_family": BODY_FONT, "font_size": 5.0, "text_color": "#475569"})


def make_route_runs(legs: list[dict], is_top3: bool = False) -> list[dict]:
    runs = []
    for i, leg in enumerate(legs):
        if i > 0:
            _leg_spacer(runs)
        dep_dt = leg["dep_dt"]
        arr_dt = leg["arr_dt"]
        is_next_day = dep_dt.split()[0] != arr_dt.split()[0]

        runs.extend([
            {"text": f"{leg['emoji']} ", "bold": is_top3, "font_family": BODY_FONT, "font_size": 9.1, "text_color": "#0F172A"},
            {"text": leg["from_city"], "bold": True, "font_family": BODY_FONT, "font_size": 9.1, "text_color": "#0F172A"},
            {"text": f" ({leg['from_code']}) [{dep_dt}]", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.4, "text_color": "#334155" if is_top3 else "#475569"},
            {"text": " → ", "bold": True, "font_family": BODY_FONT, "font_size": 9.1, "text_color": "#475569"},
            {"text": leg["to_city"], "bold": True, "font_family": BODY_FONT, "font_size": 9.1, "text_color": "#0F172A"},
            {"text": f" ({leg['to_code']}) [{arr_dt}]", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.4, "text_color": "#334155" if is_top3 else "#475569"},
        ])
        if is_next_day:
            runs.append({"text": " (+1)", "bold": True, "font_family": BODY_FONT, "font_size": 8.2, "text_color": "#B45309"})

        layover = leg.get("layover")
        if not layover:
            runs.extend([
                {"text": "\n   ↳ ", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#64748B"},
                {"text": "nonstop", "bold": True, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#15803D"},
                {"text": f"  •  ⏱ {leg['duration']}", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#475569" if is_top3 else "#64748B"},
            ])
        else:
            runs.extend([
                {"text": "\n   ↳ layover: ", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#475569" if is_top3 else "#64748B"},
                {"text": layover, "bold": True, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#1E293B"},
                {"text": f"  •  ⏱ {leg['duration']}", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#475569" if is_top3 else "#64748B"},
            ])
    return runs


def make_flight_runs(
    legs: list[dict],
    airline_colors: dict[str, str],
    booking_urls: dict[str, str],
    is_top3: bool = False,
) -> list[dict]:
    runs = []
    for i, leg in enumerate(legs):
        if i > 0:
            _leg_spacer(runs)
        provider = leg["provider"]
        url = leg.get("url") or booking_urls.get(provider, "https://www.google.com/travel/flights")
        parts = leg["airlines"].split(" / ")
        for p_idx, part in enumerate(parts):
            if p_idx > 0:
                runs.append({
                    "text": " / ",
                    "bold": is_top3,
                    "underline": False,
                    "font_family": BODY_FONT,
                    "font_size": 8.5,
                    "text_color": "#64748B",
                })
            runs.append({
                "text": part,
                "bold": True,
                "underline": False,
                "font_family": BODY_FONT,
                "font_size": 9.1,
                "text_color": airline_colors.get(part, "#1E293B"),
                "url": url,
            })

        flight_no = leg.get("flight_no", "")
        if flight_no:
            runs.append({
                "text": f" {flight_no}",
                "bold": is_top3,
                "underline": False,
                "font_family": BODY_FONT,
                "font_size": 8.4,
                "text_color": "#334155",
                "url": url,
            })

        runs.extend([
            {"text": f"\n{leg['baggage']} ", "bold": is_top3, "font_family": BODY_FONT, "font_size": 8.5, "text_color": "#334155" if is_top3 else "#475569"},
            {
                "text": f"({provider})",
                "bold": is_top3,
                "underline": True,
                "font_family": BODY_FONT,
                "font_size": 8.5,
                "text_color": "#64748B",
                "url": url,
            },
        ])
    return runs


def make_price_runs(legs: list[dict], total_price: str, tier: str, is_top3: bool = False) -> list[dict]:
    runs = []
    for i, leg in enumerate(legs):
        if i > 0:
            _leg_spacer(runs)
        p_main = leg["price_main"]
        p_sub = leg["price_sub"]
        is_included_ref = p_main.strip().lower().startswith(SINGLE_TICKET_PREFIXES)
        runs.extend([
            {
                "text": p_main,
                "bold": True if is_top3 else (not is_included_ref),
                "font_family": BODY_FONT,
                "font_size": 9.1 if not is_included_ref else 8.7,
                "text_color": "#0F172A" if not is_included_ref else "#475569",
            },
            {
                "text": f"\n{p_sub}",
                "bold": is_top3,
                "font_family": BODY_FONT,
                "font_size": 8.5,
                "text_color": "#475569" if is_top3 else "#64748B",
            },
        ])

    _leg_spacer(runs)
    total_color = "#15803D" if (tier == "S" or is_top3) else "#0F172A"
    runs.append({
        "text": f"Total: {total_price}",
        "bold": True,
        "font_family": BODY_FONT,
        "font_size": 10.0 if is_top3 else 9.6,
        "text_color": total_color,
    })
    return runs


def make_comment_runs(
    route: dict,
    airline_colors: dict[str, str],
    airline_re: re.Pattern,
) -> list[dict]:
    medal = route.get("medal")
    is_top3 = medal is not None
    runs = []
    medal_titles = {
        "🥇": "🥇 TOP-1 OVERALL\n",
        "🥈": "🥈 TOP-2 OVERALL\n",
        "🥉": "🥉 TOP-3 OVERALL\n",
    }
    if medal in medal_titles:
        runs.append({"text": medal_titles[medal], "bold": True, "font_family": BODY_FONT, "font_size": 8.6, "text_color": "#15803D"})

    c_text = "#1E293B" if is_top3 else "#334155"
    runs.extend([
        {"text": route["badge"], "bold": True, "font_family": BODY_FONT, "font_size": 8.4, "text_color": "#1E3A8A"},
        {"text": "\n", "bold": False, "font_family": BODY_FONT, "font_size": 4.5, "text_color": "#334155"},
        {"text": "\n✅ Pros: ", "bold": True, "font_family": BODY_FONT, "font_size": 8.2, "text_color": "#15803D"},
    ])
    runs.extend(make_airline_runs(route["pros"], airline_colors, airline_re, font_size=8.2, base_bold=is_top3, base_color=c_text))
    runs.append({"text": "\n❌ Cons: ", "bold": True, "font_family": BODY_FONT, "font_size": 8.2, "text_color": "#B91C1C"})
    runs.extend(make_airline_runs(route["cons"], airline_colors, airline_re, font_size=8.2, base_bold=is_top3, base_color=c_text))
    runs.append({"text": "\n✨ Standout: ", "bold": True, "font_family": BODY_FONT, "font_size": 8.2, "text_color": "#6D28D9"})
    runs.extend(make_airline_runs(route["feature"], airline_colors, airline_re, font_size=8.2, base_bold=is_top3, base_color=c_text))
    return runs


def make_section_heading(text: str) -> dict:
    return {
        "op": "heading",
        "text": text,
        "level": "2",
        "font_family": HEADING_FONT,
        "font_size": 14.0,
        "bold": True,
        "text_color": "#1E3A8A",
        "paragraph_bg_color": "#F1F5F9",
        "space_above": 16,
        "space_below": 6,
    }


def make_route_table_op(
    routes: list[dict],
    airline_colors: dict[str, str],
    airline_re: re.Pattern,
    booking_urls: dict[str, str],
    headers: list[str] | None = None,
) -> dict:
    hdr_row = headers or ROUTE_HEADER
    rich_data = [
        [[{"text": h, "bold": True, "font_family": HEADING_FONT, "font_size": 9.1, "text_color": "#1E3A8A"}] for h in hdr_row]
    ]
    cell_colors = [[""]]

    for route in routes:
        tier = route["tier"]
        medal = route.get("medal")
        is_top3 = medal is not None
        col0_txt = f"{medal}\n{tier}" if is_top3 else tier
        legs = route["legs"]
        rich_data.append([
            [{"text": col0_txt, "bold": True, "font_family": HEADING_FONT, "font_size": 12.0 if is_top3 else 11.5, "text_color": TIER_TEXT[tier]}],
            make_route_runs(legs, is_top3=is_top3),
            make_flight_runs(legs, airline_colors, booking_urls, is_top3=is_top3),
            make_price_runs(legs, route["total_price"], tier, is_top3=is_top3),
            make_comment_runs(route, airline_colors, airline_re),
        ])
        cell_colors.append(MEDAL_BG if is_top3 else ROW_BG[tier])

    # CRITICAL: omit table_font_family / table_font_size / table_header_* so per-run bold/sizes survive.
    return {
        "op": "insert-table",
        "table_rich_data": rich_data,
        "table_header_bg_color": "#EEF2FF",
        "table_cell_colors": cell_colors,
        "table_col_widths": ROUTE_COL_WIDTHS,
        "table_border_color": "#CBD5E1",
        "table_border_width": 0.5,
    }


def make_calendar_table_op(cal: dict) -> dict:
    dows = cal.get("days_of_week", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    rich_data = [
        [[{"text": d, "bold": True, "font_family": HEADING_FONT, "font_size": 9.5, "text_color": "#DC2626" if idx >= 5 else "#334155"}] for idx, d in enumerate(dows)]
    ]
    cell_colors = [[""]]

    first_month: str | None = None
    for wk in cal.get("weeks", []):
        row_runs = []
        row_bg = []
        for cell in wk:
            runs = []
            mtag = cell.get("month_tag")
            if mtag:
                if first_month is None:
                    first_month = mtag
                default_mcolor = "#475569" if mtag == first_month else "#6D28D9"
                runs.append({
                    "text": f"{mtag}\n",
                    "bold": True,
                    "font_family": HEADING_FONT,
                    "font_size": 7.4,
                    "text_color": cell.get("month_color", default_mcolor),
                })
            bold_day = bool(cell.get("bold", False))
            num_c = cell.get("num_color") or ("#DC2626" if cell.get("weekend") else "#0F172A")
            runs.append({
                "text": str(cell["day"]),
                "bold": True,
                "font_family": HEADING_FONT,
                "font_size": 11.0 if bold_day else 10.5,
                "text_color": num_c,
            })
            label_text = cell.get("label", "")
            if label_text:
                runs.append({
                    "text": f"\n{label_text}",
                    "bold": bold_day,
                    "font_family": BODY_FONT,
                    "font_size": 8.0,
                    "text_color": cell.get("label_color", "#334155"),
                })
            row_runs.append(runs)
            row_bg.append(cell.get("bg_color", "#FFFFFF"))
        rich_data.append(row_runs)
        cell_colors.append(row_bg)

    return {
        "op": "insert-table",
        "table_rich_data": rich_data,
        "table_header_bg_color": "#F1F5F9",
        "table_cell_colors": cell_colors,
        "table_col_widths": [107, 107, 107, 107, 107, 107, 108],
        "table_border_color": "#CBD5E1",
        "table_border_width": 0.5,
    }


def make_ref_table_op(
    headers: list[str],
    raw_rows: list[list[str]],
    col_widths: list[int],
    airline_colors: dict[str, str],
    airline_re: re.Pattern,
    cell_colors: list[list[str]] | None = None,
    font_size: float = 8.9,
) -> dict:
    rich_data = [
        [[{"text": h, "bold": True, "font_family": HEADING_FONT, "font_size": 9.3, "text_color": "#1E3A8A"}] for h in headers]
    ]
    for row in raw_rows:
        rich_data.append([
            make_airline_runs(
                cell,
                airline_colors,
                airline_re,
                font_size=font_size,
                base_bold=(idx == 0),
                base_color="#0F172A" if idx == 0 else "#1E293B",
            )
            for idx, cell in enumerate(row)
        ])

    if not cell_colors:
        cell_colors = [[""]]
        for r_idx in range(len(raw_rows)):
            bg = "#F8FAFC" if r_idx % 2 == 1 else "#FFFFFF"
            cell_colors.append([bg] * len(headers))

    return {
        "op": "insert-table",
        "table_rich_data": rich_data,
        "table_header_bg_color": "#EEF2FF",
        "table_cell_colors": cell_colors,
        "table_col_widths": col_widths,
        "table_border_color": "#CBD5E1",
        "table_border_width": 0.5,
    }


def default_comfort_table_data() -> dict:
    return {
        "heading": "🛋️ Airline Comfort Tiers (Seats, Meals & In-Flight Entertainment)",
        "headers": ["Tier", "Airlines (text color)", "Economy Seat & Pitch", "Meals, IFE & Service"],
        "col_widths": [95, 190, 195, 270],
        "font_size": 9.2,
        "rows": [
            [
                "🥇 Gold\n(Best)",
                "ANA, Korean Air, Cathay Pacific, Asiana Airlines, Emirates, Qatar Airways, JAL, Singapore Airlines, EVA Air",
                "32–34\" pitch (up to 34\" on ANA, Korean Air, and Asiana long-haul fleets), ~17.5–18.5\" width",
                "Large HD/4K seatback IFE screens (up to 13.3\" with Bluetooth on ANA/Cathay), full hot meals & drinks, strong cabin service and reliable baggage handling.",
            ],
            [
                "🟢 Green\n(Good)",
                "Lufthansa, SWISS, Austrian, Finnair, KLM, Air France, British Airways, Delta, United, American Airlines, Air Canada, Turkish Airlines, Etihad, Qantas, Air China, China Southern, China Eastern, THAI, Vietnam Airlines",
                "Standard 30–32\" pitch (roomier 3-3-3 layout on A350/787 fleets; denser 3-4-3 on many 777s)",
                "Personal seatback IFE and hot meals on long-haul routes (short-haul meals and baggage depend on fare family and region).",
            ],
            [
                "🔵 Blue\n(LCC)",
                "Ryanair, easyJet, Wizz Air, Pegasus Airlines, AJet, HK Express, Peach Aviation, EASTAR JET, Jeju Air, Jin Air, Spring Airlines, Jetstar, ZIPAIR, Scoot, AirAsia, Frontier, Spirit",
                "Tight 28–30\" pitch, slimline/non-reclining seats on many ultra-LCCs",
                "No seatback IFE, buy-on-board food and water, strict carry-on size/weight checks (base fares often cover under-seat personal item only) and paid checked bags.",
            ],
        ],
        "row_colors": [
            [""],
            ["#FEF3C7", "#FFFDF5", "#FFFDF5", "#FFFDF5"],
            ["#DCFCE7", "#F0FDF4", "#F0FDF4", "#F0FDF4"],
            ["#DBEAFE", "#EFF6FF", "#EFF6FF", "#EFF6FF"],
        ],
    }


def generate_batch_ops(plan: dict) -> list[dict]:
    airline_colors, airline_re = build_airline_registry(plan)
    booking_urls = build_booking_urls(plan)

    ops = [
        {"op": "set-default-style", "font_family": BODY_FONT, "font_size": 10.0, "text_color": "#1E293B", "line_spacing": 115},
        {
            "op": "heading",
            "text": plan["title"],
            "level": "1",
            "font_family": HEADING_FONT,
            "font_size": 21,
            "bold": True,
            "text_color": "#0F172A",
            "space_below": 5,
        },
    ]

    legend = plan.get("legend", {})
    updated_at = format_updated_at(plan)
    meta_runs = [
        {"text": "🕒 Updated: ", "bold": True, "text_color": "#64748B"},
        {"text": f"{updated_at}\n", "bold": True, "text_color": "#1E3A8A"},
    ]
    companions = legend.get("companions", [])
    if companions:
        meta_runs.append({"text": "Travelers:  ", "bold": True, "text_color": "#475569"})
        for idx, comp in enumerate(companions):
            if idx > 0:
                meta_runs.append({"text": "   •   ", "bold": False, "text_color": "#475569"})
            meta_runs.append({"text": comp["label"], "bold": True, "text_color": "#0F172A"})
            meta_runs.append({"text": f" ({comp['note']})", "bold": False, "text_color": "#475569"})
        meta_runs.append({"text": ".\n", "bold": False, "text_color": "#475569"})

    meta_runs.extend([
        {"text": "Tiers (per date group):   ", "bold": True, "text_color": "#475569"},
        {"text": " S — Ideal ", "bold": True, "text_color": "#15803D", "background_color": "#DCFCE7"},
        {"text": "  ", "bold": False},
        {"text": " A — Compromise ", "bold": True, "text_color": "#B45309", "background_color": "#FEF3C7"},
        {"text": "  ", "bold": False},
        {"text": " B — Backup ", "bold": True, "text_color": "#B91C1C", "background_color": "#FEE2E2"},
        {"text": "\nAirline Comfort:  ", "bold": True, "text_color": "#475569"},
        {"text": "Gold", "bold": True, "text_color": "#B8860B"},
        {"text": " • ", "bold": False, "text_color": "#94A3B8"},
        {"text": "Green", "bold": True, "text_color": "#15803D"},
        {"text": " • ", "bold": False, "text_color": "#94A3B8"},
        {"text": "Blue", "bold": True, "text_color": "#1D4ED8"},
    ])
    ops.append({"op": "rich-text", "runs": meta_runs, "font_family": BODY_FONT, "font_size": 9.4, "space_below": 6})
    ops.append({"op": "horizontal-rule"})

    cal = plan.get("calendar")
    if cal:
        ops.append(make_section_heading(cal.get("heading", "🗓️ Trip Calendar")))
        cal_leg_runs = []
        for idx, item in enumerate(cal.get("legend", [])):
            if idx > 0:
                cal_leg_runs.append({"text": "   ", "bold": False})
            cal_leg_runs.append({
                "text": f" {item['label']} ",
                "bold": True,
                "text_color": item["text_color"],
                "background_color": item["bg_color"],
            })
        if cal_leg_runs:
            ops.append({"op": "rich-text", "runs": cal_leg_runs, "font_family": BODY_FONT, "font_size": 8.8, "space_below": 4})
        ops.append(make_calendar_table_op(cal))

    route_headers = get_route_header(plan)
    for sec in plan.get("route_sections", []):
        ops.append(make_section_heading(sec["heading"]))
        ops.append(make_route_table_op(sec["routes"], airline_colors, airline_re, booking_urls, headers=route_headers))

    for ref in plan.get("reference_tables", []):
        ops.append(make_section_heading(ref["heading"]))
        ops.append(
            make_ref_table_op(
                ref["headers"],
                ref["rows"],
                ref["col_widths"],
                airline_colors,
                airline_re,
                cell_colors=ref.get("row_colors"),
                font_size=ref.get("font_size", 8.8),
            )
        )

    if plan.get("include_comfort_table", True):
        comfort = plan.get("comfort_table") or default_comfort_table_data()
        ops.append(make_section_heading(comfort["heading"]))
        ops.append(
            make_ref_table_op(
                comfort["headers"],
                comfort["rows"],
                comfort["col_widths"],
                airline_colors,
                airline_re,
                cell_colors=comfort.get("row_colors"),
                font_size=comfort.get("font_size", 9.2),
            )
        )

    return ops


def generate_markdown(plan: dict) -> str:
    booking_urls = build_booking_urls(plan)
    tier_icons = {"S": "🟢 **S**", "A": "🟡 **A**", "B": "🔴 **B**"}
    lines = [f"# {plan['title']}", ""]
    lines.append(f"> **🕒 Updated:** `{format_updated_at(plan)}`")

    legend = plan.get("legend", {})
    companions = legend.get("companions", [])
    if companions:
        comp_str = " • ".join(f"**{c['label']}** ({c['note']})" for c in companions)
        lines.append(f"> **Travelers:** {comp_str}.")
    lines.append("> **Tiers (per date group):** 🟢 **S — Ideal** | 🟡 **A — Compromise** | 🔴 **B — Backup**")
    lines.append("> **Airline Comfort:** 🥇 **Gold** | 🟢 **Green** | 🔵 **Blue**")

    cal = plan.get("calendar")
    if cal:
        lines.extend(["", "---", "", f"## {cal.get('heading', '🗓️ Trip Calendar')}"])
        if cal.get("legend"):
            lines.append("")
            lines.append("> " + " • ".join(f"{it.get('emoji', '')} **{it['label']}**".strip() for it in cal["legend"]))
        dows = cal.get("days_of_week", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
        lines.extend(["", "| " + " | ".join(dows) + " |", "| " + " | ".join(":---" for _ in dows) + " |"])
        for wk in cal.get("weeks", []):
            row_md = []
            for cell in wk:
                parts = []
                prefix = cell.get("md_emoji", "")
                head = f"{prefix} " if prefix else ""
                if cell.get("month_tag"):
                    head += f"*{cell['month_tag']}* "
                head += f"**{cell['day']}**"
                parts.append(head)
                if cell.get("label"):
                    parts.extend(cell["label"].split("\n"))
                row_md.append("<br>".join(parts))
            lines.append("| " + " | ".join(row_md) + " |")

    route_headers = get_route_header(plan)
    for sec in plan.get("route_sections", []):
        lines.extend(["", "---", "", f"## {sec['heading']}", ""])
        lines.append("| " + " | ".join(route_headers) + " |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for r in sec["routes"]:
            medal = r.get("medal")
            is_top3 = medal is not None
            c0 = f"**{medal} {r['tier']}**" if is_top3 else tier_icons[r["tier"]]
            c1_parts, c2_parts, c3_parts = [], [], []
            for leg in r["legs"]:
                nxt = " (+1)" if leg["dep_dt"].split()[0] != leg["arr_dt"].split()[0] else ""
                lay = f"*layover: {leg['layover']}*" if leg.get("layover") else "*nonstop*"
                if is_top3:
                    lay_b = f"layover: {leg['layover']}" if leg.get("layover") else "nonstop"
                    c1_parts.append(f"**{leg['emoji']} {leg['from_city']} ({leg['from_code']}) `[{leg['dep_dt']}]` → {leg['to_city']} ({leg['to_code']}) `[{leg['arr_dt']}]`{nxt}**<br>↳ **{lay_b} • ⏱ {leg['duration']}**")
                else:
                    c1_parts.append(f"{leg['emoji']} **{leg['from_city']}** ({leg['from_code']}) `[{leg['dep_dt']}]` → **{leg['to_city']}** ({leg['to_code']}) `[{leg['arr_dt']}]`{nxt}<br>↳ {lay} • ⏱ {leg['duration']}")

                provider = leg["provider"]
                url = leg.get("url") or booking_urls.get(provider, "https://www.google.com/travel/flights")
                fno = f" {leg['flight_no']}" if leg.get("flight_no") else ""
                bag_line = f"**{leg['baggage']} ({provider})**" if is_top3 else f"{leg['baggage']} ({provider})"
                c2_parts.append(f"[**{leg['airlines']}**{fno}]({url})<br>{bag_line}")

                if is_top3:
                    c3_parts.append(f"**{leg['price_main']}**<br>**{leg['price_sub']}**")
                else:
                    is_inc = leg["price_main"].strip().lower().startswith(SINGLE_TICKET_PREFIXES)
                    p1 = leg["price_main"] if is_inc else f"**{leg['price_main']}**"
                    c3_parts.append(f"{p1}<br>{leg['price_sub']}")

            c3_parts.append(f"**Total: {r['total_price']}**")
            medal_hdr = {
                "🥇": "**🥇 TOP-1 OVERALL**<br>",
                "🥈": "**🥈 TOP-2 OVERALL**<br>",
                "🥉": "**🥉 TOP-3 OVERALL**<br>",
            }.get(medal, "")
            if is_top3:
                c4 = f"{medal_hdr}**{r['badge']}**<br>**✅ Pros: {r['pros']}**<br>**❌ Cons: {r['cons']}**<br>**✨ Standout: {r['feature']}**"
            else:
                c4 = f"**{r['badge']}**<br>**✅ Pros:** {r['pros']}<br>**❌ Cons:** {r['cons']}<br>**✨ Standout:** {r['feature']}"
            lines.append(f"| {c0} | {'<br><br>'.join(c1_parts)} | {'<br><br>'.join(c2_parts)} | {'<br><br>'.join(c3_parts)} | {c4} |")

    for ref in plan.get("reference_tables", []):
        lines.extend(["", "---", "", f"## {ref['heading']}", ""])
        lines.append("| " + " | ".join(h.replace("\n", "<br>") for h in ref["headers"]) + " |")
        lines.append("| " + " | ".join(":---" for _ in ref["headers"]) + " |")
        for row in ref["rows"]:
            formatted = [row[0].replace("\n", "<br>")]
            formatted[0] = f"**{formatted[0]}**"
            formatted.extend(cell.replace("\n", "<br>") for cell in row[1:])
            lines.append("| " + " | ".join(formatted) + " |")

    if plan.get("include_comfort_table", True):
        comfort = plan.get("comfort_table") or default_comfort_table_data()
        lines.extend(["", "---", "", f"## {comfort['heading']}", ""])
        lines.append("| " + " | ".join(h.replace("\n", "<br>") for h in comfort["headers"]) + " |")
        lines.append("| " + " | ".join(":---" for _ in comfort["headers"]) + " |")
        for row in comfort["rows"]:
            c0 = "**" + row[0].replace("\n", " ") + "**"
            lines.append("| " + " | ".join([c0] + [c.replace("\n", "<br>") for c in row[1:]]) + " |")

    notes = plan.get("doc_comments", [])
    if notes:
        lines.extend(["", "---", "", "### General Notes"])
        for n in notes:
            lines.append(f"- {n}")

    return "\n".join(lines) + "\n"


def _get_cell_text_and_runs(cell: dict) -> tuple[str, list[tuple[str, dict]]]:
    txt, runs = [], []
    for p in cell.get("content", []):
        for pe in p.get("paragraph", {}).get("elements", []):
            tr = pe.get("textRun")
            if tr:
                t = tr.get("content", "")
                txt.append(t)
                runs.append((t, tr.get("textStyle", {})))
    return "".join(txt).strip(), runs


def _is_fallback_slate(style: dict) -> bool:
    """Return True if textStyle foregroundColor matches fallback #1E293B."""
    rgb = style.get("foregroundColor", {}).get("color", {}).get("rgbColor")
    if not rgb:
        return False
    r = rgb.get("red", 0.0)
    g = rgb.get("green", 0.0)
    b = rgb.get("blue", 0.0)
    return abs(r - 30 / 255) < 0.02 and abs(g - 41 / 255) < 0.02 and abs(b - 59 / 255) < 0.02


def verify_live_doc(
    doc_path: Path,
    comments_path: Path | None,
    banned_terms: list[str],
    expected_podium: int | None,
    expected_comments: int | None,
) -> dict:
    doc = json.loads(doc_path.read_text(encoding="utf-8-sig"))
    tab = (doc.get("tabs") or [{}])[0].get("documentTab", doc)
    content = tab.get("body", {}).get("content", [])

    images_count = len(tab.get("inlineObjects", {})) + len(tab.get("positionedObjects", {}))
    all_text = []
    tables = []
    for el in content:
        if "paragraph" in el:
            for pe in el["paragraph"].get("elements", []):
                if "inlineObjectElement" in pe:
                    images_count += 1
                if "textRun" in pe:
                    all_text.append(pe["textRun"].get("content", ""))
        elif "table" in el:
            tables.append(el["table"])
            for r in el["table"].get("tableRows", []):
                for c in r.get("tableCells", []):
                    all_text.append(_get_cell_text_and_runs(c)[0])

    full_str = "\n".join(all_text)
    has_updated_timestamp = "🕒 Updated:" in full_str
    banned_hits = {b: full_str.count(b) for b in banned_terms if b and full_str.count(b) > 0}

    comments_summary = None
    quoted_open = 0
    open_comments_cnt = 0
    if comments_path:
        cdata = json.loads(comments_path.read_text(encoding="utf-8-sig"))
        comments = cdata if isinstance(cdata, list) else cdata.get("comments", [])
        open_cs = [c for c in comments if not c.get("resolved")]
        open_comments_cnt = len(open_cs)
        quoted_open = sum(1 for c in open_cs if c.get("quotedFileContent"))
        comments_summary = {"total": len(comments), "open": open_comments_cnt, "with_quote": quoted_open}

    medals = ["🥇", "🥈", "🥉"]
    route_tables = 0
    total_routes = 0
    podium_rows = 0
    podium_bold_failures = []
    missing_fields = []
    sync_errors = []
    no_link_rows = []
    bg_violations = []
    price_mismatches = []
    unregistered_airlines = []

    for ti, tbl in enumerate(tables, 1):
        rows = tbl.get("tableRows", [])
        if not rows:
            continue
        hdr = [_get_cell_text_and_runs(c)[0] for c in rows[0].get("tableCells", [])]
        if not ("Tier" in hdr and any("Full Itinerary" in h for h in hdr)):
            continue
        route_tables += 1
        for ri, r in enumerate(rows[1:], 1):
            total_routes += 1
            cells = r.get("tableCells", [])
            if len(cells) < 5:
                missing_fields.append(f"T{ti}.{ri}: <5 cols")
                continue
            parsed = [_get_cell_text_and_runs(cells[idx]) for idx in range(5)]
            t0, _ = parsed[0]
            t1, _ = parsed[1]
            t2, r2 = parsed[2]
            t3, _ = parsed[3]
            t4, _ = parsed[4]
            for label, txt in [("✅ Pros:", t4), ("❌ Cons:", t4), ("✨ Standout:", t4), ("Total:", t3)]:
                if label not in txt:
                    missing_fields.append(f"T{ti}.{ri} missing {label}")
            l1, l2, l3 = len(t1.splitlines()), len(t2.splitlines()), len(t3.splitlines())
            if not (l1 == l2 and l3 == l1 + 2):
                sync_errors.append({"row": f"T{ti}.{ri}", "col2": l1, "col3": l2, "col4": l3})
            if not any(st.get("link") for _, st in r2):
                no_link_rows.append(f"T{ti}.{ri}")

            non_empty_p = [ln.strip() for ln in t3.splitlines() if ln.strip()]
            if len(non_empty_p) >= 3 and non_empty_p[-1].startswith("Total:"):
                leg_main_lines = non_empty_p[:-1:2]
                if leg_main_lines and all(
                    lm.lower().startswith(SINGLE_TICKET_PREFIXES)
                    for lm in leg_main_lines[1:]
                ):
                    first_amt = re.sub(r"\s+", "", leg_main_lines[0])
                    total_amt = re.sub(r"\s+", "", non_empty_p[-1].split("Total:", 1)[1])
                    if first_amt != total_amt:
                        price_mismatches.append({"row": f"T{ti}.{ri}", "leg1": leg_main_lines[0], "total": non_empty_p[-1]})

            for txt, st in r2:
                if (
                    st.get("link")
                    and st.get("bold") is True
                    and st.get("fontSize", {}).get("magnitude", 0) >= 9.0
                    and txt.strip()
                    and _is_fallback_slate(st)
                ):
                    unregistered_airlines.append({"row": f"T{ti}.{ri}", "airline": txt.strip()})

            for ci, (_, rr) in enumerate(parsed):
                for txt, st in rr:
                    if st.get("backgroundColor") and not txt.isspace():
                        bg_violations.append({"row": f"T{ti}.{ri}", "col": ci, "text": txt[:40]})
            if any(m in t0 for m in medals):
                podium_rows += 1
                col_bold = [all(st.get("bold") is True for txt, st in rr if txt.strip()) for _, rr in parsed]
                if not all(col_bold):
                    podium_bold_failures.append({"row": f"T{ti}.{ri}", "col_bold": col_bold})

    failures = []
    if not has_updated_timestamp:
        failures.append("missing_updated_timestamp (expected '🕒 Updated:' header)")
    if images_count != 0:
        failures.append(f"images_count={images_count} (expected 0)")
    if banned_hits:
        failures.append(f"banned_hits={banned_hits}")
    if quoted_open != 0:
        failures.append(f"quoted_open_comments={quoted_open} (expected 0)")
    if expected_comments is not None and open_comments_cnt != expected_comments:
        failures.append(f"open_comments={open_comments_cnt} (expected {expected_comments})")
    if route_tables == 0 or total_routes == 0:
        failures.append("no route tables found")
    if missing_fields:
        failures.append(f"missing_fields={missing_fields}")
    if sync_errors:
        failures.append(f"sync_errors={sync_errors}")
    if no_link_rows:
        failures.append(f"no_link_rows={no_link_rows}")
    if bg_violations:
        failures.append(f"bg_violations={bg_violations}")
    if price_mismatches:
        failures.append(f"price_mismatches={price_mismatches}")
    if unregistered_airlines:
        failures.append(f"unregistered_airlines={unregistered_airlines}")
    if expected_podium is not None and podium_rows != expected_podium:
        failures.append(f"podium_rows={podium_rows} (expected {expected_podium})")
    if podium_bold_failures:
        failures.append(f"podium_bold_failures={podium_bold_failures}")

    return {
        "passed": len(failures) == 0,
        "failures": failures,
        "has_updated_timestamp": has_updated_timestamp,
        "tables_total": len(tables),
        "route_tables": route_tables,
        "routes_total": total_routes,
        "podium_rows": podium_rows,
        "images_count": images_count,
        "comments": comments_summary,
        "banned_hits": banned_hits,
        "bg_violations_count": len(bg_violations),
        "price_mismatches": price_mismatches,
        "unregistered_airlines": unregistered_airlines,
    }


def make_sample_template() -> dict:
    return {
        "title": "✈️ Tokyo (April 2027)",
        "updated_at": "",
        "price_col_header": "Price (incl. bag)",
        "legend": {
            "companions": [],
        },
        "calendar": {
            "heading": "🗓️ Trip Calendar: April 2027",
            "legend": [
                {"label": "Tokyo (Apr 10–18)", "text_color": "#5B21B6", "bg_color": "#EDE9FE", "emoji": "🟪"}
            ],
            "days_of_week": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "weeks": [[
                {"day": 5, "label": "", "month_tag": "APR", "weekend": False, "bold": False, "num_color": "#94A3B8", "bg_color": "#FFFFFF"},
                {"day": 6, "label": "", "weekend": False, "bold": False, "num_color": "#94A3B8", "bg_color": "#FFFFFF"},
                {"day": 7, "label": "", "weekend": False, "bold": False, "num_color": "#94A3B8", "bg_color": "#FFFFFF"},
                {"day": 8, "label": "", "weekend": False, "bold": False, "num_color": "#94A3B8", "bg_color": "#FFFFFF"},
                {"day": 9, "label": "🛫 Depart JFK", "weekend": False, "bold": True, "num_color": "#5B21B6", "label_color": "#4C1D95", "bg_color": "#DDD6FE"},
                {"day": 10, "label": "🛬 Tokyo", "weekend": True, "bold": True, "num_color": "#5B21B6", "label_color": "#4C1D95", "bg_color": "#EDE9FE"},
                {"day": 11, "label": "🇯🇵 Tokyo", "weekend": True, "bold": False, "label_color": "#4C1D95", "bg_color": "#EDE9FE"},
            ]],
        },
        "route_sections": [{
            "heading": "⭐ Arrival Apr 10, 2027 (Sat) — departing New York Apr 9 (Fri)",
            "routes": [{
                "tier": "S",
                "medal": "🥇",
                "badge": "🇯🇵 Nonstop Tokyo • 📅 Sun Apr 18",
                "total_price": "$1,240",
                "pros": "Gold-tier ANA nonstop both ways; 2×23 kg checked bags included; lands back Sunday afternoon.",
                "cons": "midday outbound departure requires half a day off on Friday.",
                "feature": "best overall balance of comfort, nonstop flight time, and zero Monday workday loss.",
                "legs": [
                    {
                        "emoji": "🛫", "from_city": "New York", "from_code": "JFK", "dep_dt": "09.04 13:25",
                        "to_city": "Tokyo", "to_code": "HND", "arr_dt": "10.04 16:40", "duration": "14h 15m",
                        "layover": None, "airlines": "ANA", "flight_no": "NH109",
                        "baggage": "Economy, 2×23 kg", "provider": "ana.co.jp", "url": "",
                        "price_main": "$1,240", "price_sub": "round-trip",
                    },
                    {
                        "emoji": "🏠", "from_city": "Tokyo", "from_code": "HND", "dep_dt": "18.04 11:05",
                        "to_city": "New York", "to_code": "JFK", "arr_dt": "18.04 10:55", "duration": "12h 50m",
                        "layover": None, "airlines": "ANA", "flight_no": "NH110",
                        "baggage": "Economy, 2×23 kg", "provider": "ana.co.jp", "url": "",
                        "price_main": "in ticket #1", "price_sub": "included",
                    },
                ],
            }],
        }],
        "reference_tables": [{
            "heading": "🗺️ Reference: Domestic & Regional Flights",
            "headers": ["Origin", "To Osaka (KIX)"],
            "col_widths": [250, 500],
            "font_size": 8.8,
            "rows": [["Tokyo (TYO)", "JAL / ANA ~$95 (23 kg incl.)"]],
        }],
        "include_comfort_table": True,
        "airline_tiers": {"gold": [], "green": [], "blue": []},
        "booking_urls": {},
        "doc_comments": [
            "🛂 VISAS, ENTRY & INSURANCE: Verify destination entry rules, passport validity, and any required transit visas/eTAs for the traveler's passport before booking."
        ],
    }


def write_json_output(data: object, output_path: Path) -> None:
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as exc:
        print(f"Error writing output file {output_path}: {exc}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and verify trip-flight-planner Google Doc & Markdown files.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-template", help="Create a starter trip_plan.json template")
    p_init.add_argument("--output", required=True, help="Output JSON path")

    p_batch = sub.add_parser("build-batch", help="Build gdocs mutate batch JSON from trip_plan.json")
    p_batch.add_argument("--input", required=True, help="Input trip_plan.json path")
    p_batch.add_argument("--output", required=True, help="Output batch JSON path")

    p_md = sub.add_parser("build-markdown", help="Build synchronized Markdown from trip_plan.json")
    p_md.add_argument("--input", required=True, help="Input trip_plan.json path")
    p_md.add_argument("--output", required=True, help="Output Markdown path")

    p_ver = sub.add_parser("verify-doc", help="Audit exported Google Doc & comments JSON")
    p_ver.add_argument("--doc-json", required=True, help="Path to `gdocs readonly read --json` file")
    p_ver.add_argument("--comments-json", required=False, help="Path to `gdocs readonly list-comments --json` file")
    p_ver.add_argument("--banned-terms", required=True, help="Comma-separated banned strings (pass \"\" if none)")
    p_ver.add_argument("--expected-podium", type=int, default=3, help="Expected count of podium medal rows")
    p_ver.add_argument("--expected-comments", type=int, default=None, help="Optional expected open comments count")
    p_ver.add_argument("--output", required=True, help="Output verification report JSON path")

    args = parser.parse_args()

    try:
        if args.command == "init-template":
            out = Path(args.output)
            write_json_output(make_sample_template(), out)
            print(f"Success! Template written to: {out}")
            return

        if args.command == "build-batch":
            plan = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
            airline_colors, _ = build_airline_registry(plan)
            for warn in validate_plan(plan, airline_colors):
                print(warn, file=sys.stderr)
            ops = generate_batch_ops(plan)
            out = Path(args.output)
            write_json_output(ops, out)
            print(f"Success! Batch JSON ({len(ops)} ops) written to: {out}")
            return

        if args.command == "build-markdown":
            plan = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
            md_text = generate_markdown(plan)
            out = Path(args.output)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(md_text, encoding="utf-8")
            print(f"Success! Markdown written to: {out}")
            return

        if args.command == "verify-doc":
            banned = [t.strip() for t in args.banned_terms.split(",") if t.strip()]
            cpath = Path(args.comments_json) if args.comments_json else None
            report = verify_live_doc(
                Path(args.doc_json),
                cpath,
                banned,
                args.expected_podium,
                args.expected_comments,
            )
            out = Path(args.output)
            write_json_output(report, out)
            print(f"Verify passed={report['passed']} routes={report['routes_total']} podium={report['podium_rows']} report={out}")
            if not report["passed"]:
                print(f"Failures: {report['failures']}", file=sys.stderr)
                sys.exit(1)
            return
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
