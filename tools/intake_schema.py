"""What each intake-sheet column takes, and a check of a row before it is written.

The sheet itself is the source of truth for the words: row 2 (column instructions), the
"Room codes" tab (the room_code dropdown) and the "Rules" tab are read live by `sheet-schema`.
This file holds only what code can check: which columns are per booking or per room type,
allowed values, formats, and the required-field rule from the Rules tab.
"""
import re
import unicodedata
import urllib.parse
from datetime import datetime

# Columns that differ between the rows of one booking (one row per room type). Everything else is shared.
ROOM_LEVEL = ("room_code", "rooms", "adults", "children", "child_ages", "meal_plan", "rate_source",
              "rate_per_night_vnd", "discount_promo", "Average rate per night after discount", "surcharge",
              "Surcharge amount", "total_vnd", "notes", "Remaining amount", "Cancellation Amount")
# Filled by someone else, never by Emi on a new row. tracy_status was deleted from the live sheet on 12/10
# (Tracy audit 29/10): the build tool filling pdf_link is what marks a row built. The SANDBOX still has it.
NOT_EMI = ("ezfolio_group_code", "tracy_status", "pdf_link")
BUILT_STATUSES = ("Entered", "Problem")
# Filled later from payment slips (a CHANGE row), not when the booking first arrives.
PAYMENT = ("Payment 1", "Payment 1 date + time", "Payment 2", "Payment 2 date + time")
# COD is written with the booking, as text, the live sheet's way (dev 30/10): 'N/A (OTA prepaid)',
# '48h after confirmation is received (deposit 50%); balance by 03/11/2026', 'N/A (cancelled)'.

# Rules tab: "on every booking row (NEW or CHANGE) ... must NEVER be blank", else named in missing_info.
REQUIRED_BOOKING_ROW = ("company", "arrival", "departure", "room_code", "rooms", "rate_per_night_vnd",
                        "Average rate per night after discount", "adults", "meal_plan")
ALWAYS = ("action", "received_at", "source_email", "property", "channel_type", "booking_ref",
          "guest_names", "nationality", "status", "priority")

ENUMS = {
    "action": ("NEW", "CHANGE", "CANCEL"),
    "property": ("HAYA",),  # Palma is not Emi's (AGENTS.md rule 11)
    "channel_type": ("TA", "OTA", "Direct", "Tour operator"),
    # "<operator> contract" for every tour operator with a contract this season (booking-intake.md, Rates).
    # Fun and Sun has none. The sheet's own instruction still lists only "Anex contract".
    # Booking.com: the guest total (commission settled monthly); every other OTA: the net (live sheet, 2026-10-27).
    "rate_source": ("TA card", "Anex contract", "Odeon contract", "Pegas contract", "Crystal Bay contract",
                    "Selfie contract", "Booking.com guest total", "OTA net", "Special (Karen)", "Other"),
    "status": ("Definite", "Tentative", "Cancelled"),
    "priority": ("Normal", "Urgent"),
}
PREFIX_ENUMS = {"prepaid": ("Yes", "No")}  # "Yes (paid on OTA)", "No (agency invoice)" are fine
DATES = ("arrival", "departure", "hold_until")
DATETIMES = ("received_at",)
INTEGERS = ("nights", "rooms", "adults", "children")
AMOUNTS = ("rate_per_night_vnd", "Average rate per night after discount", "total_vnd",
           "Payment 1", "Payment 2", "Remaining amount", "Cancellation Amount")
# Surcharge amount may be negative only on old rows: until 26/11 it carried the rounding difference (Tracy audit
# 29/10: "-3"). Dev, 2026-11-26 ("bỏ cái này đi"): no rounding line any more, see ROUNDING_LINE.
SIGNED_AMOUNTS = ("Surcharge amount",)
AGENCY_CHANNELS = ("TA", "Tour operator")
NEVER_FOR_AGENCIES = ("TW-DLX",)  # MEMORY: never TW-DLX or APT to agencies
# Where the detail goes instead, added to an enum error ("Tour operator (Anex)", "OTA net (Expedia remittance)").
ENUM_HINTS = {"channel_type": "; the operator's or OTA's name goes in company",
              "rate_source": "; how the rate was worked out goes in notes item 6"}

# One spelling per channel in `company`: the tour operators and OTAs named in MEMORY.md (2026-10-09).
# The sheet wants the name "exactly as in Ezfolio"; Karen has not confirmed these against EZFOLIO's list yet.
# Values: other spellings seen or likely, written the way _norm() leaves them.
CANONICAL_COMPANIES = {
    "Anex": ("anex tour", "anextour"),
    # Odeon's contract also covers Coral Travel, Sunmar and Odeonbeds (docs/rate-knowledge/odeon.md);
    # the live sheet writes those bookings under Odeon (12169345 Vitkup, 2026-10-26), the brand in notes item 1.
    "Odeon": ("odeon tours", "odeonbeds", "coral travel", "sunmar"),
    "Pegas": ("pegas touristik", "pegast"),
    "Crystal Bay": ("crystalbay",),
    "Selfie": ("selfie travel",),
    "Fun and Sun": ("fun sun", "funsun", "funandsun"),
    "Booking.com": ("booking com",),
    "Agoda": (),
    "Expedia": (),
    "Trip.com": ("trip com", "ctrip"),
    "Traveloka": (),
    "MG": ("mg bedbank", "mgbedbank", "mg holiday", "mg holidays"),
    "Oh My Hotel": ("ohmyhotel",),  # the live sheet's spelling; RezLive only relays its bookings
    "MakeMyTrip": ("make my trip",),
    "Dida Travel": ("dida",),
    "Mytour": ("my tour",),
    "VNTrip": ("vn trip",),
    "SynXis": ("sabre synxis",),
    # Wyndham Rewards free nights: company Wyndham, rate 0 (Monteiro, live sheet 2026-10-27).
    "Wyndham": ("wyndham rewards", "wyndham hotels and resorts"),
}
# Dropped from the end of a company name before matching: "BOOKING.COM BV", "Agoda Company Pte Ltd".
LEGAL_SUFFIXES = {"bv", "ltd", "llc", "inc", "pte", "co", "company", "limited", "jsc", "gmbh", "corp",
                  "corporation", "plc", "sa", "ag"}
# nationality: the full country name in English, e.g. Kazakhstan (dev, 30/10, replacing the 3-letter code of
# Tracy's audit 29/10). Codes seen on vouchers, to suggest the name when a code is written.
COUNTRY_CODES = {
    "VN": "Vietnam", "VNM": "Vietnam", "IN": "India", "IND": "India", "RU": "Russia", "RUS": "Russia",
    "KR": "South Korea", "KOR": "South Korea", "CN": "China", "CHN": "China", "TW": "Taiwan", "TWN": "Taiwan",
    "JP": "Japan", "JPN": "Japan", "MY": "Malaysia", "MYS": "Malaysia", "SG": "Singapore", "SGP": "Singapore",
    "TH": "Thailand", "THA": "Thailand", "PH": "Philippines", "PHL": "Philippines", "ID": "Indonesia",
    "IDN": "Indonesia", "HK": "Hong Kong", "HKG": "Hong Kong", "US": "United States", "USA": "United States",
    "UK": "United Kingdom", "GB": "United Kingdom", "GBR": "United Kingdom", "AU": "Australia",
    "AUS": "Australia", "CA": "Canada", "CAN": "Canada", "DE": "Germany", "DEU": "Germany", "GER": "Germany",
    "FR": "France", "FRA": "France", "KZ": "Kazakhstan", "KAZ": "Kazakhstan", "UZ": "Uzbekistan",
    "UZB": "Uzbekistan", "IR": "Iran", "IRN": "Iran", "IL": "Israel", "ISR": "Israel",
    "AE": "United Arab Emirates", "ARE": "United Arab Emirates", "UAE": "United Arab Emirates",
}
NATIONALITY_FALLBACK = "Vietnam"  # was the Rules tab's "no clue at all" value; never written as a guess now (13/11)
# Dev, 2026-11-13 (Trip.com 1653718335673330, JAMIL HUSSAIN: no nationality in the SynXis notice, the row held two days
# for a question to Karen): a booking with something missing is still written at once, and what is missing is listed
# in `transfer` (column AJ) as one line "THIẾU: Country; Số WhatsApp; …". No nationality guessed from the name any
# more: not given → blank + "THIẾU: Country". missing_info stays for what stops the build (a REQUIRED blank, a rate
# Karen must decide, a new company); a soft gap there would stop the build tool for nothing.
MISSING_LINE = re.compile(r"^\s*THIẾU\s*:[ \t]*(.*)$", re.I | re.M)
SOFT_GAPS = re.compile(r"\b(?:nationality|country|quốc tịch|whats\s*app|zalo|phone|số điện thoại|flight|chuyến bay|"
                       r"luggage|vali|arrival time|giờ (?:đến|đáp))\b", re.I)


def missing_listed(transfer):
    """The items of the transfer column's 'THIẾU: …' line, lower case."""
    m = MISSING_LINE.search(transfer or "")
    return [x.strip().lower() for x in re.split(r"[;,]", m.group(1)) if x.strip()] if m else []


def country_listed(transfer):
    return any(x in ("country", "quốc tịch", "nationality") for x in missing_listed(transfer))
REF_EXAMPLE = ("'Agoda 1783017402 / SynXis 92777EF002717', 'Booking.com 5486733008 / SynXis 92777EF003114', "
               "'SynXis 92777EF002715 (Booking.com)' when only the SynXis number is known, "
               "'MG AGIN3415562610364927 / HB2610161458', 'Trip.com 1400829871007810'")
NOTES_EXAMPLE = "'1. Booking.com – Ref 5374635524'"
NOTES_ITEMS = 8  # the EZFOLIO Notice, items 1-8; item 8 = VAT invoice (Tracy audit 29/10)


def _norm(name):
    """'BOOKING.COM BV' -> 'bookingcom bv'; 'Fun&Sun' -> 'fun and sun'."""
    s = str(name).lower().replace("&", " and ").replace(".", "")
    return " ".join(re.sub(r"[^\w]+", " ", s).split())


_COMPANY_KEYS = {}
for _canon, _aliases in CANONICAL_COMPANIES.items():
    for _key in (_norm(_canon),) + _aliases:
        _COMPANY_KEYS[_key] = _canon


# Dropped from the front: "Công ty du lịch ODEON" (Odeon 1462822, E-731, 25/11: invoice-make refused the booking
# because the row's company was not "Odeon"). Matched without accents; the words are counted, then dropped.
LEGAL_PREFIX = re.compile(r"^(?:cong ty|cty)(?: (?:tnhh|co phan|cp|mtv|dich vu|du lich|lu hanh|thuong mai|tm|dv))* ")


def _plain_words(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if not unicodedata.combining(c))


def _match_company(name):
    """(canonical name, extra words) for a known channel, else (None, '')."""
    words = unicodedata.normalize("NFC", _norm(name)).split()
    m = LEGAL_PREFIX.match(_plain_words(" ".join(words)) + " ")
    if m and len(m.group(0).split()) < len(words):
        words = words[len(m.group(0).split()):]
    while len(words) > 1 and words[-1] in LEGAL_SUFFIXES:
        words.pop()
    s = " ".join(words)
    for key in sorted(_COMPANY_KEYS, key=len, reverse=True):
        if s == key or s.startswith(key + " "):
            return _COMPANY_KEYS[key], s[len(key):].strip().title()
    return None, ""


def canonical_company(name):
    """The one spelling for a known channel, or None. 'ANEX KHABAROVSK' -> 'Anex', 'BOOKING.COM BV' -> 'Booking.com'.
    A known name followed by more words (an office, a city) still counts: the extra goes in notes item 1."""
    return _match_company(name)[0]


def ref_parts(booking_ref):
    """The separate reference numbers in one booking_ref: '1783017402 / 92777EF002717' -> both.
    For the duplicate check: an OTA email and its SynXis notice each carry one of them."""
    return [p.strip() for p in str(booking_ref).split(" / ") if p.strip()]


def ref_numbers(ref):
    """The numbers in a booking_ref written the live sheet's way: 'SynXis 92777EF002779 (Booking.com 5550972513)'
    -> ['92777EF002779', '5550972513']. Words without a digit (channel names, 'Voucher', 'Ref') drop out."""
    return [t for t in re.split(r"[\s/;()]+", str(ref)) if re.search(r"\d", t) and len(t) >= 4]


def _ref_problems(ref, channel):
    """The live sheet's way (dev, 30/10, replacing 27/10's 'numbers only'): an OTA's ref names the channel in
    front of each number. TA and tour operator codes are written as the sender prints them."""
    if channel == "OTA" and not re.match(r"[^\d\s]+\s+\S*\d", ref):
        return ["no channel name in front of the number"]
    return []


def _notes_problems(rec, g):
    """NOTES RULE: exactly 8 lines, numbered 1. to 8., item 1 = '<company> – Ref <booking_ref>',
    item 8 = '8. VAT invoice: …' or '8. No VAT info'."""
    lines = [x.strip() for x in g("notes").splitlines() if x.strip()]
    nums = [m.group(1) for m in (re.match(r"([0-9]+)\.\s", x) for x in lines) if m]
    if nums != [str(i) for i in range(1, NOTES_ITEMS + 1)] or len(lines) != NOTES_ITEMS:
        return [f"notes: NOTES RULE wants exactly {NOTES_ITEMS} lines numbered '1. ' to '{NOTES_ITEMS}. ', one item "
                f"per line (found {len(lines)} line(s), numbered {nums or 'none'}); format in booking-intake.md"]
    if not re.match(r"8\.\s+(VAT invoice:\s*\S|No VAT info\s*$)", lines[7]):
        return ["notes: item 8 is '8. VAT invoice: <company, MST, address, invoice email>' or '8. No VAT info'"]
    want = []
    if g("company") and not lines[0][3:].startswith(g("company")):
        want.append(f"start with the company {g('company')!r}")
    ref = g("booking_ref")
    # 'Ref <booking_ref>' as written, or 'Ref' and every number of it ('Booking.com – Ref 5486733008 / 92777EF003114')
    if ref and f"Ref {ref}" not in lines[0] and not ("Ref " in lines[0]
                                                    and all(n in lines[0] for n in ref_numbers(ref))):
        want.append(f"contain 'Ref {ref}'")
    if want:
        return [f"notes: item 1 should " + " and ".join(want) + f", e.g. {NOTES_EXAMPLE}"]
    return []


def _vat_line_problems(g):
    """Item 8 carries the VAT details from invoice_details: Tracy 31/10, Footprint rows 845-847 had MST
    0101148059 in invoice_details and item 7 but '8. VAT invoice: record booking code 141C0127Y'."""
    lines = [x.strip() for x in g("notes").splitlines() if x.strip()]
    tax_ids = re.findall(r"\b\d{10}(?:-\d{3})?\b", g("invoice_details"))
    if len(lines) != NOTES_ITEMS or not tax_ids or all(t in lines[7] for t in tax_ids):
        return []
    return [f"notes: item 8 is the VAT line from invoice_details — '8. VAT invoice: {g('invoice_details')}' "
            f"(company, MST {tax_ids[0]}, address, invoice email)"]


# Audit 03/11: the build tool copies notes 1-8 into the EZFOLIO Notice word for word, so what is for Karen or
# accounting (a dispute, "verify", "pending reconciliation") reached front office. That goes in internal_notes
# or missing_info.
INTERNAL_WORDS = re.compile(r"\b(verify|verification|dispute[sd]?|complain(?:s|ed|ts?)?|Karen|sign-off|approval|"
                            r"asks? whether|asked whether|needs? (?:checking|confirmation|approval)|not opened|"
                            r"inferred|pending accounting|reconciliation)\b", re.I)
MEAL_WORDS = re.compile(r"\b(BB|RO|HB|FB|AI|breakfast|room only|ăn sáng)\b", re.I)
# Jimit Gathani, live row 1093: '6. … Hotel collects' and '7. OTA prepaid; no payment due at hotel' on one row,
# and the guest was told there was nothing to pay
COLLECT_WORDS = re.compile(r"collect(?:s|ed)? at (?:the )?(?:hotel|property)|hotel collects|"
                           r"pay(?:s|ment)? at (?:the )?(?:hotel|property)", re.I)
PREPAID_WORDS = re.compile(r"\bprepaid\b|no payment due|nothing (?:to pay|due)", re.I)
NOT_A_NAME = re.compile(r"^(?:(?:\d+\s+)?(?:guests?|adults?|child(?:ren)?)\b.*|.*\bTBA\b.*)$", re.I)


def _notice_problems(rec, g, canon):
    """The notes as they land in the EZFOLIO Notice (audit 03/11)."""
    lines = [x.strip() for x in g("notes").splitlines() if x.strip()]
    if len(lines) != NOTES_ITEMS:
        return []  # the 8-item format is warned about in _notes_problems
    errors = []
    hits = sorted({m.group(0) for line in lines for m in INTERNAL_WORDS.finditer(line)}, key=str.lower)
    if hits:
        errors.append(f"notes: {', '.join(repr(h) for h in hits)} — the notes go into the EZFOLIO Notice that front "
                      f"office reads. A dispute, a question for Karen, what to verify or what accounting still "
                      f"checks goes in internal_notes (or missing_info), not in items 1-8")
    if not MEAL_WORDS.search(lines[3]):
        errors.append(f"notes: item 4 names the meal plan, e.g. '4. 1 Deluxe Seaview – 2 adults, 0 children, "
                      f"{g('meal_plan') or 'BB'}'")
    names = [n.strip() for n in g("guest_names").split(";") if n.strip() and not NOT_A_NAME.match(n.strip())]
    missing = [n for n in names if n.lower() not in lines[1].lower()]
    if missing:
        errors.append(f"notes: item 2 has every guest named in guest_names, ';' between — missing "
                      f"{'; '.join(missing)}")
    if canon == "Booking.com" and re.search(r"\bnet\b|what Booking\.com pays", lines[5], re.I):
        errors.append("notes: item 6 on a Booking.com row is the guest total ('Booking.com guest total 2,462,400 × "
                      "3 nights × 1 room = 7,387,200 VND'), not a net — Booking.com's commission is billed monthly")
    money = " ".join([g("notes"), g("COD"), g("prepaid")])
    if COLLECT_WORDS.search(money) and PREPAID_WORDS.search(money):
        errors.append(f"notes/COD: say both that the hotel collects ({COLLECT_WORDS.search(money).group(0)!r}) and "
                      f"that it is prepaid ({PREPAID_WORDS.search(money).group(0)!r}). One of them: the OTA notice's "
                      f"payment line decides; not stated → missing_info 'payment: prepaid or collect at hotel not "
                      f"stated' and the reply says nothing about what is left to pay")
    return errors


VN_SURNAMES = set("nguyen tran le pham hoang huynh phan vu vo dang bui do ho ngo duong ly truong dinh lam mai "
                  "trinh doan luong cao ha quach ta thai tang chau la luu ton kieu lai mac to au quan van thi minh anh "
                  "thanh ngoc huu duc quang tuan huong linh hai hung dung hoa lan phuong thu trang hien".split())


def _foreign_names(names):
    """True when the names hold a real name and not one Vietnamese name part (diacritics stripped)."""
    plain = "".join(c for c in unicodedata.normalize("NFD", names) if unicodedata.category(c) != "Mn")
    words = set(re.findall(r"[a-z]+", plain.lower().replace("đ", "d"))) - {"tba", "guest", "guests", "adult",
                                                                            "adults", "of", "child", "mr", "mrs", "ms"}
    return bool(words) and not words & VN_SURNAMES


def _blank(v):
    return not str(v if v is not None else "").strip()


def is_built(rec):
    """The build tool has been at this row: pdf_link filled (live sheet), or tracy_status Entered/Problem
    (SANDBOX, which still has the column)."""
    return bool(str(rec.get("pdf_link") or "").strip()) or str(rec.get("tracy_status") or "").strip() in BUILT_STATUSES


def nationality_problem(value):
    """None if every part is a full country name ('Vietnam', 'Vietnam; Russia'), else what to write instead."""
    for part in (p for p in re.split(r"\s*[;,/]\s*", str(value).strip()) if p):
        if not re.fullmatch(r"[A-Za-z]{2,3}", part):
            continue
        name = COUNTRY_CODES.get(part.upper())
        return (f"nationality: {part!r} — write the full country name" + (f" {name!r}" if name else ", e.g. 'Vietnam'")
                + " (the booking's nationality, else the passport; not given → blank and 'THIẾU: Country' in "
                  "transfer)")
    return None


def _date(v, fmt):
    try:
        return datetime.strptime(str(v).strip(), fmt)
    except ValueError:
        return None


def _named_ota(name):
    """An OTA of the channel-type list (Oh My Hotel, MG, Mytour…), its legal name included; not the B2B sites."""
    from . import payments
    words = f" {_norm(name or '')} "
    return canonical_company(name or "") in payments.OTA_COMPANIES or any(
        f" {k} " in words for k in payments._OTA_KEYS if k not in payments.B2B_KEYS)


# Dev, 2026-11-26 ("Rounding +4 — cái này sao lại ghi vào trong dòng surcharge amount" → "bỏ cái này đi"): the few
# đồng between rate × nights × rooms and the exact total are no longer written as "Rounding +4" in surcharge and +4
# in Surcharge amount (Tracy audit 29/10); a reader took it for a charge. total_vnd stays the exact total, the nightly
# rate is rounded, and the difference is left as it is (EZFOLIO's total may be those few đồng off).
ROUNDING_LINE = re.compile(r"\brounding(?:\s+adjustment)?\s*:?\s*([-+−]?)\s*(\d[\d.,]*)\s*(?:vnd|đ)?", re.I)


def rounding_slack(rooms, nights):
    """The most a rounded nightly rate can miss the exact total by: under 1 đồng per room-night, at least 10."""
    return max(10, rooms * nights)


def strip_rounding(rec):
    """Take a rounding line out of surcharge and its amount out of Surcharge amount (dev 26/11). Returns the
    amount taken out, or None when there was none. Other surcharge text and amounts stay."""
    text = str(rec.get("surcharge") or "")
    m = ROUNDING_LINE.search(text)
    if not m:
        return None
    diff = int(re.sub(r"\D", "", m.group(2))) * (-1 if m.group(1) in ("-", "−") else 1)
    rest = "; ".join(p.strip() for p in (text[:m.start()] + text[m.end():]).split(";") if p.strip())
    rec["surcharge"] = rest
    amount = str(rec.get("Surcharge amount") or "").strip()
    if re.fullmatch(r"-?\d+", amount):
        left = int(amount) - diff
        rec["Surcharge amount"] = str(left) if left else ""
    return diff


def check_row(rec, room_codes=None, earlier_arrivals=None):
    """(errors, warnings) for one row. Errors block the write; warnings are printed.
    earlier_arrivals: the arrival dates on the booking's rows already on the sheet (a CHANGE's past arrival is
    fine when it is one of them: a guest in house, a payment after the stay); None = not looked up."""
    errors, warnings = [], []
    g = lambda k: str(rec.get(k, "") if rec.get(k) is not None else "").strip()
    action = g("action")
    note = g("missing_info")
    built = is_built(rec)

    # 2026-10-22, row 79: only source_email "s", typed by hand. Not a booking; say so instead of 9 errors.
    filled = [k for k in rec if k != "_row" and g(k) and not (k == "tracy_status" and g(k) == "Pending")]
    if len(filled) <= 2:
        return ([f"row: only {len(filled)} cell(s) filled ({', '.join(filled) or 'none'}) — an accidental "
                 f"partial write, not a booking. Write the whole booking with sheet-append; a stray row "
                 f"already on the sheet goes to Karen to delete"], [])

    for k in ALWAYS:
        if k == "booking_ref" and g("channel_type") == "Direct":
            continue  # checked below: HAYA-D + number
        if k == "nationality" and _blank(rec.get(k)) and country_listed(g("transfer")):
            continue  # dev 13/11: not given, and listed as missing in AJ
        if _blank(rec.get(k)):
            errors.append(f"{k}: never blank" + {
                "guest_names": " (TBA if names not given)",
                "nationality": " — the booking's nationality, else the passport; neither gives it → leave it "
                               "blank and write 'THIẾU: Country' as the last line of transfer (column AJ). Never "
                               "guessed from the name (dev, 13/11)"}.get(k, ""))
    direct = g("channel_type") == "Direct"
    # dev 30/10 (live sheet row 2): a direct guest's booking_ref is HAYA-D + a running number, from direct-ref
    if direct and action == "NEW" and not built and not re.fullmatch(r"HAYA-D\d{3,}", g("booking_ref")):
        errors.append(f"booking_ref: a Direct booking's ref is HAYA-D + the next number ('HAYA-D012'), from "
                      f"direct-ref — not {g('booking_ref') or 'blank'}")
    if direct and g("company"):
        # 2026-10-22: row 57 had the guest's own name as company and "new company" in missing_info
        errors.append("company: blank for a Direct booking (an individual, no company); "
                      "the sender's name goes in contact_person")
    if direct and "new company" in note.lower():
        errors.append("missing_info: no 'new company' on a Direct booking — there is no company")
    if action in ("NEW", "CHANGE"):
        for k in REQUIRED_BOOKING_ROW:
            # Direct: company stays blank but is still named in missing_info — the sheet says never blank,
            # and which EZFOLIO account direct guests go under is Karen's to say.
            if _blank(rec.get(k)) and k not in note:
                errors.append(f"{k}: required on a {action} row. Fill it, or write "
                              f"'REQUIRED blank: {k} – <reason>' in missing_info")
        # dev 04/11, rows 1059, 1152, 1153: an email without a price is no reason for a blank rate
        priceable = not any(_blank(rec.get(k)) for k in ("room_code", "arrival", "departure"))
        if (priceable and _blank(rec.get("rate_per_night_vnd")) and not is_built(rec)
                and "fun and sun" not in str(rec.get("company")).lower() and "no rate table" not in note.lower()):
            errors.append("rate_per_night_vnd: the email gives no price, so it comes from the rate table "
                          "(booking-intake.md, Rates): TA and OTA quote, tour operator to-price, direct quote --channel "
                          "Direct. Blank only when no table has this room: 'REQUIRED blank: rate_per_night_vnd – no rate "
                          "table for <room>' in missing_info")
    if action in ("CHANGE", "CANCEL"):
        if _blank(rec.get("what_changed")):
            errors.append(f"what_changed: required for {action} (CANCEL: the reason)")
        if _blank(rec.get("ezfolio_group_code")) and "ezfolio_group_code" not in note:
            errors.append(f"ezfolio_group_code: required for {action}; if unknown, name it in missing_info")

    for k, allowed in ENUMS.items():
        if g(k) and g(k) not in allowed:
            errors.append(f"{k}: {g(k)!r} not allowed; use one of {list(allowed)}{ENUM_HINTS.get(k, '')}")
    for k, allowed in PREFIX_ENUMS.items():
        if g(k) and not g(k).startswith(allowed):
            errors.append(f"{k}: must start with {' or '.join(allowed)}")
    for k in DATES:
        # hold_until: an agency's time limit often has an hour ("07/10/2026 17:00"); dropping it would
        # make the hold look a day long. Arrival/departure are dates only.
        if g(k) and not _date(g(k), "%d/%m/%Y") and not (k == "hold_until" and _date(g(k), "%d/%m/%Y %H:%M")):
            errors.append(f"{k}: {g(k)!r} is not DD/MM/YYYY" + (" (or DD/MM/YYYY HH:MM)" if k == "hold_until" else ""))
    for k in DATETIMES:
        if g(k) and not _date(g(k), "%d/%m/%Y %H:%M"):
            errors.append(f"{k}: {g(k)!r} is not DD/MM/YYYY HH:MM (Vietnam time)")
    for k in INTEGERS:
        if g(k) and not g(k).isdigit():
            errors.append(f"{k}: {g(k)!r} must be a whole number")
    for k in AMOUNTS:
        if g(k) and not g(k).isdigit():
            errors.append(f"{k}: {g(k)!r} must be digits only, VND, no dots/commas (e.g. 2000000)")
    for k in SIGNED_AMOUNTS:
        if g(k) and not re.fullmatch(r"-?\d+", g(k)):
            errors.append(f"{k}: {g(k)!r} must be digits only, VND (e.g. 1050000)")

    a, d = _date(g("arrival"), "%d/%m/%Y"), _date(g("departure"), "%d/%m/%Y")
    if a and d:
        if d <= a:
            errors.append("departure: must be after arrival")
        elif g("nights").isdigit() and int(g("nights")) != (d - a).days:
            errors.append(f"nights: {g('nights')} but arrival→departure is {(d - a).days}")
    if g("children").isdigit():
        ages = [x for x in re.split(r"\s*;\s*", g("child_ages")) if x]
        if int(g("children")) and ages and len(ages) != int(g("children")):
            errors.append(f"child_ages: {len(ages)} ages for {g('children')} children")
        if int(g("children")) == 0 and ages:
            errors.append("child_ages: must be blank when children is 0")

    if g("room_code"):
        if room_codes is not None and g("room_code") not in room_codes:
            errors.append(f"room_code: {g('room_code')!r} is not on the Room codes tab; use one of {sorted(room_codes)}")
        from . import payments  # here, not at the top: payments imports this module
        online = payments.ota_company(g("company"))
        # dev 10/11, Ohmyhotel V26082610068H01: the backfill wrote Ohmyhotel as "TA", a CHANGE copied it, this
        # check then refused the booking's own TW-DLX and the row went in as DLX-SV. An online site sells TW-DLX.
        if g("room_code") in NEVER_FOR_AGENCIES and g("channel_type") in AGENCY_CHANNELS and not online:
            errors.append(f"room_code: {g('room_code')} is never sold to agencies")
    if action in ("NEW", "CHANGE", "CANCEL") and g("channel_type") == "TA" and _named_ota(g("company")):
        errors.append(f"channel_type: {g('company')} is an OTA (booking-intake.md, Channel type), not TA — the "
                      f"EZFOLIO backfill wrote some OTAs as TA; write OTA, and COD the OTA way")
    if re.search(r"https?://|AAMk", g("source_email") + " " + g("notes")):
        errors.append("source_email/notes: no links or email IDs")
    for k in NOT_EMI:
        # Once the build tool has set Entered/Problem its own cells are filled; a later sheet-update
        # (a payment slip) must still pass. intake_sheet refuses Emi writing tracy_status/pdf_link anyway.
        # A row read from the sheet carries _row; a row about to be written doesn't, so its pdf_link is Emi's.
        on_sheet = "_row" in rec or g("tracy_status") in BUILT_STATUSES
        if g(k) and not (k == "tracy_status" and g(k) == "Pending") and action == "NEW" and not on_sheet:
            errors.append(f"{k}: filled by the build tool, leave blank on a NEW row")

    # booking_ref as the live sheet writes it (dev, 30/10): the channel before each OTA number. Matching
    # (sheet-find, the duplicate check) goes by the numbers, so either email of a pair finds the booking.
    ref_bad = _ref_problems(g("booking_ref"), g("channel_type")) if g("booking_ref") else []
    if ref_bad and action == "NEW":
        msg = (f"booking_ref: {g('booking_ref')!r} has {' and '.join(ref_bad)}. Write it as the live sheet does, "
               f"the OTA's own number first, e.g. {REF_EXAMPLE}")
        if g("pdf_link") or built:
            # The confirmation record is keyed by booking_ref + row: renaming a built row could re-draft it.
            warnings.append(msg + " (row already built: leave it, Karen decides)")
        else:
            errors.append(msg)
    canon, extra = _match_company(g("company")) if g("company") and not direct else (None, "")
    if canon and g("company") != canon:
        warnings.append(f"company: {g('company')!r} is {canon!r} — write {canon!r}, one spelling per channel "
                        f"(the EZFOLIO name, Karen to confirm); a legal suffix (BV, Ltd) is dropped"
                        + (f", the office goes in notes item 1: '1. {canon} ({extra}) – Ref {g('booking_ref')}'"
                           if extra else ""))
    if canon == "SynXis":
        warnings.append("company: SynXis is the channel manager; write the OTA the notice names "
                        "(Booking.com, Expedia, Agoda…) and SynXis only if it names none")
    # 2026-10-22, row 63: "new company" on a Booking.com row. The named channels are already in EZFOLIO.
    if canon and re.search(r"\bnew company\b", note, re.I):
        errors.append(f"missing_info: no 'new company' — {canon} is a known channel already in EZFOLIO")

    if action in ("NEW", "CHANGE") and g("rate_source") in ("OTA net", "Booking.com guest total"):
        want = "Booking.com guest total" if canon == "Booking.com" else "OTA net"
        if g("rate_source") != want:
            errors.append(f"rate_source: {g('rate_source')!r} on a {g('company') or 'non-Booking.com'} row; write "
                          f"{want!r} (Booking.com pays the guest total, every other OTA the net)")
    # Dev, 2026-11-19 (rows 847, 1785-1786, 2089-2090, 2309-2310, 2326): Trip.com is paid by VCC, so the price is
    # the net on Trip.com's Ebooking voucher, what HAYA receives. SynXis's "Total Cost with Tax" is the price before
    # Trip.com's own promotions ("Pay Now & Save" -10% / -20%): 3,719,250 on the sheet against 3,347,324 received.
    if action in ("NEW", "CHANGE") and canon == "Trip.com":
        items = [x.strip() for x in g("notes").splitlines() if x.strip()]
        item6 = items[5] if len(items) == NOTES_ITEMS else g("notes")
        if not re.search(r"ebooking|provisional", item6, re.I):
            errors.append("notes: item 6 on a Trip.com row is the net on Trip.com's Ebooking voucher, what the VCC "
                          "pays ('Trip.com Ebooking net 1,673,662 × 2 nights × 1 room = 3,347,324 VND'), never "
                          "SynXis's Total Cost with Tax, which is before Pay Now & Save. No Ebooking voucher found "
                          "(mail-find <Trip.com number>) → the SynXis figure, item 6 'SynXis total, provisional, no "
                          "Trip.com Ebooking yet: …' and missing_info 'Trip.com Ebooking not received: price is "
                          "SynXis's, before Trip.com promotions'")
    received = _date(g("received_at"), "%d/%m/%Y %H:%M")
    if action in ("NEW", "CHANGE") and a and received and a.date() < received.date():
        # 2026-10-24, Footprint 211Q1126Y: "12 Nov" written as 12/11/2025
        wrong_year = (f"arrival: {g('arrival')} is before the email ({g('received_at')[:10]}). A date with no "
                      f"year is the next one after the email: check the year")
        if action == "NEW":
            errors.append(wrong_year)
        elif earlier_arrivals and g("arrival") not in earlier_arrivals:
            # audit 30/10 (F-04): an in-house guest's update or a payment after the stay keeps the booking's own
            # arrival; only a CHANGE that brings a new arrival in the past is a typo
            errors.append(wrong_year + f"; the booking's earlier rows arrive {', '.join(sorted(earlier_arrivals))}")
        elif not earlier_arrivals:
            warnings.append(wrong_year + " (fine for a guest in house or a payment after the stay)")
    if action in ("NEW", "CHANGE") and g("status") == "Tentative" and not g("hold_until"):
        warnings.append("status: Tentative is only for a hold the sender asked for, with its time limit in "
                        "hold_until; a booking request or voucher is Definite")
    # audit 30/10 (F-05, rows 302-303, 374): Indian guests on the TA card without the +20%
    if (action in ("NEW", "CHANGE") and not built and g("channel_type") == "TA" and g("rate_source") == "TA card"
            and g("nationality").upper() in ("IND", "INDIA", "INDIAN") and "20%" not in g("surcharge")
            and not re.search(r"indian|ấn độ|\+20%", note, re.I)):
        errors.append("rate_per_night_vnd: Indian guest on the TA card — the rate is the card rate +20% "
                      "(1,700,000 → 2,040,000) and surcharge says '+20% Indian guests (incl. in rate)'. If the "
                      "agency's rate or total leaves the +20% out, don't pick one: name it in missing_info "
                      "('rate: Indian +20% not in the agency's rate') for Karen (AGENTS rule 4)")
    # audit 30/10 (F-13, rows 373, 375): a non-blank missing_info stops the build; an inferred code is not missing
    if action in ("NEW", "CHANGE") and not built and re.search(r"nationality inferred", note, re.I):
        errors.append("missing_info: 'nationality inferred …' is not missing info (inferring from the name is step "
                      "3 of the rule) and it stops the build: take it out; say it in the scan report if needed")
    if action in ("NEW", "CHANGE") and not built and SOFT_GAPS.search(note):
        # dev 13/11: a gap the build can go on without is listed in transfer (AJ), not in missing_info
        errors.append(f"missing_info: {note!r} — a missing nationality, phone, flight or luggage count doesn't stop "
                      f"the build: take it out of missing_info and list it in transfer (column AJ) as one last line "
                      f"'THIẾU: Country; Số WhatsApp; …' (dev, 13/11). missing_info is only for what stops the build "
                      f"(REQUIRED blank, a rate for Karen, a new company)")
    if MISSING_LINE.search(g("transfer")) and not missing_listed(g("transfer")):
        errors.append("transfer: 'THIẾU:' with nothing after it — name what is missing, or drop the line")
    nat = nationality_problem(g("nationality")) if g("nationality") else None
    if nat:
        # rows written 29-30/10 carry a 3-letter code: a CHANGE copying it is not blocked
        (errors if action == "NEW" and not built else warnings).append(nat)

    if action in ("NEW", "CHANGE") and g("notes"):
        warnings += _notes_problems(rec, g)
    if not built and g("notes"):
        # Tracy 31/10, row 870: '1 adults' went into the EZFOLIO Notice
        for word in re.findall(r"\b1 (adults|children|rooms|nights|guests)\b", g("notes")):
            errors.append(f"notes: '1 {word}' — write '1 {word[:-3] if word == 'children' else word[:-1]}'")
        errors += _vat_line_problems(g)
    # Tracy 31/10, row 868: MG's "REMINDER - AGIN… does not have Hotel Confirmation" is MG's own chaser to enter
    # the confirmation number on its site, not a booking email (booking-intake.md, "One email, one set of rows")
    if action in ("NEW", "CHANGE") and re.match(r"\s*REMINDER\b.*Hotel Confirmation", g("source_email"), re.I):
        errors.append("source_email: an MG 'REMINDER - … does not have Hotel Confirmation' is no row — a report "
                      "line (the confirmation number goes in on MG's site); done <id> \"MG reminder\"")
    if g("nationality") == NATIONALITY_FALLBACK and not built and _foreign_names(g("guest_names")):
        # Tracy 31/10, rows 860-861: NISAR KHAN, HAROON OMAR went in as Vietnam; Rules tab: infer from the names
        errors.append(f"nationality: {NATIONALITY_FALLBACK} for {g('guest_names')!r} — no Vietnamese name in "
                        f"it, so Vietnam is a guess. The booking's nationality, the passport, or the guest's earlier "
                        f"rows; none → leave it blank and write 'THIẾU: Country' in transfer (column AJ). Never "
                        f"guessed from the name (dev, 13/11)")
    # dev 30/10: the live sheet writes COD with every row (645 of 818), as text
    if "COD" in rec and action in ("NEW", "CHANGE", "CANCEL") and not built and not g("COD"):
        # rows already on the sheet from before 30/10: a warning
        (warnings if "_row" in rec else errors).append(
                      "COD: never blank — the payment deadline as text (booking-intake.md, COD): OTA 'N/A (OTA "
                      "prepaid)' / 'N/A (Booking.com – card guarantee)'; TA '48h after confirmation is received "
                      "(deposit 50%); balance by DD/MM/YYYY'; CANCEL 'N/A (cancelled)'")
    elif ("COD" in rec and action in ("NEW", "CHANGE") and not built and "_row" not in rec
          and re.search(r"arrival\s*<\s*7\s*days", g("COD"), re.I)
          and _date(g("arrival"), "%d/%m/%Y") and _date(g("received_at"), "%d/%m/%Y %H:%M")
          and (_date(g("arrival"), "%d/%m/%Y") - _date(g("received_at"), "%d/%m/%Y %H:%M")).days >= 8):
        # Karen 23/12, RATG 32039: written 11/12 for a 22/12 arrival (11 days) as "Full payment … (arrival < 7 days)"
        errors.append(f"COD: {g('COD')!r} but arrival {g('arrival')} is more than 7 days after received_at "
                      f"{g('received_at')}: write the TA form '48h after confirmation is received (deposit 50%); "
                      f"balance by DD/MM/YYYY' (booking-intake.md, COD)")
    elif "COD" in rec and g("channel_type") == "OTA" and g("COD") and not g("COD").lower().startswith("n/a"):
        warnings.append(f"COD: {g('COD')!r} on an OTA row — the live sheet writes 'N/A (<how the OTA pays>)'")
    # dev 30/10 (comparison with the live sheet): CANCEL rows carry the 8 items too, the charge in item 6,
    # and nothing left to pay
    if action == "CANCEL" and not built:
        problems = _notes_problems(rec, g) if g("notes") else ["notes: a CANCEL row has the 8 items too"]
        lines = [x.strip() for x in g("notes").splitlines() if x.strip()]
        if not problems and not re.match(r"6\.\s+Cancellation charge", lines[5]):
            problems = ["notes: on a CANCEL row item 6 is '6. Cancellation charge (<policy>): <amount> VND — <days> "
                        "days before check-in, <rule>. Paid: <amount>.' (booking-intake.md)"]
        warnings += problems
        # dev 30/10: the live sheet's Cancellation Amount (never blank, 0 when free) and Cancellation Reason
        # (why + the date the notice came in, not the arrival date). Checked where the sheet has the columns.
        if "Cancellation Amount" in rec and not re.fullmatch(r"\d+", g("Cancellation Amount")):
            errors.append("Cancellation Amount: never blank on a CANCEL row — the charge for this row in VND "
                          "digits, 0 when free (cancel-fee prints it per row)")
        if "Cancellation Reason" in rec and not re.search(r"\b\d{2}/\d{2}/\d{4}\b", g("Cancellation Reason")):
            errors.append("Cancellation Reason: the reason and the date the cancellation notice came in, "
                          "'<reason> – notice DD/MM/YYYY' (not the arrival date)")
        if "COD" in rec and not g("COD").lower().startswith("n/a"):
            warnings.append("COD: a CANCEL row's COD is 'N/A (cancelled)'")
        if g("Remaining amount") not in ("", "0"):
            errors.append(f"Remaining amount: {g('Remaining amount')} on a CANCEL row — write 0 (nothing more to pay; "
                          "a charge goes in Cancellation Amount / notes item 6)")
    if action in ("NEW", "CHANGE") and not built and g("notes"):
        errors += _notice_problems(rec, g, canon)
    avg, rooms, nights, total = (g("Average rate per night after discount"), g("rooms"), g("nights"), g("total_vnd"))
    extra = g("Surcharge amount") or "0"
    if all(x.isdigit() for x in (avg, rooms, nights, total)) and re.fullmatch(r"-?\d+", extra):
        want = int(avg) * int(rooms) * int(nights) + int(extra)
        diff = int(total) - want
        if abs(diff) > rounding_slack(int(rooms), int(nights)):  # a few đồng is the rounded rate: left as it is
            plus = f" + surcharge {extra}" if extra != "0" else ""
            warnings.append(f"total_vnd: {total} ≠ {avg} × {rooms} rooms × {nights} nights{plus} = {want} "
                            f"({diff:+,d}): check the rate, rooms, nights and surcharges against the email")
    if action in ("NEW", "CHANGE") and not built and ROUNDING_LINE.search(g("surcharge")):
        errors.append("surcharge: no rounding line (dev 26/11): total_vnd is the exact total and the few đồng off "
                      "the rounded nightly rate are left as they are; take 'Rounding …' out of surcharge and its "
                      "amount out of Surcharge amount")
    return errors, warnings


# --- live descriptions from the sheet ---

def _tab(sheet, tab, a1):
    rng = urllib.parse.quote(f"'{tab}'!{a1}", safe="")
    return sheet.call("GET", f"{sheet.base}/values/{rng}").get("values", [])


def room_codes(sheet, prop="HAYA"):
    """{code: (EZFOLIO name, agency note)} from the Room codes tab; None if the tab can't be read."""
    try:
        rows = _tab(sheet, "Room codes", "A2:D100")
    except Exception:
        return None
    codes = {r[0].strip(): (r[1] if len(r) > 1 else "", r[3] if len(r) > 3 else "")
             for r in rows if r and r[0].strip() and (len(r) < 3 or r[2].strip() in ("", prop))}
    return codes or None


def rules(sheet):
    try:
        return [r[0] for r in _tab(sheet, "Rules", "A2:A100") if r and r[0].strip()]
    except Exception:
        return []


def instructions(sheet):
    """Row 2 of the intake tab: header name -> instruction."""
    row = sheet.call("GET", f"{sheet.base}/values/{sheet._range('2:2')}").get("values", [[]])[0]
    return {h: (row[i].strip() if i < len(row) else "") for i, h in enumerate(sheet.header)}


def level(col):
    if col in NOT_EMI:
        return "build tool"
    if col in PAYMENT:
        return "payment (later)"
    return "room_lines" if col in ROOM_LEVEL else "booking"


def template(sheet, action="NEW"):
    """Empty booking JSON with every column Emi fills, split the way sheet-append takes it."""
    cols = [h for h in sheet.header if level(h) in ("booking", "room_lines")]
    booking = {h: "" for h in cols if level(h) == "booking"}
    booking.update(action=action, property="HAYA", priority="Normal")
    if action in ("CHANGE", "CANCEL"):
        booking.update(ezfolio_group_code="", what_changed="")
    if action == "CHANGE":
        # audit 30/10 (F-08): a payment slip is a CHANGE row with the payment columns filled (schedule.md step 4)
        booking.update({h: "" for h in sheet.header if h in PAYMENT})
    line = {h: "" for h in cols if level(h) == "room_lines"}
    return {"booking": booking, "room_lines": [line]}
