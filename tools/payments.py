"""Which TA bookings owe money, which reminder is due, and which built bookings were never confirmed.

Karen, 2026-11-04: "Emi cũng đang không chase payment của khách nữa". The rules were written on 2026-10-08
(skills/confirmation-replies.md) but no command ever ran them, and job 2 was never switched on either.

The deposit clock starts when the confirmation really left sales@, so everything starts from the Sent mail: the first
message from the mailbox that carries the booking's group code. People also confirm from Outlook, so Emi's own draft
records aren't enough, and a code exists only once the booking is built, so no earlier mail can carry it.

Since 26/12 every built booking that still owes money is chased (rule()): TA by its deposit and balance, tour
operators by their contract's date, direct guests and companies before check-in. Never chased: OTAs and B2B sites
(VCC), Anex (credit after check-out), walk-ins.
"""
import re
import unicodedata
from datetime import date, datetime, time, timedelta, timezone

from . import intake_schema as schema
from . import operators
from .graph_mail import is_internal

VN = timezone(timedelta(hours=7))
DEPOSIT_HOURS = 48
REMIND_AT_HOURS = 40  # the deposit reminder goes 8 hours before the deadline
BALANCE_DAYS = 7      # balance due this many days before check-in; reminder the day before, from 09:00
FIRST_RUN_HOUR, LAST_RUN_HOUR = 7, 21  # the hourly check's window, Vietnam time
CONFIRM_FROM = date(2026, 10, 30)      # Emi's first day on the live sheet: older bookings were confirmed by hand
CHANGE_FROM = date(2026, 11, 5)        # changes built before this were confirmed by hand (dev, 05/11, Amara #30124)
# OTA bookings get no confirmation from here (Karen, 2026-11-14; the dev's 13/11 OTA confirmations lasted a day):
# the SynXis notice is answered by ota-note, a note saying which intake rows hold it.
SEARCH_TOP = 25


def _when(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(VN)


def _group(rows):
    return next((v for r in rows for v in (r.get("ezfolio_group_code"), r.get("Group code")) if (v or "").strip()), "")


def total_of(state):
    return sum(operators._amount(r.get("total_vnd")) for r in state)


def _item6(r):
    """Notes item 6 (how the price was worked out), or the whole notes when they aren't the 8 items."""
    items = [x.strip() for x in (r.get("notes") or "").splitlines() if x.strip()]
    return items[5] if len(items) == schema.NOTES_ITEMS else (r.get("notes") or "")


TRIPCOM_NET = re.compile(r"ebooking|\bVCC\b", re.I)  # "Trip.com Ebooking net …", "Trip.com VCC (hotel receives): …"


def _ebooking(rows):
    return bool(rows) and all(TRIPCOM_NET.search(_item6(r)) and not re.search(r"provisional", _item6(r), re.I)
                              for r in rows)


def tripcom_net_fix(ref, before, changed):
    """A Trip.com price brought down to the Ebooking net (dev, 2026-11-19: the VCC pays the net on Trip.com's Ebooking
    voucher; SynXis's figure is before Pay Now & Save). Not a rate move for Karen and no change to confirm: E-705–E-717
    (25/11) were eleven questions "rate changed solely to match the Trip.com VCC amount" on CHANGE rows 2703–2717,
    item 6 "Trip.com VCC (hotel receives): …". Only a cut, only when the new rows say Ebooking or VCC and the earlier
    ones didn't (a second cut on a figure already from the Ebooking voucher still goes to Karen)."""
    trip = any(schema.canonical_company(r.get("company")) == "Trip.com" for r in changed) or \
        re.search(r"trip\.?com", ref or "", re.I)
    return bool(trip) and total_of(changed) < total_of(before) and _ebooking(changed) and not _ebooking(before)


DATE_IN_CELL = re.compile(r"\d{1,2}/\d{1,2}/\d{2,4}")


def paid_cell(value):
    """Money in a Payment column, or 0. Odeon rows carry 'due 15/12/2026' there (OV613LLPX_11_1 row 1861, Odeon 716532
    row 269): the digits of a date are no payment (they read as 15,122,026 paid, dev 2026-12-23)."""
    s = str(value or "")
    return 0 if DATE_IN_CELL.search(s) or re.search(r"[a-z]{3,}", s.lower().replace("vnd", "")) else operators._amount(s)


def paid_of(hits, state):
    """What has been paid. The columns don't always say it on the latest rows (a CHANGE row with Payment 1 blank but
    Remaining halved, live row 1103), so: the most any one email's rows show as paid, or total − Remaining. Each
    email's own total − Remaining counts too: RHK BG15963 (07/11) paid 19,400,000 by 28/10 (rows 688–689, 40,200,000
    with 20,800,000 left), and the 04/11 change wrote Remaining on one room row only, so the latest rows alone said 0."""
    by_email, batches = {}, {}
    for r in hits:
        key = (r.get("action"), r.get("received_at"))
        by_email[key] = by_email.get(key, 0) + (paid_cell(r.get("Payment 1")) + paid_cell(r.get("Payment 2")))
        batches.setdefault(key, []).append(r)
    for (action, _), batch in batches.items():
        if action == "CANCEL" or not all(str(r.get("Remaining amount") or "").strip() for r in batch):
            continue  # a CANCEL row's Remaining is 0 with nothing paid
        by_email[(action, _)] = max(by_email[(action, _)], total_of(batch) - sum(
            operators._amount(r.get("Remaining amount")) for r in batch))
    paid = max(by_email.values(), default=0)
    left = [r.get("Remaining amount") for r in state]
    if left and all(str(x or "").strip() for x in left):
        paid = max(paid, total_of(state) - sum(operators._amount(x) for x in left))
    return min(paid, total_of(state))


BARE_DATE = re.compile(r"^(\d{2}/\d{2}/\d{4})(?: (\d{2}):(\d{2}))?$")
BALANCE_DATE = re.compile(r"balance[^;]*?(\d{2}/\d{2}/\d{4})", re.I)


# 'Deposit extended to 09/11/2026 17:00 (asked 07/11)', and the form written before deposit-extension existed:
# 'Deposit deadline extended to 12/11/2026 (agency request)' (Threeland 31-130127, 05/11), a date alone = 23:59.
EXTENDED = re.compile(r"^deposit (?:deadline )?extended to (\d{2}/\d{2}/\d{4})(?: (\d{2}):(\d{2}))?", re.I)
EXTEND_DAYS, EXTEND_HOUR = 2, 17


def extension_deadline(asked_at, wanted=None, current=None):
    """An agency asks to move its deposit deadline (dev, 2026-11-07): granted, no question to Karen. The new deadline
    is 17:00 two days after the day the request came (Sat 07/11 -> Mon 09/11 17:00), or the agency's own time when
    that is sooner. Never earlier than the deadline they already have. Returns (deadline, why)."""
    standard = datetime.combine(asked_at.date() + timedelta(days=EXTEND_DAYS), time(EXTEND_HOUR), tzinfo=VN)
    deadline, why = standard, f"17:00, {EXTEND_DAYS} days after the request ({asked_at:%d/%m})"
    if wanted is not None and asked_at < wanted < standard:
        deadline, why = wanted, "the time the agency asked for (sooner than the 2-day limit)"
    elif wanted is not None and wanted >= standard:
        why += f"; they asked for {wanted:%H:%M %d/%m/%Y}, later than the limit"
    if current is not None and current >= deadline:
        return current, f"their current deadline is already {current:%H:%M %d/%m/%Y}: nothing to move"
    return deadline, why


def fixed_deadline(cod):
    """A COD that is only a date ('06/11/2026', '17/10/2026 14:00'): the agreed deadline, not the 48-hour clock.
    Also an extension: 'Deposit extended to 09/11/2026 17:00 (asked 07/11); balance by 03/12/2026'."""
    cod = (cod or "").strip()
    m = EXTENDED.match(cod)
    if m:
        day = operators._date(m.group(1))
        clock = time(int(m.group(2)), int(m.group(3))) if m.group(2) else time(23, 59)
        return datetime.combine(day, clock, tzinfo=VN) if day else None
    m = BARE_DATE.match(cod)
    if not m:
        return None
    day = operators._date(m.group(1))
    if day is None:
        return None
    clock = time(int(m.group(2)), int(m.group(3))) if m.group(2) else time(23, 59)
    return datetime.combine(day, clock, tzinfo=VN)


def balance_date(cod, arrival):
    m = BALANCE_DATE.search(cod or "")
    return (operators._date(m.group(1)) if m else None) or arrival - timedelta(days=BALANCE_DAYS)


def lookahead(now):
    """After the last run of the day, a 40-hour mark falling overnight is drafted now: by morning it may be too late
    (confirmation-replies.md)."""
    if now.hour >= LAST_RUN_HOUR:
        return datetime.combine(now.date() + timedelta(days=1), time(FIRST_RUN_HOUR), tzinfo=VN) - now
    if now.hour < FIRST_RUN_HOUR:
        return datetime.combine(now.date(), time(FIRST_RUN_HOUR), tzinfo=VN) - now
    return timedelta()


def _addr(m):
    return ((m.get("from") or {}).get("emailAddress") or {}).get("address", "").lower()


def _text(full):
    return (full.get("body") or {}).get("content", "") or ""


def _list(recipients):
    return [r["emailAddress"]["address"] for r in recipients or [] if r.get("emailAddress", {}).get("address")]


REMINDER_SUBJECT = re.compile(r"payment\s+reminder|nhắc\s+thanh\s+toán", re.I)


def search_ours(mail, text, top=SEARCH_TOP):
    """What sales@ itself sent that names text: Sent Items only, where the mailbox can search it alone. A search of
    the whole mailbox for a group code is newest first, and mail that keeps naming the code (the hourly intake audit,
    from 18/11) pushed a confirmation sent weeks before out of the first 25 (dev, 2026-11-21, #30487)."""
    return (getattr(mail, "search_sent", None) or mail.search)(text, top=top)


def _sent_time(m):
    return m.get("sentDateTime") or m.get("receivedDateTime") or ""


def find_confirmation(mail, code, mailbox, parts=(), cache=None, slips=True):
    """{id, sent_at, to, cc, slips} for the first mail sales@ sent with this group code, or None. slips = what the
    agency has sent since with an attachment, which may be a payment the sheet doesn't show yet (slips=False: not
    looked for, the key is left out). The code may be only in the PDF (Anex 112970549, 04/11: the mail search finds it
    there, the body doesn't have it): then the mail must have an attachment and name the booking (parts = its
    reference numbers). cache: {group code: what was found}. The first confirmation never changes, so a code found
    once costs no mail call again (dev, 2026-11-21: payments-due took 36 s on the host, its shell call stops at 30 s)."""
    found = (cache or {}).get(code)
    if found is None:
        found = _first_confirmation(mail, code, mailbox, parts)
        if found is None:
            return None
        if cache is not None:
            cache[code] = found
    hit = dict(found, sent_at=_when(found["sent_at"]))
    if slips:
        hit["slips"] = slips_since(mail, code, mailbox, hit["sent_at"])
    return hit


def _first_confirmation(mail, code, mailbox, parts):
    # Greentours 0349-IN 1211 (15/11): its confirmation was never sent (held for the PDF's cancellation terms), but a
    # payment reminder carrying #31074 went on 14/11 and then counted as the confirmation, so a second one followed.
    ours = sorted((m for m in search_ours(mail, code)
                   if _addr(m) == mailbox.lower() and not REMINDER_SUBJECT.search(m.get("subject", ""))),
                  key=lambda m: (not m.get("hasAttachments"), _sent_time(m)))
    for m in ours:
        full = mail.get_message_bodies(m["id"])
        words = f"{m.get('subject', '')} {_text(full)}".lower()
        # code in the subject with the PDF on: AMARA 14-16/12 (#30124), whose ref has no number to match on (21/11)
        if code not in _text(full) and not (m.get("hasAttachments") and any(p in words for p in (*parts, code))):
            continue  # the number matched inside something else
        return {"id": m["id"], "sent_at": _sent_time(m),
                "to": [a for a in _list(full.get("toRecipients")) if not is_internal(a)],
                "cc": _list(full.get("ccRecipients"))}
    return None


def slips_since(mail, code, mailbox, sent):
    """Mail from outside with a file naming the group code, after the confirmation: maybe the payment."""
    return [x["id"] for x in mail.search(code, top=SEARCH_TOP)
            if (x.get("hasAttachments") or PAYMENT_DESK.search(_addr(x)))
            and not is_internal(_addr(x)) and _addr(x) != mailbox.lower() and _when(_sent_time(x)) > sent]


# Odeon's settlement comes from vietnampayment@odeontours.com as a table in the body, no file (18/12, 311,330,000)
PAYMENT_DESK = re.compile(r"^(?:[a-z]*payments?|[a-z]*accounts?)@", re.I)

# INTERLUX 32162 (17/12): the agency's card authorisation got a CHANGE row "charge pending"; front office swiped the card
# at 22:10 and a person sent "We have received the card authorization and successfully completed the charge" + the
# terminal receipt at 23:16 from sales@. Emi reads only the inbox, so no row got Payment 1 and job 3 listed the booking
# OVERDUE (dev, 23/12). What sales@ itself says it received or charged counts before any reminder.
OUR_PAID = re.compile(
    r"successfully (?:completed|processed) the (?:charge|payment)|completed the charge|terminal receipt"
    r"|(?:have|has) (?:successfully )?(?:received|charged) (?:your|the) (?:full |deposit |balance )?"
    r"(?:payment|deposit|balance|transfer|amount)|payment (?:has been|was) (?:received|charged)"
    r"|đã (?:nhận được|nhận|quẹt thẻ|thu) (?:đủ )?(?:khoản )?(?:thanh toán|tiền|cọc|tiền cọc)|quẹt thẻ thành công"
    r"|получили (?:вашу )?оплату|оплата получена", re.I)


def paid_in_our_mail(mail, code, mailbox, since):
    """[{id, sent_at}] of mail sales@ sent after `since` naming the group code and saying the money is in."""
    hits = []
    for m in search_ours(mail, code):
        if _addr(m) != mailbox.lower() or _when(_sent_time(m)) <= since:
            continue
        text = _text(mail.get_message_bodies(m["id"]))
        if code in text and OUR_PAID.search(text.split("From:")[0]):  # our own words, not the quoted thread
            hits.append({"id": m["id"], "sent_at": _when(_sent_time(m))})
    return hits


BACKFILL = "EXISTING BOOKING"
# The OTAs and B2B sites of the channel rule (MEMORY, 2026-10-09): paid by their own terms, never chased. The 05/11
# backfill wrote Ohmyhotel, MG, Mytour and Dida as "TA", and a CHANGE copies channel_type from the booking's rows.
OTA_COMPANIES = ("SynXis", "Agoda", "Expedia", "Trip.com", "Oh My Hotel", "MG", "MakeMyTrip", "Traveloka",
                 "Dida Travel", "Mytour", "VNTrip", "Booking.com")
# Karen via the dev, 2026-11-07, on draft #613 (Ohmyhotel V26062610072H01): "chase payment thì chỉ chase với công ty
# du lịch thôi. Các trang online không cần phải chase do có payment VCC rồi". The B2B sites of the stop-sell list
# (tools/stop_sales.py) and RezLive, which relays Ohmyhotel, pay by VCC too, even when a row calls them "TA".
B2B_KEYS = ("webbeds", "dotw", "hotelbeds", "hbx", "bedsonline", "tiket", "tiketcom", "rezlive", "travclan")
_OTA_KEYS = tuple(k for k, canon in schema._COMPANY_KEYS.items() if canon in OTA_COMPANIES) + B2B_KEYS


def ota_company(name):
    """An online site, never chased: 'MG', 'MY TOUR', 'CÔNG TY TNHH OHMYHOTEL&CO VN' (the name inside a legal name),
    'WebBeds FZ LLC' -> True. Only a travel company (TA) gets a payment reminder."""
    if schema.canonical_company(name or "") in OTA_COMPANIES:
        return True
    words = f" {schema._norm(name or '')} "
    return any(f" {k} " in words for k in _OTA_KEYS)


ODEON_DAYS = 10  # Odeon contract: 100% 10 days before check-in, the proforma's due date (tour-operators.md, step 5)


def odeon(head):
    """An Odeon booking, chased under its contract (Karen, 12/11: "100% before check-in"; built 23/12 after
    30971 / 29981 / 27813 sat unpaid on the sheet with nothing chased)."""
    return schema.canonical_company(head.get("company") or "") == "Odeon" or "odeon" in (head.get("company") or "").lower()


# The one payment line of a short-notice confirmation (email-templates.md, Short notice), and the wording people
# write: "please arrange full payment of VND 6,000,000 by 16:01 on 13/12/2026" (RATG 32039, 11/12),
# "Thanh toán 100% = … VND trước 16:01 ngày 13/12/2026".
FULL_LINE = re.compile(r"(?:full payment|100\s*%)[^\n<]{0,160}?(?:by|before|trước)\s+(\d{1,2}):(\d{2})\s+"
                       r"(?:on|ngày)\s+(\d{2}/\d{2}/\d{4})", re.I)


def full_payment_deadline(mail, sent, arrival):
    """The full-payment deadline the confirmation gave, else the template's: 48 h after it was sent, or 14:00 on the
    check-in day when that comes first."""
    try:
        text = re.sub(r"<[^>]+>", " ", _text(mail.get_message_bodies(sent["id"])))
    except Exception:  # noqa: BLE001 — the rule's deadline is still known
        text = ""
    m = FULL_LINE.search(text)
    if m and operators._date(m.group(3)):
        return datetime.combine(operators._date(m.group(3)), time(int(m.group(1)), int(m.group(2))), tzinfo=VN)
    return min(sent["sent_at"] + timedelta(hours=DEPOSIT_HOURS), datetime.combine(arrival, time(14), tzinfo=VN))


def own_state(rows, ref, parts_of):
    """The booking as Emi's own rows leave it, without the EZFOLIO backfill. The backfill of 05/11 19:46 (RER004,
    256 rows, action EXISTING BOOKING) has no COD and no payment columns: written after a booking's own rows it
    hid them (Mytour H6844730: NEW 'N/A (OTA prepaid)', then a backfill row 'TA'). [] when the backfill is all
    there is: a booking confirmed by hand months ago, whose payments the sheet never recorded (Ohmyhotel
    V26062610072H01, 07/11: a deposit reminder for a deadline of 29/06)."""
    mine = parts_of(ref)
    own = [r for r in rows if r.get("action") != BACKFILL and mine & parts_of(r.get("booking_ref"))]
    if not own:
        return []
    key = (own[-1].get("action"), own[-1].get("received_at"))
    state = []
    for r in reversed(own):
        if (r.get("action"), r.get("received_at")) != key:
            break
        state.insert(0, r)
    return state


# Who pays when (Karen 26/12, "Emi vẫn chưa hoàn thành việc chase payment"; the dev: "cho cả các case khác đi chứ đừng
# tôi bảo case nào mới sửa case đó"). Until then only TA and Odeon were chased; Azart Technologies #32275 / #32371
# (Direct, 132,200,000 owed, arriving 27/12 and 30/12), Odeon #28600 and Pegas #27570 (known only from the backfill)
# were skipped with no line at all, and each overdue booking got one reminder and then silence. Now every built booking
# that still owes money is chased. TA keeps its 48-hour deposit + 7-day balance; everyone else pays 100% by the date
# its contract gives (tour-operators.md, Payment dates); direct guests and companies before check-in
# (docs/rate-knowledge/direct.md). Never chased: OTAs and B2B sites (VCC), Anex (credit after check-out), walk-ins
# (they pay at the desk), a COD saying prepaid / card guarantee / paid in full.
DUE_DAYS = {"Odeon": 10, "Pegas": 7, "Crystal Bay": 3, "Selfie": 7}
TOUR_OPERATOR_DAYS = 7   # a tour operator without a payment date of its own
DIRECT_REMIND_DAYS = 3   # direct: 100% before check-in, the reminder 3 days before arrival
CREDIT_AFTER_STAY = ("Anex",)
REPEAT_EVERY = timedelta(hours=48)  # deadline passed and still nothing: another reminder every 48 hours …
MAX_REMINDERS = 3                   # … up to 3 in all, then OVERDUE for Karen (call the agency, release)
NOT_OWED_COD = re.compile(r"prepaid|card guarantee|paid in full|cancel", re.I)


def rule(head):
    """How a booking is chased: ('TA', None, None), (party, days before arrival the money is due, days before that
    date the reminder goes), or None (never chased)."""
    company = head.get("company") or ""
    channel = (head.get("channel_type") or "").strip()
    canon = schema.canonical_company(company) or ""
    if ota_company(company) or channel == "OTA":
        return None
    if canon in CREDIT_AFTER_STAY or any(f" {c.lower()} " in f" {company.lower()} " for c in CREDIT_AFTER_STAY):
        return None
    if "walk" in company.lower() or "walk" in channel.lower():
        return None
    if odeon(head):
        return ("Odeon", DUE_DAYS["Odeon"], 1)
    if canon in DUE_DAYS:
        return (canon, DUE_DAYS[canon], 1)
    if channel == "TA":
        return ("TA", None, None)
    if channel.startswith("Tour operator"):
        return (canon or company.strip() or "Tour operator", TOUR_OPERATOR_DAYS, 1)
    return ("Direct", 0, DIRECT_REMIND_DAYS)


def due(rows, state_of, parts_of, mail, st, mailbox, now, cache=None):
    """Sorted by arrival. remind: reminders to draft now. slip: looks paid (or a backfill booking with no payment record
    on the sheet), read it first. no_confirmation: built, but no mail with the group code. no_address: due, but no
    address to send the reminder to. overdue: deadline passed, its reminders went (the next one's time, or all 3 went).
    unsent: the last reminder still sits in Drafts. paid_unsent: a reminder in Drafts for a booking paid since.
    paid_no_row: sales@'s own mail says it is paid. cache: the confirmations already found (find_confirmation)."""
    out = {"remind": [], "slip": [], "no_confirmation": [], "no_address": [], "overdue": [], "unsent": [],
           "short_notice": [], "paid_unsent": [], "paid_no_row": [], "backfill": []}
    soon = now + lookahead(now)
    # A CHANGE written with the group code as its ref (06–07/11, before sheet-append rewrote it) split a booking in
    # two: "30124" (row 1662, 07/11 14:15, deposit 800,000 open) is the older half of "AMARA 14-16/12" (row 1671,
    # 07/11 18:02, deposit paid, balance due 07/12), and was reported OVERDUE (dev, 2026-11-21). The booking under its
    # own ref is the one chased.
    named_refs = {}
    for r in rows:
        ref = (r.get("booking_ref") or "").strip()
        for c in _codes(r):
            if ref and ref != c:
                named_refs.setdefault(c, set()).add(ref)
    for state in operators.bookings(rows, state_of):
        ref = (state[0].get("booking_ref") or "").strip()
        if ref in named_refs and any(ref in _codes(r) for r in state):
            continue  # the group code as a ref: the same booking is chased under its own ref
        backfill = False
        if any(r.get("action") == BACKFILL for r in state):
            own = own_state(rows, ref, parts_of)
            # known only from the EZFOLIO backfill (no COD, no payment columns): chased all the same (Odeon #28600,
            # Pegas #27570, 26/12), but read first, since a payment may have come before the sheet existed
            state, backfill = (own, False) if own else (state, True)
        head = state[0]
        ref = (head.get("booking_ref") or "").strip()
        arrival = operators._date(head.get("arrival"))
        how = rule(head)
        if how is None or operators.cancelled(state) or not arrival or arrival <= now.date():
            continue
        if (head.get("status") or "").strip() == "Tentative":
            continue
        mine = parts_of(ref)
        hits = [r for r in rows if mine & parts_of(r.get("booking_ref"))]
        code, total = _group(hits), total_of(state)
        if not code or not total or not any((r.get("pdf_link") or "").strip() for r in hits):
            continue  # not built: nobody has been told to pay yet
        paid = paid_of(hits, state)
        item = {"ref": ref, "row": head["_row"], "company": head.get("company", ""), "group": code, "total": total,
                "paid": paid, "arrival": arrival, "cod": head.get("COD", ""), "backfill": backfill, "party": how[0]}
        if paid >= total:
            _flag_paid(st, mail, item, "deposit", out)
            _flag_paid(st, mail, item, "balance", out)
            continue
        cod = (head.get("COD") or "").strip()
        if NOT_OWED_COD.search(cod):
            continue
        if how[0] == "TA" and backfill:
            how = ("TA", BALANCE_DAYS, 1)  # the deposit's 48 hours are long gone: the balance, 100% of what is open
        if how[0] != "TA" or backfill:
            _contract_due(st, mail, item, code, mine, mailbox, now, soon, paid, total, arrival, how, head, cache, out)
            continue
        full = cod.lower().startswith("full payment")
        fixed = fixed_deadline(cod)
        half = (total + 1) // 2
        if paid >= half and not full:
            _flag_paid(st, mail, item, "deposit", out)
        balance_day = balance_date(cod, arrival)
        balance_from = datetime.combine(balance_day - timedelta(days=1), time(9), tzinfo=VN)
        if soon >= balance_from:
            which = "balance"
        elif paid < half or full:
            which = "deposit"
        else:
            continue
        # its confirmation is held or still waits for the PDF: not sent. Said so: the report read "no mail from sales@
        # has the group code" for AMARA 14-16/12 (#30124), whose confirmation went on 21/10 (dev, 2026-11-21)
        if ref in st.data["confirmation_holds"]:
            out["no_confirmation"].append(dict(item, why=f"confirmation held ({st.data['confirmation_holds'][ref].get('reason', 'no reason kept')}): job 2 and Karen settle it"))
            continue
        waiting = [d for (r, _), d in st.awaiting_pdf().items() if r == ref]
        if waiting:
            n = st.review_by_draft(waiting[0])
            out["no_confirmation"].append(dict(item, why=f"confirmation draft #{n} still waits for its PDF (job 2 attaches it)"))
            continue
        sent = find_confirmation(mail, code, mailbox, mine, cache=cache, slips=False)
        if sent is None:
            out["no_confirmation"].append(item)
            continue
        # dev, 2026-11-27 (Travel Concierge 2825005, 05/12, confirmed 27/11 14:05): booked 8-9 days ahead, the
        # 48-hour deposit deadline (29/11) fell after the balance date (28/11), and 58 minutes after the confirmation
        # the balance reminder asked for 100% by 28/11. Such a booking is short notice, like one inside 7 days: its
        # confirmation asks the full amount by the deposit deadline, and that is what is chased (Karen 23/12).
        deposit_due = fixed or sent["sent_at"] + timedelta(hours=DEPOSIT_HOURS)
        if full or (paid < half and deposit_due.date() >= balance_day):
            # Karen 23/12 (RATG 32039, Tripmila 32214): a short-notice confirmation already gives one deadline for the
            # full amount (email-templates.md, Short notice); "Karen sets the date" left them unchased. That deadline
            # is chased like a deposit, at its 40-hour mark: the whole amount still open.
            deadline = fixed or full_payment_deadline(mail, sent, arrival)
            if soon < deadline - timedelta(hours=DEPOSIT_HOURS - REMIND_AT_HOURS):
                continue
            item.update(which="deposit", full=True, amount=total - paid, passed=now > deadline, sent=sent,
                        deadline=f"{deadline:%H:%M} on {deadline:%d/%m/%Y}, Vietnam time (UTC+7)")
            _place(st, mail, item, code, mailbox, out, cache, now)
            continue
        if which == "deposit":
            deadline = fixed or sent["sent_at"] + timedelta(hours=DEPOSIT_HOURS)
            if soon < deadline - timedelta(hours=DEPOSIT_HOURS - REMIND_AT_HOURS):
                continue
            passed = now > deadline
            words = f"{deadline:%H:%M} on {deadline:%d/%m/%Y}, Vietnam time (UTC+7)"
            amount = half - paid
        else:
            passed = now.date() > balance_day
            words = f"before {balance_day:%d/%m/%Y}"
            amount = total - paid
        item.update(which=which, amount=amount, deadline=words, passed=passed, sent=sent)
        _place(st, mail, item, code, mailbox, out, cache, now)
    for bucket in out.values():
        bucket.sort(key=lambda i: i["arrival"])
    return out


def _still_in_drafts(st, mail, entry):
    """The last reminder never left: a Telegram draft nobody accepted, or an auto-send held in Drafts."""
    draft = str(entry.get("draft_id") or "")
    n = st.review_by_draft(draft)
    if n is not None and st.data["reviews"][n].get("status") == "denied":
        return False  # a person turned it down: not waiting in Drafts
    if draft.startswith("pending-"):
        return True
    try:
        return mail.get_draft(draft) is not None
    except Exception:  # noqa: BLE001 — can't tell: not counted as unsent, the next run looks again
        return False


def _place(st, mail, item, code, mailbox, out, cache=None, now=None):
    """A reminder due now. Before anything: sales@'s own mail saying the money is in (INTERLUX 32162) → paid_no_row.
    A reminder already went for this deadline: nothing before the deadline; after it, another every 48 hours up to 3
    (Karen 26/12: one reminder then "report to Karen" left Footprint 30821 unchased from 06/11), and an unsent one in
    Drafts is listed, never doubled. Then read first when a slip may be in (or the sheet has no payment record), else
    remind."""
    ours = _ours_paid(st, mail, item, code, mailbox, cache, now)
    if ours:
        out["paid_no_row"].append(dict(item, ours=ours))
        return
    sent = item["sent"]
    since = sent["sent_at"]
    entry = st.data["reminders"].get(f"{item['ref']}|{item['which']}")
    if entry:
        if not item["passed"]:
            return
        n, last = entry.get("count", 1), _when(entry["drafted_at"])
        if _still_in_drafts(st, mail, entry):
            out["unsent"].append(dict(item, reminders=n, last=last, review=st.review_by_draft(entry["draft_id"])))
            return
        if n >= MAX_REMINDERS or (now and now - last < REPEAT_EVERY):
            out["overdue"].append(dict(item, reminders=n, last=last,
                                       next_at=None if n >= MAX_REMINDERS else last + REPEAT_EVERY))
            return
        item["repeat"], item["last"] = n + 1, last
        since = max(since, last)
    sent["slips"] = slips_since(mail, code, mailbox, since)  # only for a reminder about to go
    out["slip" if sent["slips"] or item.get("backfill") else "remind"].append(item)


OWN_MAIL_EVERY = timedelta(hours=6)


def _ours_paid(st, mail, item, code, mailbox, cache, now):
    """paid_in_our_mail, always before a reminder goes; for an overdue booking (its reminder went) at most every 6 h,
    the answer kept in the cache (payments-due must stay under the shell call's 30 s, 21/11)."""
    key = f"ours-paid:{code}"
    seen = (cache or {}).get(key)
    overdue = st.reminder_drafted(item["ref"], item["which"])
    if overdue and seen and now and (seen["hits"] or now - _when(seen["at"]) < OWN_MAIL_EVERY):
        return [dict(h, sent_at=_when(h["sent_at"])) for h in seen["hits"]]
    hits = paid_in_our_mail(mail, code, mailbox, item["sent"]["sent_at"])
    if cache is not None and now:
        cache[key] = {"at": now.isoformat(), "hits": [dict(h, sent_at=h["sent_at"].isoformat()) for h in hits]}
    return hits


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def booking_address(mail, head, party, ref, code):
    """Where a reminder goes when sales@ never mailed the group code (a booking from before the sheet, one Karen gave
    in chat): the operator's own desk (operators.py), else the email on the booking's row. A new email, `about` = the
    newest mail naming the booking (the draft's source), else 'none'. None when there is no address."""
    op = operators.OPERATORS.get(party) or {}
    to = list(op.get("confirm_to") or op.get("reply_to") or op.get("invoice_to") or ())
    if not to:
        to = [a for a in EMAIL.findall(head.get("company_email") or "")
              if not is_internal(a) and not re.search(r"no-?reply", a, re.I)][:2]
    if not to:
        return None
    about = "none"
    try:
        found = mail.search(ref, top=5) or mail.search(code, top=5)
        about = found[0]["id"] if found else "none"
    except Exception:  # noqa: BLE001 — the source is only for the record
        pass
    got = operators._date((head.get("received_at") or "").split(" ")[0])
    since = datetime.combine(got, time(0), tzinfo=VN) if got else datetime(2026, 10, 1, tzinfo=VN)
    return {"id": about, "sent_at": since, "to": to[:1], "cc": to[1:], "new": True}


def _contract_due(st, mail, item, code, mine, mailbox, now, soon, paid, total, arrival, how, head, cache, out):
    """100% by a fixed day before arrival (Odeon 10, Pegas 7, Selfie 7, Crystal Bay 3, other tour operators 7, direct
    on the day: tour-operators.md, direct.md), reminded from 09:00 `ahead` days before it: on our confirmation's thread,
    or a new email to the operator's desk / the booking's email when sales@ never mailed the group code."""
    party, days, ahead = how
    due_day = arrival - timedelta(days=days)
    if soon < datetime.combine(due_day - timedelta(days=ahead), time(9), tzinfo=VN):
        return
    if item["ref"] in st.data["confirmation_holds"]:
        out["no_confirmation"].append(dict(item, why="confirmation held: job 2 and Karen settle it"))
        return
    sent = find_confirmation(mail, code, mailbox, mine, cache=cache, slips=False)
    if sent is None:
        sent = booking_address(mail, head, party, item["ref"], code)
    if sent is None:
        out["no_address"].append(dict(item, why=f"{party}: no mail from sales@ with the group code and no email on "
                                                f"the row; a person chases by phone / WhatsApp"))
        return
    deadline = f"before check-in on {arrival:%d/%m/%Y}" if days == 0 else f"before {due_day:%d/%m/%Y}"
    item.update(which="balance", odeon=party == "Odeon", amount=total - paid, deadline=deadline,
                passed=now.date() > due_day if days else False, sent=sent)
    _place(st, mail, item, code, mailbox, out, cache, now)


def _flag_paid(st, mail, item, which, out):
    """confirmation-replies.md: a slip has arrived and the reminder is still unsent → flag it for deletion."""
    entry = st.data["reminders"].get(f"{item['ref']}|{which}")
    if not entry or str(entry["draft_id"]).startswith("pending-") or mail.get_draft(entry["draft_id"]) is None:
        return
    out["paid_unsent"].append(dict(item, which=which, review=st.review_by_draft(entry["draft_id"])))


def _rooms(batch):
    """What a confirmation states: dates, room types and the total. A payment or a name changes none of these."""
    rooms = sorted((r.get("room_code") or "", r.get("rooms") or "") for r in batch if (r.get("rooms") or "") != "0")
    return batch[0].get("arrival"), batch[0].get("departure"), rooms, total_of(batch)


# Words in guest_names that aren't a name: titles, placeholders.
NOT_A_NAME = {"mr", "mrs", "ms", "miss", "mstr", "master", "dr", "chd", "child", "inf", "infant", "tba", "tbc", "tbu",
              "and", "va", "other", "others", "guest", "guests", "pax"}
PAYMENT_COLUMNS = ("Payment 1", "Payment 1 date + time", "Payment 2", "Payment 2 date + time")


def _plain(text):
    t = unicodedata.normalize("NFKD", (text or "").lower().replace("đ", "d"))
    return "".join(c for c in t if not unicodedata.combining(c))


def _names(batch):
    """The guests' names as a set of words: 'MR.PERIC/DRAGAN' = 'Dragan Peric', 'Lê' = 'Le'."""
    return {w for r in batch for w in re.findall(r"[a-z]+", _plain(r.get("guest_names")))
            if len(w) > 1 and w not in NOT_A_NAME}


def _pax(batch):
    if any(not (r.get("adults") or "").strip() for r in batch):
        return None  # a backfilled row without pax: unknown, not a change
    return sorted((r.get("room_code") or "", operators._amount(r.get("adults")), operators._amount(r.get("children")))
                  for r in batch)


def _meals(batch):
    meals = {(r.get("meal_plan") or "").strip().upper() for r in batch}
    return None if "" in meals else meals


def _paid(batch):
    return sorted(tuple((r.get(c) or "").strip() for c in PAYMENT_COLUMNS) for r in batch)


def _rooms_only(batch):
    return _rooms(batch)[:3]  # dates and rooms, without the total


def booking_changed(before, batch):
    """Did this email change what the agency booked: dates, rooms or total; or, with a payment left alone, the guests'
    names (dev 07/11: Ohmyhotel #27984, Mekong MVN29835, a name change built and never answered), pax or meal plan.
    Names given for a 'TBA' booking or added to a rooming list are not a change: the reply to those is job 1's."""
    if _rooms(batch) != _rooms(before):
        return True
    if _paid(batch) != _paid(before):
        return False  # a payment email; it was answered with the slip thank-you in job 1
    old, new = _names(before), _names(batch)
    if old and new and not old <= new:
        return True
    return any(a is not None and b is not None and a != b
               for a, b in ((f(before), f(batch)) for f in (_pax, _meals)))


def _batches(hits):
    batches = []
    for r in hits:
        key = (r.get("action"), r.get("received_at"))
        if batches and batches[-1][0] == key:
            batches[-1][1].append(r)
        else:
            batches.append((key, [r]))
    return batches


def last_change_pair(hits):
    """(rows before, rows of the last email that changed the booking), or (None, None). Each email writes the whole
    booking, so comparing one email's rows with the one before shows what really changed."""
    found = (None, None)
    batches = _batches(hits)
    for (_, before), (key, batch) in zip(batches, batches[1:]):
        if key[0] == "CHANGE" and booking_changed(before, batch):
            found = (before, batch)
    return found


def last_change(hits):
    """The rows of the last email that changed the booking (booking_changed); None if nothing did."""
    return last_change_pair(hits)[1]


# An OTA confirms its own guests; a person at a B2B or bed bank (Ohmyhotel's operations desk, WebBeds) who asked for a
# change waits for our answer. Guest relay addresses, robots and a guest's own mailbox are not that.
NOT_AN_AGENCY = re.compile(r"no-?reply|do-?not-?reply|notification|robot|@guest\.booking\.com|messaging|"
                           r"@(gmail|yahoo|hotmail|outlook|icloud|live|qq|163|mail|yandex)\.", re.I)


def asked_by_agency(batch):
    sender = (batch[0].get("company_email") or "").strip()
    return "@" in sender and not NOT_AN_AGENCY.search(sender)


def _codes(r):
    return {(r.get(c) or "").strip() for c in ("ezfolio_group_code", "Group code")} - {""}


def confirmed_since(mail, code, mailbox, since):
    """A mail from sales@ to the agency with an attachment since the change was built: Emi's draft sent, or a person's.
    Slips forwarded to accounting carry the code and a file too, so only mail to outside counts."""
    for m in search_ours(mail, code):
        when = m.get("sentDateTime") or m.get("receivedDateTime") or ""
        if _addr(m) != mailbox.lower() or not m.get("hasAttachments") or _when(when) < since:
            continue
        if any(not is_internal(a) for a in _list(mail.get_message_bodies(m["id"]).get("toRecipients"))):
            return True
    return False


# 'existing' (dev, 2026-11-12, Odeon V9SLHPMH5_11_1 row 1738): front office made the group by hand, the build tool
# found it and pasted its PDF (30948.pdf, matching the row). Built all the same.
BUILT_STATUSES = ("done", "existing")


def built_at(batch):
    """When the build tool finished these rows (the sheet's time is Vietnam time). None until every row is done with
    its PDF. The PDF keeps its Drive link when it is remade, so ez_processed_at is the signal, not the link."""
    if any(r.get("ez_status") not in BUILT_STATUSES or not (r.get("pdf_link") or "").strip() for r in batch):
        return None
    try:
        return datetime.fromisoformat(max(r.get("ez_processed_at") or "" for r in batch)[:19]).replace(tzinfo=VN)
    except ValueError:
        return None


def _held(st, ref, row):
    """Job 2 stopped on this PDF (a mismatch, an invoice awaited) and told Karen: not every hour. A remade PDF has the
    same link and a new ez_processed_at."""
    hold = st.data["confirmation_holds"].get(ref)
    processed = row.get("ez_processed_at", "")
    return bool(hold) and hold.get("pdf_link") == row.get("pdf_link") and hold.get("processed", processed) == processed


def since_rebook(hits):
    """The booking's rows from its last rebuild on: a NEW written after a CANCEL of the same ref starts it again
    (dev, 2026-11-12, Pegas 11131133: QPL on request declined and cancelled in EZFOLIO, TPL booked again in the
    allotment under the same number). The cancelled group, its CHANGE rows and its confirmations are history."""
    start = 0
    for i, r in enumerate(hits):
        if r.get("action") == "NEW" and any(h.get("action") == "CANCEL" for h in hits[:i]):
            if i == 0 or hits[i - 1].get("action") != "NEW" or hits[i - 1].get("received_at") != r.get("received_at"):
                start = i
    return hits[start:]


def needs_confirmation(rows, state_of, parts_of, mail, st, mailbox, today):
    """Bookings built since Emi went live that sales@ hasn't confirmed: a NEW never confirmed, one line on its NEW row,
    or a change of dates, rooms or total built and not yet confirmed, one line on the change's first row (dev, 05/11:
    the reply to a change is the new confirmation with the PDF). OTA: only a change a person at the agency asked for
    (the dev's 13/11 OTA confirmations ended on 14/11: Karen wants only the intake note on the SynXis notice)."""
    drafted = st.confirmation_drafted()
    done = {ref for ref, _ in drafted}
    waiting_refs = {ref for ref, _ in st.awaiting_pdf()}
    out, groups_seen = [], set()
    for state in operators.bookings(rows, state_of):
        head = state[0]
        ref = (head.get("booking_ref") or "").strip()
        channel = head.get("channel_type") or ""
        arrival = operators._date(head.get("arrival"))
        ota = channel == "OTA"
        if not (ota or channel in ("TA", "Direct") or channel.startswith("Tour operator")) or operators.cancelled(state):
            continue
        # a confirmation already drafted before the PDF is finished even when the guest has arrived meanwhile (dev,
        # 2026-11-12, Odeon V9SLHPMH5_11_1: booked and arriving 09/11, its draft sat without the PDF)
        if not arrival or (arrival < today and ref not in waiting_refs):
            continue
        mine = parts_of(ref)
        hits = since_rebook([r for r in rows if mine & parts_of(r.get("booking_ref"))])
        rebooked = bool(hits) and any(r.get("action") == "CANCEL" for r in rows
                                      if mine & parts_of(r.get("booking_ref")) and r["_row"] < hits[0]["_row"])
        code = _group(hits)
        if code:
            # Ohmyhotel #27984 (06/11): the name change went on the sheet under the group code as its ref, the
            # booking under the OTA number; both are one booking.
            mine_rows = {r["_row"] for r in hits}
            hits = [r for r in rows if r["_row"] in mine_rows or (code in _codes(r) and r["_row"] >= hits[0]["_row"])]
            if code in groups_seen:
                continue
            groups_seen.add(code)
        before, changed = last_change_pair(hits)
        if changed and code:
            since = built_at(changed)
            first = changed[0]
            if ota and not asked_by_agency(changed):
                continue  # Karen 14/11: an OTA notice gets its intake note, not a confirmation
            if (since and since.date() >= CHANGE_FROM and not _held(st, ref, first)
                    and not any(row == r["_row"] for _, row in drafted for r in changed)
                    and not confirmed_since(mail, code, mailbox, since)):
                item = {"ref": ref, "row": first["_row"], "company": head.get("company", ""), "group": code,
                        "arrival": arrival, "subject": first.get("source_email", ""), "channel": channel,
                        "rows": [r["_row"] for r in changed], "total": total_of(changed),
                        "change": first.get("what_changed", "")}
                if _rooms_only(changed) == _rooms_only(before) and total_of(before) and total_of(changed) and \
                        total_of(changed) != total_of(before):
                    # Ohmyhotel #27984: a name change carried a provisional TA-card rate and the build tool put it
                    # into EZFOLIO, 1,487,500 -> 1,900,000. The PDF then matches the wrong row.
                    if tripcom_net_fix(ref, before, changed):
                        continue  # our own correction to what the VCC pays: nothing to confirm, nothing to ask
                    item["rate_moved"] = (total_of(before), total_of(changed))
                out.append(item)
            continue  # changed since the NEW: its first confirmation is not what is owed
        if not total_of(state):
            continue
        if ref in done and not rebooked:
            continue
        if rebooked and any(d == ref and row >= hits[0]["_row"] for d, row in drafted):
            continue  # the rebuilt booking's own confirmation; the cancelled group's ones don't count
        new = next((r for r in hits if r.get("action") == "NEW" and (r.get("pdf_link") or "").strip()), None)
        if new is None:
            continue
        received = operators._date((new.get("received_at") or "").split(" ")[0])
        if ota or not code or not received or received < CONFIRM_FROM or _held(st, ref, new):
            continue
        if find_confirmation(mail, code, mailbox, mine) is None:
            out.append({"ref": ref, "row": new["_row"], "company": head.get("company", ""), "group": code,
                        "arrival": arrival, "subject": new.get("source_email", ""), "channel": channel,
                        "rows": [r["_row"] for r in state], "total": total_of(state)})
    waiting = st.awaiting_pdf()
    for i in out:
        # a confirmation drafted before the PDF (dev, 07/11): job 2 puts the PDF on it, no second draft
        draft = next((d for (ref, row), d in waiting.items() if ref == i["ref"] and row in i["rows"]), None)
        if draft is None:
            # the build tool inserts rows above, so the row the draft was written on may have moved: the same booking
            # with one waiting draft is that draft (a second confirmation draft would be refused anyway)
            same = [d for (ref, _), d in waiting.items() if ref == i["ref"]]
            draft = same[0] if len(same) == 1 else None
        if draft:
            i["attach"] = st.review_by_draft(draft)
    return sorted(out, key=lambda i: i["arrival"])


def money(n):
    return f"{n:,.0f}"


def _safe(ref):
    return re.sub(r"[^A-Za-z0-9_-]+", "-", ref).strip("-")[:40]


def render(result, now):
    r = result
    out = [f"PAYMENTS {now:%d/%m/%Y %H:%M}: {len(r['remind'])} reminder(s) to draft, {len(r['slip'])} to read first, "
           f"{len(r['overdue'])} overdue after their reminder, {len(r.get('unsent', []))} reminder(s) still unsent in Drafts, "
           f"{len(r.get('no_address', []))} with no address, {len(r['paid_no_row'])} paid in our own mail with no row"]
    for label, bucket in (("REMIND", r["remind"]), ("READ FIRST", r["slip"])):
        for i in bucket:
            s = i["sent"]
            late = " LATE: deadline already passed, the reminder never went" if i["passed"] and not i.get("repeat") else ""
            if i.get("repeat"):
                late += (f" | REPEAT {i['repeat']} of {MAX_REMINDERS}: deadline passed, the last reminder went "
                         f"{i['last']:%d/%m %H:%M} and nothing came: a follow-up, email-templates.md 4a Follow-up")
            if i.get("full"):
                late += (" | FULL PAYMENT: the confirmation asked 100% by this deadline: the reminder asks the whole "
                         "amount due (100%), email-templates.md 4a")
            if i.get("odeon"):
                late += (" | ODEON: 100% under the contract, due 10 days before check-in (proforma HAYA - "
                         f"{i['group']}); English, no bank block change, email-templates.md 4a Odeon")
            elif i.get("party") not in (None, "TA"):
                late += (f" | {i['party'].upper()}: 100% of what is open, " + ("before check-in (direct)" if
                         i["party"] == "Direct" else "under its contract") + ", email-templates.md 4a")
            if i.get("backfill"):
                late += (" | BACKFILL: the sheet has no payment record for this booking: mail-find "
                         f"{i['group']} and mail-find {i['ref']} first; a payment found → its CHANGE row, no reminder")
            kind = f"{i['which']}_reminder"
            when = ("no mail from sales@ with the group code: a new email to " + ", ".join(s["to"] + s["cc"])
                    if s.get("new") else f"confirmation sent {s['sent_at']:%d/%m/%Y %H:%M}")
            out.append(f"{label} {i['which']} | {i['company']} | ref {i['ref']} | row {i['row']} | group #{i['group']} | "
                       f"total {money(i['total'])} | paid {money(i['paid'])} | amount due {money(i['amount'])} | "
                       f"deadline {i['deadline']} | {when}{late}")
            if label == "READ FIRST" and s.get("slips"):
                out.append(f"  mail with an attachment since the confirmation, may be the payment: show "
                           f"{' , show '.join(s['slips'])}. A slip → the usual CHANGE row + forward-slip, no reminder. "
                           f"Not a slip → the reminder below")
            cc = f" --cc {','.join(s['cc'])}" if s["cc"] else ""
            rep = " --repeat" if i.get("repeat") else ""
            if s.get("new"):
                out.append(f"  draft-new {s['id']} {','.join(s['to'])} \"PAYMENT REMINDER #{i['group']} - {i['ref']}\" "
                           f"emi-work/out/{_safe(i['ref'])}-{i['which']}-{now:%Y%m%d}-r{i.get('repeat') or 1}.txt{cc} --kind {kind} --ref \"{i['ref']}\" "
                           f"--row {i['row']}{rep}")
            else:
                out.append(f"  draft-reply {s['id']} emi-work/out/{_safe(i['ref'])}-{i['which']}-{now:%Y%m%d}-r{i.get('repeat') or 1}.txt --to "
                           f"{','.join(s['to'])}{cc} --kind {kind} --ref \"{i['ref']}\" --row {i['row']}{rep} --subject-suffix "
                           f"\"- PAYMENT REMINDER #{i['group']}\" (Vietnamese thread: \"- NHẮC THANH TOÁN #{i['group']}\")")
    for i in r["paid_no_row"]:
        mails = ", ".join(f"show {m['id']} ({m['sent_at']:%H:%M %d/%m})" for m in i["ours"])
        out.append(f"PAID IN OUR OWN MAIL, NO ROW | {i['company']} | ref {i['ref']} | row {i['row']} | group "
                   f"#{i['group']} | {i['which']} {money(i['amount'])}: sales@ told the agency the payment is in "
                   f"({mails}). Write the payment CHANGE row (Payment 1/2 = the amount that mail states, its date), "
                   f"no reminder")
    for i in r.get("unsent", []):
        out.append(f"REMINDER NOT SENT | {i['company']} | ref {i['ref']} | group #{i['group']} | amount due "
                   f"{money(i['amount'])} | deadline {i['deadline']}: reminder #{i.get('review') or '?'} of "
                   f"{i['last']:%d/%m %H:%M} is still in Drafts, never sent. Report line first: a person sends it "
                   f"(or deny it); no new reminder on top of it")
    for i in r["overdue"]:
        nxt = (f"next reminder from {i['next_at']:%d/%m %H:%M}" if i.get("next_at") else
               f"all {MAX_REMINDERS} reminders went: Karen decides (call the agency, release); nothing cancelled")
        out.append(f"OVERDUE {i['which']} | {i['company']} | ref {i['ref']} | row {i['row']} | group #{i['group']} | "
                   f"amount due {money(i['amount'])} | deadline {i['deadline']}: {i.get('reminders', 1)} reminder(s) "
                   f"sent, last {i['last']:%d/%m %H:%M}; {nxt}")
    for i in r.get("no_address", []):
        out.append(f"NOT CHASED, NO ADDRESS | {i['company']} | ref {i['ref']} | group #{i['group']} | unpaid "
                   f"{money(i['total'] - i['paid'])} | arrival {i['arrival']:%d/%m/%Y}: {i['why']}")
    for i in r["short_notice"]:
        out.append(f"SHORT NOTICE | {i['company']} | ref {i['ref']} | row {i['row']} | group #{i['group']} | "
                   f"unpaid {money(i['total'] - i['paid'])} | arrival {i['arrival']:%d/%m/%Y}: "
                   f"{i.get('why') or 'booked inside 7 days'}, Karen sets the deadline, no reminder. Report line")
    for i in r["no_confirmation"]:
        out.append(f"NO CONFIRMATION FOUND | {i['company']} | ref {i['ref']} | row {i['row']} | group #{i['group']}: "
                   + (i.get("why") or "built, unpaid, and no mail from sales@ has the group code")
                   + ", so the deposit clock hasn't started")
    for i in r["paid_unsent"]:
        out.append(f"PAID, REMINDER STILL IN DRAFTS | ref {i['ref']} | {i['which']} | draft #{i['review']}: report "
                   f"line 'deny #{i['review']}', so it isn't sent by mistake")
    if r.get("backfill"):
        refs = ", ".join(f"{i['ref']} ({i['company']}, {i['arrival']:%d/%m})" for i in r["backfill"])
        out.append(f"NOT CHASED, BACKFILL ONLY: {len(r['backfill'])} TA booking(s) known only from the EZFOLIO "
                   f"backfill (EXISTING BOOKING rows: confirmed by hand before, no payment record on the sheet): {refs}. "
                   f"One report line, no reminder")
    return "\n".join(out)


def render_confirmations(items):
    out = [f"CONFIRMATIONS DUE: {len(items)} booking(s) built and not confirmed from sales@"]
    for i in items:
        change = i.get("change")
        out.append(f"{'CONFIRM' if change is None else 'CONFIRM CHANGE'} | {i['channel']} | {i['company']} | ref {i['ref']} | row {i['row']} | group #{i['group']} | "
                   f"arrival {i['arrival']:%d/%m/%Y} | booking rows {', '.join(map(str, i['rows']))}, total "
                   f"{money(i['total'])}: the PDF covers all of them | original email: {i['subject']}"
                   + (f" | what changed: {change}" if change else ""))
        if i.get("attach"):
            out.append(f"  ATTACH: draft #{i['attach']} was written before the PDF. confirmation-attach {i['attach']}"
                       f" (the PDF, group code, confirmation no. and deposit deadline go on it; no new draft)")
        if i.get("rate_moved"):
            was, now = i["rate_moved"]
            out.append(f"  RATE MOVED {money(was)} → {money(now)} with the same dates and rooms. A price the agency or "
                       f"Karen agreed (what_changed says so) → confirm as usual. Anything else (a name or pax change "
                       f"that brought a provisional rate) → no draft: confirmation-hold {i['ref']} {i['row']} \"rate "
                       f"moved\" and ask-karen, the price in EZFOLIO may be wrong")
    return "\n".join(out)
