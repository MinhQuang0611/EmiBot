"""The commands Emi's scheduled jobs call. One fixed command per step, so the agent never has
to write its own Python to reach the mailbox or the sheet (schedule.md says which job uses which).

    python -m tools.emi job1-start                        # job 1 step 1: quiet/work, auto-replies closed, the list
    python -m tools.emi inbox-new                         # emails since the last scan, not yet handled
    python -m tools.emi show <message_id>                 # whole thread + attachments saved and read
    python -m tools.emi mail-find <text> [--days 14]      # emails matching text (ref, subject, sender, attached file)
    python -m tools.emi done <message_id> <outcome>       # mark one email handled
    python -m tools.emi ota-note <message_id> --ref <booking_ref>  # OTA/SynXis notice: note on its thread, after the rows
    python -m tools.emi ota-audit [--days 7]              # OTA notices vs the intake sheet: OK / CHECK / MISSING
    python -m tools.emi day-check [--hours 25]            # end of day: every email vs Emi's record and the sheet
    python -m tools.emi mark-scanned <scan_started>       # end of job 1: move the scan clock
    python -m tools.emi sheet-schema                      # every column: level, required, allowed values, sheet instruction
    python -m tools.emi sheet-access                      # the sheet Emi writes to, and whether it has edit access
    python -m tools.emi sheet-template <NEW|CHANGE|CANCEL> <file.json>  # empty booking JSON to fill
    python -m tools.emi sheet-check <booking.json>        # check a filled booking without writing
    python -m tools.emi sheet-find <text>                 # rows by ref, guest name, confirmation no., group code, or arrival DD/MM/YYYY
                                                          #   (Emi's sheet + the live sheet, read only)
    python -m tools.emi zalo-notes --agency <name> [--guest <name>] [--arrival DD/MM/YYYY --departure DD/MM/YYYY]
                                                          # what Sunny told them on Zalo (sold out, quote); --text <words>
    python -m tools.emi direct-ref                        # next booking_ref for a direct guest, HAYA-D + number
    python -m tools.emi sheet-rows <first> [<last>]       # rows as they are on the sheet, filled cells only
    python -m tools.emi sheet-audit [--from-row N]        # rows already on the sheet that break the sheet-check rules
    python -m tools.emi change-replay                     # every CHANGE on the live sheet through the CHANGE rules
    python -m tools.emi sheet-append <booking.json>       # new booking: {"booking": {...}, "room_lines": [{...}, ...]}
    python -m tools.emi sheet-update <row> <fields.json> --ref <booking_ref>  # change named cells on one row
    python -m tools.emi draft-reply <message_id> <body.txt> [--to A[,B] [--cc C] | --sender-only] [--kind K --ref R --row N] [--replaces N]
                                                         # --kind invoice --ref R [--attach PDF]: our proforma made and attached
                                                          # reply all by default, To and Cc kept
    python -m tools.emi draft-forward <message_id> <to> <body.txt> [--kind K --ref R --row N]
    python -m tools.emi forward-slip <message_id> <body.txt> [--ref R --row N]   # a payment slip to accounting: SENT at once
    python -m tools.emi draft-attach <draft_id | #n> <file>
    python -m tools.emi draft-link <n>                    # Outlook link of open draft #n (read only), for SUNNY NHỜ SOẠN MAIL
    python -m tools.emi forget-confirmation <ref> <row>   # only after a person deleted that confirmation draft
    python -m tools.emi quote --arrival DD/MM/YYYY --departure DD/MM/YYYY --adults N [--children "13;5"] [--rooms N] [--room-type X] [--alloc "STD:3,TPL:1"] [--twin] [--indian] [--channel TA|Direct]
    python -m tools.emi stop-sales [--preview]            # Long's stop-sale chart (OTA, .xlsx) to the partners, only when it changed
    python -m tools.emi stop-sales-history [--rebuild] [--check "MG|QPL|02/01/2027|04/01/2027|25/11/2026 23:49"]
    python -m tools.emi pickup <booking_ref> [--ota-rooms N] [--paid-vnd X | --paid-usd X]  # airport pick-up: free or paid
    python -m tools.emi cancel-fee <booking_ref> [--cancelled-at "DD/MM/YYYY HH:MM"] [--no-show]  # TA cancellation charge
    python -m tools.emi pdf-fetch <row>                   # download the file behind pdf_link, print it next to the row
    python -m tools.emi draft-confirmation <message_id> <row> <body.txt> [--all | --to A [--cc C]] [--subject S] [--attach F]
                                                          # reply + EZFOLIO PDF; --subject: a new email (Odeon)
                                                          # --before-pdf: no PDF yet, first line DO NOT SEND UNTIL PDF IS ATTACHED
    python -m tools.emi confirmation-attach <n> [--attach F]  # the PDF has landed: onto draft #n, placeholders filled
    python -m tools.emi draft-new <message_id> <to> <subject> <body.txt> [--cc C] [--kind K --ref R --row N] [--attach F]
                                                          # a new email, not a reply (Odeon decline)
    python -m tools.emi to-info <operator>                # tour operator: the steps and what differs for this one
    python -m tools.emi to-price --operator X --arrival D --departure D --room CODE --adults N [--children "7;1"]
                                 [--rooms N] [--meal BB|HB|FB] --booked D [--spo "EB,FS001"]  # contract price
    python -m tools.emi upgrade --arrival D --departure D --booked STD --adults 2 --channel OTA  # sea view: free? surcharge
    python -m tools.emi on-request --arrival D --departure D --alloc "DLX-SV:1"  # reject / ask Karen
    python -m tools.emi checkouts --company X (--from D [--to D] | --last-week)  # check-outs for operator invoicing
    python -m tools.emi anex-recon [--preview] [--week DD/MM/YYYY]  # job 7, Monday 15:30: Anex reconciliation draft, or what's missing
    python -m tools.emi payments-due       # job 3: TA deposits and balances, reminders to draft now
    python -m tools.emi deposit-extension --asked "DD/MM/YYYY HH:MM" [--wanted "DD/MM/YYYY[ HH:MM]"] [--current "…"] [--balance-by DD/MM/YYYY]
                                                          # agency asks to move the deposit: the new deadline + COD
    python -m tools.emi confirmations-due  # job 2: built since 30/10, no confirmation from sales@
    python -m tools.emi build-stuck        # bookings the build tool stopped on or hasn't picked up (read-only)
    python -m tools.emi invoice-data <booking_ref>        # proforma figures: number, due date, lines
    python -m tools.emi invoice-make <booking_ref> [--check]  # Odeon proforma: new tab in the workbook + PDF
    python -m tools.emi ask-karen <message_id> "<question>" [--ref R]  # an uncertain fact: ask; the draft carries a CHECK line
    python -m tools.emi karen-answer <E-001> "<answer>"   # her answer: then write the draft for that email
    python -m tools.emi questions [--all]                 # questions to Karen still open (--all: answered too)
    python -m tools.emi questions --not-english           # open ones still in Vietnamese (dev 18/11)
    python -m tools.emi ask-karen-reword <E-001> "<English>"  # reword an open one in English, same E-number
    python -m tools.emi questions-sweep [--apply]         # old open questions settled another way: close them
    python -m tools.emi question-close <E-001> "<why>"     # one settled without Karen's answer
    python -m tools.emi karen-answers [text]              # Karen's past answers (all, or like TEXT); karen-answers.md
    python -m tools.emi status                            # scan clock and counts
    python -m tools.emi review-list [--all]               # drafts #n waiting for a person (Telegram notices)
    python -m tools.emi review-info <n>                   # one draft: source email, full text, history
    python -m tools.emi review-ask <n>                    # Rewrite pressed: prints the question to send, remembers #n
    python -m tools.emi review-awaiting                   # which draft the next message is feedback for
    python -m tools.emi review-accept <n> [--by NAME]     # tag 'Emi approved' — NOT sent; a person presses Send
    python -m tools.emi review-deny <n> [--reason R]      # draft to Deleted Items
    python -m tools.emi review-rewrite <n> <body.txt> --feedback "reviewer's words"  # new draft replaces old
    python -m tools.emi review-notify <n>                 # notice + buttons back in place (or sent again)
    python -m tools.emi tg-topics [--create | --set email=12,draft=34,...]  # the group's tabs: show, make, or set ids
    python -m tools.emi sim-reset <scenario>              # test/sim/<scenario>: fresh test inbox, old TEST rows removed
    python -m tools.emi sim-check <scenario>              # grade sheet + drafts after a run with EMI_SIM_DIR set

Every draft stays in Drafts with the Emi category. Nothing here can send (graph_mail refuses).
A draft is the complete best answer (Tracy audit 29/10): a '[...: hotel to confirm]' gap inside the text is refused.
What is uncertain goes in one first line '[CHECK BEFORE SENDING: ...]' (bold red in the draft) and to Karen with
ask-karen. Karen's name is never in a draft.

A reply goes to whoever sent the email. When that is our own staff (haya@haya-hotels.com forwarding a guest's or
agency's mail into sales@), draft-reply refuses: reply to the real sender, the From: in the quoted header, with
--to <address> (--cc haya@haya-hotels.com so front office sees the answer). draft-forward refuses anything to
front office (haya@): requests go in the row's notes, which front office reads in EZFOLIO (dev 30/10).
Exit 0 = done, 2 = refused or failed (reason on stderr).
"""
import argparse
import functools
import json
import mimetypes
import re
import os
import time
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from . import anex_recon, attachments, auto_reply, config, drive, stop_sales, telegram
from .graph_mail import (ACCOUNTING, AUTO_KINDS, CHECK_LINE as CHECK_MARK, DO_NOT_SEND, NO_INVOICE, STOP_LINES,
                         SendBlocked, clean_subject, inbound_thanks_refusal, is_internal, share_links,
                         thanks_refusal, VAT_ADDRESSES)
from . import httpjson
from . import quote as quoting
from . import cancel_fee as cancelling
from . import operator_rates as op_rates
from . import operators
from . import payments
from . import build_watch
from . import pickup as pickups
from .state import hold_lock
from . import availability as avail
from . import invoice as invoices
from . import review, sim
from . import inbox_notices
from . import karen_memory
from . import intake_schema as schema
from . import zalo_notes
from .state import REVIEW_OPEN, now_iso

VN = timezone(timedelta(hours=7))
WORK_DIR = os.environ.get("EMI_WORK_DIR", "emi-work")
FIRST_SCAN_LOOKBACK = timedelta(hours=24)   # inbox-triage.md: no last scan -> the last 24 hours
LEFTOVER_LOOKBACK = timedelta(days=3)       # inbox-new also lists emails this far before the last scan, never done
# Fake "new booking" senders (Tracy audit 29/10): never listed, logged, drafted, clicked or reported.
PHISHING_SENDERS = {"care@mail.myjorney.com", "vip@mail.voyageandco.com"}


class Refused(Exception):
    pass


def vn(iso):
    """'2026-10-15T03:12:00Z' -> '15/10/2026 10:12' Vietnam time."""
    if not iso:
        return ""
    dt = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.astimezone(VN).strftime("%d/%m/%Y %H:%M")


def addr(r):
    e = (r or {}).get("emailAddress", {})
    return f"{e.get('name', '')} <{e.get('address', '')}>".strip()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        raise Refused(f"{path} is empty")
    return text


# --- inbox ---

def _leftover_since(since):
    """How far back inbox-new looks for an email nobody marked done (Karen, 14/11: "rất nhiều New booking hoặc cancel
    bị miss"). Before this an email received before the scan clock was never listed again: a run that moved the clock
    with mail still unread, or one left 'not done' after three refusals, lost it for good. Processed ids are kept 7
    days before the clock (State.mark_scanned), so 3 days back never re-lists a handled email."""
    t = datetime.strptime(since, "%Y-%m-%dT%H:%M:%SZ") - LEFTOVER_LOOKBACK
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def unhandled_inbox(mail, st, since):
    """The inbox's emails from LEFTOVER_LOOKBACK before `since` on, not yet done and not phishing, oldest first."""
    return [m for m in mail.list_inbox_since(_leftover_since(since)) if not st.is_processed(m["id"])
            and _sender(m) not in PHISHING_SENDERS]


def inbox_new(mail, st, out=print, tg=None):
    started = now_iso()
    since = st.data["last_scan"]
    if since is None:
        since = (datetime.now(timezone.utc) - FIRST_SCAN_LOOKBACK).strftime("%Y-%m-%dT%H:%M:%SZ")
        out(f"first scan: no last_scan saved, reading the last {FIRST_SCAN_LOOKBACK.total_seconds() / 3600:.0f} hours")
        msgs = [m for m in mail.list_inbox_since(since) if not st.is_processed(m["id"])
                and _sender(m) not in PHISHING_SENDERS]
    else:
        msgs = unhandled_inbox(mail, st, since)
    if config.SIM_DIR:
        out(f"SIM MODE: emails from {config.SIM_DIR}/inbox, drafts to files — the real mailbox is not touched")
    only = [] if config.SIM_DIR else [a.strip().lower() for a in os.environ.get("EMI_TEST_ONLY_FROM", "").split(",")
                                      if a.strip()]
    if only:
        # Test phase: real mail in the window is left alone (not read, not marked). Remove the variable to go live.
        skipped = [m for m in msgs if _sender(m) not in only]
        msgs = [m for m in msgs if _sender(m) in only]
        out(f"TEST MODE (EMI_TEST_ONLY_FROM): only mail from {', '.join(only)}; "
            f"{len(skipped)} other email(s) in the window ignored")
    out(f"scan_started={started}")
    out(f"since={since} ({vn(since)} Vietnam time)")
    earlier = [m for m in msgs if (m.get("receivedDateTime") or "")[:19] < since[:19]]
    out(f"new emails: {len(msgs)}" + (f" ({len(earlier)} received before the last scan and never marked done: "
                                       f"handle them first, they were missed)" if earlier else ""))
    for m in msgs:
        clip = " [attachments]" if m.get("hasAttachments") else ""
        late = "\n  MISSED EARLIER: received before the last scan, never done" if m in earlier else ""
        # dev 27/11: the model is told up front, so it never answers a robot's notice with draft-reply
        sender = _sender(m)
        ota = ("\n  OTA NOTICE (robot): rows first, then ota-note <id> --ref <booking_ref>; no draft-reply"
               if is_ota_sender(sender) and is_ota_robot_notice(sender, m.get("subject", ""),
                                                                 message_headers(mail, m["id"])) else "")
        out(f"\n- id: {m['id']}\n  received: {vn(m['receivedDateTime'])}\n  from: {addr(m.get('from'))}"
            f"\n  subject: {m.get('subject', '')}{clip}{late}{ota}")
    # dev 17/11: each email gets its line in the group's '📥 Email tới' tab; `done` writes the outcome on it
    inbox_notices.announce(tg, msgs, config.SIM_DIR or WORK_DIR, vn, missed_ids={m["id"] for m in earlier}, out=out)
    return msgs, started


def job1_start(mail, st, tg=None, out=print):
    """Job 1's first step (dev, 2026-11-26, tokens): the precheck, auto-replies closed by code (tools/auto_reply.py)
    and inbox-new in one shell call instead of three model turns, each of which re-reads the whole prompt (~70k
    tokens). First line `quiet` (answer NO_REPLY) or `work`, then inbox-new's list. Quiet after closing auto-replies:
    every email since the scan clock is done, so the clock moves (else the next run would see them as new again)."""
    from . import auto_reply, precheck
    if not precheck.inbox_has_work(mail, st, leftovers=True):
        out("quiet")
        return []
    work_dir = config.SIM_DIR or WORK_DIR
    if st.data["last_scan"] is not None:
        autos = auto_reply.find(mail, unhandled_inbox(mail, st, st.data["last_scan"]),
                                cache_path=os.path.join(work_dir, "auto-reply.json"))
        if autos:
            auto_reply.close(st, autos, tg=tg, work_dir=work_dir, vn=vn, out=out)
            st.save()
    lines = []
    msgs, started = inbox_new(mail, st, out=lines.append, tg=tg)
    if not msgs:
        if st.data["last_scan"] is not None:
            st.mark_scanned(started)
            st.save()
        out("quiet")
        return []
    out("work")
    for s in lines:
        out(s)
    return msgs


ATTACHMENT_LOOKBACK_DAYS = 14  # mail-find reads the files of the inbox's emails this far back
ATTACHMENT_SCAN_MAX = 40       # emails whose files are downloaded per mail-find; the rest on the next run
INDEX_DIR = "_file-text"       # in emi-work: one JSON per email, its details and each attached file's text


def _squash(s):
    return re.sub(r"\s+", "", s or "").lower()


def _index_path(work_dir, message_id):
    return os.path.join(work_dir, INDEX_DIR, os.path.basename(attachments.message_dir(work_dir, message_id)) + ".json")


def _write_index(work_dir, m, files):
    path = _index_path(work_dir, m["id"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"id": m["id"], "received": m.get("receivedDateTime"), "from": addr(m.get("from")),
                   "subject": m.get("subject", ""), "files": files}, f, ensure_ascii=False)


def _read_index(work_dir, message_id):
    try:
        with open(_index_path(work_dir, message_id), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _index_message(mail, m, work_dir):
    files = [{"name": a.get("name") or "", "text": attachments.search_text(a.get("name"), a["data"])}
             for a in mail.list_attachments(m["id"]) if "data" in a and not attachments.skip(a)]
    _write_index(work_dir, m, files)
    return _read_index(work_dir, m["id"])


# An operator voucher's own ref as its PDF prints it, and the other numbers on it (dev, 2026-11-10). Odeon's extranet
# print: "VoucherNo 1151077 Reference No 1238366" / "Operator Voucher No OV613LLPX_11_1 ProviderReservationNo".
# A ref always has a digit, so a label pypdf moved next to the field is never taken for one.
_REF = r"((?=[A-Za-z0-9_\-]*\d)[A-Za-z0-9][A-Za-z0-9_\-]{3,})"
VOUCHER_FORMS = [
    ("Odeon", re.compile(r"Operator\s*Voucher\s*No\.?\s*:?\s*" + _REF),
     [re.compile(r"(?<!Operator )VoucherNo\.?\s*:?\s*(\d{5,})"), re.compile(r"Reference\s*No\.?\s*:?\s*(\d{5,})")]),
]


def vouchers_in(name, text):
    """[(operator, ref, [other numbers])], one per voucher in the file's text."""
    found = []
    for operator, main, others in VOUCHER_FORMS:
        for m in main.finditer(text or ""):
            found.append((operator, m.group(1), sorted({x.group(1) for o in others for x in o.finditer(text)})))
    return found


def _email_files(work_dir, message_id):
    """Each attached file's text for one email: the mail-find/show index, else the files show saved before it."""
    idx = _read_index(work_dir, message_id)
    if idx is not None:
        return [(f["name"], f.get("text") or "") for f in idx.get("files", [])]
    folder = attachments.message_dir(work_dir, message_id)
    if not os.path.isdir(folder):
        return []
    files = []
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), "rb") as f:
            files.append((name, attachments.search_text(name, f.read())))
    return files


def check_vouchers_handled(message_id, outcome, load_rows, work_dir=None, out=print):
    """done refuses an email whose attached voucher has no row and isn't named in the outcome (dev, 2026-11-10):
    front office's 05/11 17:47 email carried two Odeon vouchers; on 08/11 Emi wrote row 1710 for 4799222, marked the
    email done and OV613LLPX_11_1 was never written, until Odeon's reminder made a row with guests TBA.
    load_rows() gives both sheets' rows, read only when a voucher isn't named in the outcome; None = not readable,
    so only the outcome is checked and that is said."""
    work_dir = work_dir or WORK_DIR
    said = _squash(outcome)
    unnamed = [(operator, ref, name) for name, text in _email_files(work_dir, message_id)
               for operator, ref, others in vouchers_in(name, text)
               if not any(_squash(n) in said for n in [ref] + others)]
    if not unnamed:
        return
    rows = load_rows()
    if rows is None:
        out("GAP: sheet not readable, vouchers checked against the outcome only")
    refs_on_sheet = [_squash(r.get("booking_ref")) for r in rows or []]
    missing = [f"{operator} {ref} ({name})" for operator, ref, name in unnamed
               if not any(_squash(ref) in r for r in refs_on_sheet)]
    if missing:
        raise Refused("VOUCHER NOT HANDLED: " + "; ".join(missing) + ". Every voucher in the email gets its row "
                      "from that voucher; one already handled another way is named in the outcome with what happened "
                      "(e.g. 'OV613LLPX_11_1 duplicate of row 1777'). Then run done again.")


# Karen 23/12: Odeon's settlement of 18/12 19:08 (vietnampayment@odeontours.com, 311,330,000 VND, 15 lines, groups
# 27813, 29981, 30971 …) went to accounting by forward-slip (#3584) and the email was closed with no CHANGE row, so the
# sheet still showed every one of those bookings unpaid. A slip names group codes: each gets its payment row.
SLIP_GROUP = re.compile(r"(?:HAYA[\s-]*|#|group(?: code)?[\s:#]*|mã đoàn[\s:#]*)(\d{5})\b", re.I)


def slip_forwarded(st, message_id):
    return any(r.get("source") == message_id and r.get("how") == "forward" and ACCOUNTING in (r.get("to") or [])
               and r.get("kind") in ("forward", "slip") for r in st.data.get("reviews", {}).values())


def check_slip_rows(st, message_id, outcome, load_text, load_rows, out=print):
    """done refuses a payment email sent to accounting while a group code it names has no payment on the sheet
    (Payment 1 / 2 holding money on a row with that code), unless the outcome names the code with what happened."""
    if not slip_forwarded(st, message_id):
        return
    try:
        codes = sorted(set(SLIP_GROUP.findall(load_text() or "")))
    except Exception as e:  # noqa: BLE001
        out(f"GAP: slip text not readable ({type(e).__name__}), its group codes not checked")
        return
    said = _squash(outcome)
    codes = [c for c in codes if c not in said]
    if not codes:
        return
    rows = load_rows()
    if rows is None:
        out("GAP: sheet not readable, the slip's group codes not checked against payment rows")
        return
    paid = {c for r in rows for c in (str(r.get("ezfolio_group_code") or "").strip().lstrip("#"),
                                      str(r.get("Group code") or "").strip().lstrip("#"))
            if c and (payments.paid_cell(r.get("Payment 1")) or payments.paid_cell(r.get("Payment 2")))}
    missing = [c for c in codes if c not in paid]
    if missing:
        raise Refused("SLIP NOT ON THE SHEET: group(s) " + ", ".join("#" + c for c in missing) + " in this payment "
                      "email have no payment row. One CHANGE row set per booking, the amount the slip gives for it "
                      "in Payment 1 (or Payment 2), its date, Remaining amount (confirmation-replies.md, A slip "
                      "arrives). A code that is not a booking of ours, or already paid another way, is named in the "
                      "outcome with what happened. Then run done again.")


# Dev, 2026-11-13: "TẤT CẢ CÁC EMAIL ĐỀU PHẢI CÓ REPLY HẾT NHÉ. Ghi noreply thì vẫn phải reply". done refuses an email
# that has no draft of its own, unless the outcome says why there is none in one of the dev's four exceptions, or a
# person at HAYA already answered it. The Trip.com notices of 10/11 were closed with "waits on Karen … no row written".
# Job 6 closes what it looked at with an outcome beginning "DAY CHECK:" (schedule.md), so the same reasons may follow
# it: on 20/11 23:30 "DAY CHECK: NO REPLY: alert" was refused and four emails stayed on the day check.
_DAY_CHECK = r"^\s*(?:DAY CHECK:\s*)?"
NO_REPLY_OK = re.compile(_DAY_CHECK + r"NO REPLY:\s*(?:spam|marketing|newsletter|quảng cáo|phishing|otp|passcode|mã otp|"
                         r"alert|cảnh báo|maintenance|bảo trì|system|hệ thống|internal|nội bộ|palma)\b", re.I)
ANSWERED_BY_STAFF = re.compile(_DAY_CHECK + r"ANSWERED BY STAFF\b", re.I)
# Dev, 2026-11-27: "với các mail mà nội dung chỉ có thank you thì không cần reply lại". Accepted by done only when the
# email's own text is a plain thank-you (graph_mail.inbound_thanks_refusal): no file, figure, question or ask.
NO_REPLY_THANKS = re.compile(_DAY_CHECK + r"NO REPLY:\s*(?:thanks|thank you|cảm ơn)\b", re.I)
# --- Which email is an OTA's booking notice (dev, 2026-11-27) ---
# Trip.com 1359049748321348: "Trip.com - Thông báo đơn đặt mới: <no>" from auto_reservation@trip.com matched no subject
# word (English only, plus "đặt phòng") and its sender wasn't named no-reply, so ota-note refused it, the model answered
# with draft-reply --kind reply to the robot, and a reply kind is never auto-sent. The dev: "regex thế này dễ sót lắm".
# Now the words are only one signal. An OTA robot (by name, or by the Auto-Submitted header the OTA robots set) mailing
# a booking number in the subject is a notice in any language, unless the subject is money or a report. And whatever
# the words, a reply to an OTA robot's notice is refused (reply_recipients), so a miss can't end in a stuck draft.
OTA_NOTICE_DOMAINS = ("synxis.com", "agoda.com", "booking.com", "expedia.com", "expediapartnercentral.com", "trip.com",
                      "ctrip.com", "traveloka.com", "ohmyhotel.com", "mytour.vn", "vntrip.vn", "didatravel.com",
                      "makemytrip.com", "hotelbeds.com", "hbxgroup.com", "webbeds.com", "dotw.com", "mgbedbank.com",
                      "mgholiday.com", "tiket.com")
# Matched on the subject without accents (payments._plain), so "Thong bao don dat moi" counts as well.
OTA_NOTICE_WORDS = re.compile(
    # singular on purpose: "Reservations with today's or tomorrow's arrival date" is Booking.com's daily list
    r"\bres(?:ervation)?\b.{0,25}\b(?:confirm|modif|chang|cancel)|\bbooking\b|\breservation\b|"
    r"\bdat phong\b|\bdon dat\b|\bdat cho\b|\b(?:huy|thay doi|xac nhan|sua doi)\s+(?:don|dat|booking)\b|"
    r"бронир|예약|预订|預訂|订单|訂單|予約|\bpemesanan\b|\bpesanan\b|การจอง", re.I)
# A robot's mail with a booking number that is not a booking: money, reports, account mail. These keep their own path
# (forward-slip for a payout, NO REPLY for a report).
OTA_NOT_A_BOOKING = re.compile(
    r"remittance|payout|pay-?out|payment|invoice|statement|settlement|reconcil|commission|newsletter|webinar|survey|"
    r"\breview|rating|performance|\breport|password|verif|passcode|\botp\b|"
    r"thanh toan|hoa don|doi soat|sao ke|chuyen khoan|hoa hong|bao cao|danh gia|mat khau|"
    r"оплат|счет|счёт|отчет|отчёт", re.I)
# Karen 14/12, again 16/12 (H7477598 row 3644, H7484417 row 3658 written anyway): MyTour's "[MYTOUR PARTNER SOLUTION]
# Xác nhận phòng trống H…" asks HAYA to accept or decline; it is not a booking. The booking is MyTour's next email,
# "Đơn phòng … thành công". Matched on the subject without accents, "RE:" or not.
MYTOUR_AVAILABILITY = re.compile(r"mytour partner solution\W*\s*xac nhan phong trong", re.I)
MYTOUR_BOOKED = re.compile(r"thanh cong", re.I)
MYTOUR_OUTCOME = re.compile(_DAY_CHECK + r"MYTOUR AVAILABILITY\b", re.I)


def is_mytour_availability(subject):
    plain = payments._plain(subject or "")
    return bool(MYTOUR_AVAILABILITY.search(plain)) and not MYTOUR_BOOKED.search(plain)


# A robot's own address not named no-reply: auto_reservation@trip.com, notifications@, system@, mailer@.
OTA_ROBOT_LOCAL = re.compile(r"^(?:auto|notif|system|mailer|robot|alert)", re.I)
NO_ROW = re.compile(r"\bno rows?\b|không ghi row|chưa ghi row|no row written", re.I)
ROW_NAMED = re.compile(r"\brows?\s+\d+|\bduplicate\b|\btrùng\b", re.I)
# dev, 2026-11-26: a partner's booking sold after our stop sale gets no row, only the decline (stop_sale_decline)
STOP_SALE_LEAK = re.compile(_DAY_CHECK + r"STOP SALE LEAK\b", re.I)


def is_ota_sender(sender):
    """An OTA's, a B2B site's or SynXis's own address (a guest writing through the OTA's relay is not)."""
    domain = (sender or "").lower().rpartition("@")[2]
    if domain.startswith("guest.") or ".guest." in domain:
        return False
    return any(domain == d or domain.endswith("." + d) for d in OTA_NOTICE_DOMAINS)


def auto_generated(headers):
    """RFC 3834 Auto-Submitted: auto-generated (the OTA robots' header). An out-of-office (auto-replied) is not."""
    value = ({k.lower(): v for k, v in (headers or {}).items()}.get("auto-submitted") or "").strip().lower()
    return bool(value) and not value.startswith("no") and not value.startswith("auto-replied")


def is_ota_robot(sender, headers=None):
    """An OTA's robot rather than a person at the OTA (lodgingsupport@, khoi.duong@): SynXis, a no-reply name, a robot's
    name (auto_reservation@), or the Auto-Submitted header when the caller has the headers."""
    if not is_ota_sender(sender):
        return False
    local, _, domain = (sender or "").lower().rpartition("@")
    return (domain == "synxis.com" or domain.endswith(".synxis.com") or is_no_reply(sender)
            or bool(OTA_ROBOT_LOCAL.match(local)) or auto_generated(headers))


def is_ota_notice(sender, subject, headers=None):
    """An OTA's or the channel manager's own booking notice: booking words in the subject (any of HAYA's languages,
    accents or not), or a robot's mail with a booking number in the subject that is not money or a report."""
    if not is_ota_sender(sender) or is_mytour_availability(subject):
        return False
    plain = payments._plain(subject or "")
    if OTA_NOTICE_WORDS.search(plain):
        return True
    return (bool(booking_numbers(subject)) and not OTA_NOT_A_BOOKING.search(plain)
            and is_ota_robot(sender, headers))


def is_ota_robot_notice(sender, subject, headers=None):
    """An OTA or SynXis booking notice sent by a robot: answered only by ota-note, to front office (Karen, 14–15/11)."""
    return is_ota_notice(sender, subject, headers) and is_ota_robot(sender, headers)


def message_headers(mail, message_id):
    """The email's headers, or {} when the mailbox can't give them (the check then goes by name and subject)."""
    try:
        return getattr(mail, "message_headers", lambda _id: {})(message_id) or {}
    except Exception:
        return {}


# --- OTA notices: the intake note (Karen, 2026-11-14) ---
# "việc reply cho booking OTA thì chỉ cần reply cho email Synxis no reply để chị biết được là Emi nhận thông tin bổ
# sung vào intake sheet rồi. Chị thấy rất nhiều New booking hoặc cancel bị miss." Replaces the dev's 13/11 rule (the
# OTA confirmation with the PDF, to the email printed in the booking): an OTA notice is answered by a short note on
# its own thread, to the no-reply sender, saying which intake rows hold it. Written only once the rows are there, so
# a notice without its note in the thread is one Emi hasn't put on the sheet.
NOTICE_ACTIONS = (("CANCEL", re.compile(r"cancel|huỷ|hủy", re.I)),
                  ("CHANGE", re.compile(r"modif|chang|amend|thay đổi", re.I)))
ACTION_VI = {"NEW": "booking mới", "CHANGE": "thay đổi", "CANCEL": "huỷ"}


def notice_action(subject):
    """'SynXis Res Cancelled (…)' → CANCEL, '… (MODIFICATION)' → CHANGE, anything else → NEW."""
    for action, rx in NOTICE_ACTIONS:
        if rx.search(subject or ""):
            return action
    return "NEW"


def booking_numbers(text):
    """The booking numbers in a ref or a subject: 6+ digits, so a date or a room count never counts."""
    return {n.lower() for n in schema.ref_numbers(text or "") if sum(c.isdigit() for c in n) >= 6}


def rows_for_numbers(rows, numbers):
    return [r for r in rows if numbers & (booking_numbers(r.get("booking_ref")) | booking_numbers(r.get("confirmation_no")))]


def _dedupe(rows):
    seen, out = set(), []
    for r in rows:
        key = (r.get("_sheet", ""), r.get("_row"))
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


# The note's room names, as HAYA's own emails write them (email-templates.md); an unknown code is shown as it is.
ROOM_NAMES_VI = {"STD": "Standard Double", "STD-TWN": "Standard Twin", "SUP-DBL": "Superior Double",
                 "SUP-TWN": "Superior Twin", "DLX-SV": "Deluxe Double Seaview", "TW-DLX": "Deluxe Twin Seaview",
                 "SUITE-SV": "Suite Seaview", "TPL": "Triple", "TPL-SV": "Triple Seaview", "QPL": "Quadruple",
                 "APT-02": "Apartment 2 phòng ngủ", "APT-04": "Apartment 4 phòng ngủ"}
GAPS_VI = {"country": "quốc tịch", "quốc tịch": "quốc tịch", "nationality": "quốc tịch", "name": "tên khách",
           "số whatsapp": "số WhatsApp", "chuyến bay + giờ đáp": "chuyến bay và giờ đáp", "sl người": "số người",
           "sl vali": "số vali"}
OPENING_VI = {"NEW": "Bộ phận Đặt phòng xin thông báo có booking mới qua {ch}:",
              "CHANGE": "Bộ phận Đặt phòng xin thông báo booking dưới đây có thay đổi qua {ch}:",
              "CANCEL": "Bộ phận Đặt phòng xin thông báo booking dưới đây đã được huỷ qua {ch}:"}


def ota_note_text(action, rows):
    """The note, in Vietnamese, to front office (haya@, Karen 15/11): a short courteous email, not a machine dump
    (dev, 15/11, on TONY TRAN's cancellation note: "sao lại reply ntn, sửa lại đi"). Room names in words, the stay
    with its nights, the intake rows in one line, what is still missing in words."""
    head = rows[0]
    channel = (head.get("company") or "").strip() or "kênh OTA"
    arrival, departure = head.get("arrival", "").strip(), head.get("departure", "").strip()
    try:
        nights = (datetime.strptime(departure, "%d/%m/%Y") - datetime.strptime(arrival, "%d/%m/%Y")).days
    except ValueError:
        nights = 0
    rooms = {}
    for r in rows:
        code = (r.get("room_code") or "").strip()
        try:
            n = int(float((r.get("rooms") or "1").strip() or 1))
        except ValueError:
            n = 1
        rooms[code] = rooms.get(code, 0) + n
    room_text = ", ".join(f"{n:02d} phòng {ROOM_NAMES_VI.get(c, c or 'chưa rõ hạng')}" for c, n in rooms.items())
    lines = ["Kính gửi Bộ phận Lễ tân,", "",
             OPENING_VI.get(action, OPENING_VI["NEW"]).format(ch=channel), "",
             f"Mã booking: {head.get('booking_ref', '').strip()}",
             f"Tên khách: {(head.get('guest_names') or '').strip() or 'chưa có tên'}",
             f"Ngày ở: {arrival} – {departure}" + (f" ({nights} đêm)" if nights > 0 else ""),
             f"Phòng: {room_text}", "",
             f"Thông tin đã được ghi vào intake sheet (dòng {', '.join(str(r['_row']) for r in rows)})."]
    # 15/11, TIEN THUY LUC: 'THIẾU: Country.' came out as "country.." — the item's own full stop is dropped
    gaps = list(dict.fromkeys(GAPS_VI.get(g.strip(" ."), g.strip(" ."))
                              for r in rows for g in schema.missing_listed(r.get("transfer") or "") if g.strip(" .")))
    if gaps:
        lines.append(f"Thông tin còn thiếu: {', '.join(gaps)}.")
    lines += ["", "Trân trọng,", "Bộ phận Đặt phòng", "HAYA Hotel Phu Quoc, Trademark Collection by Wyndham"]
    return "\n".join(lines)


def ota_note(mail, sheet, st, args, tg=None, out=print, live=None):
    """ota-note <message_id> --ref <booking_ref>: the reply to an OTA or SynXis notice, after its rows are written."""
    msg = mail.get_message_text(args.message_id)
    sender = ((msg.get("from") or {}).get("emailAddress") or {}).get("address", "")
    subject = msg.get("subject", "")
    if not is_ota_notice(sender, subject, message_headers(mail, args.message_id)):
        raise Refused(f"{sender} '{subject}' is not an OTA or SynXis booking notice: answer it with draft-reply")
    sent = [n for n, r in st.data["reviews"].items() if r.get("source") == args.message_id
            and r.get("kind") == "ota_note" and r.get("status") == "sent"]
    if sent:
        raise Refused(f"this notice's note #{sent[0]} was already sent to {FRONT_OFFICE}: no second one")
    had = [n for n, r in st.data["reviews"].items() if r.get("source") == args.message_id
           and r.get("kind") == "ota_note" and r.get("status") in (REVIEW_OPEN, "approved")]
    replaces = {str(x) for x in _replaces(args)}
    if [n for n in had if n not in replaces]:
        raise Refused(f"this notice already has its note #{had[0]}: no second one (a note still addressed to the "
                      f"no-reply sender is moved to {FRONT_OFFICE} with --replaces {had[0]})")
    action = notice_action(subject)
    numbers = booking_numbers(args.ref) | booking_numbers(subject)
    if not numbers:
        raise Refused("--ref has no booking number (6+ digits): give the booking_ref written on the rows")
    rows = _dedupe(sheet.rows() + live_rows(live, out))
    hits = rows_for_numbers(rows, numbers)
    if not hits:
        raise Refused(f"ROW NOT ON THE SHEET: no intake row carries {' / '.join(sorted(numbers))}. The note tells "
                      f"the team the booking is on the sheet, so it comes after the rows: sheet-append first "
                      f"(an OTA booking is always accepted, gaps go in column AJ), then ota-note. No draft made.")
    if action == "CANCEL" and not any(r.get("action") == "CANCEL" for r in hits):
        raise Refused(f"NO CANCEL ROW: '{subject}' cancels the booking but its rows ({', '.join(str(r['_row']) for r in hits)}) "
                      f"have no CANCEL: write the CANCEL rows first (sheet-template CANCEL, sheet-append), then "
                      f"ota-note. No draft made.")
    state = booking_state(hits, hits[-1].get("booking_ref", ""))
    if action == "CANCEL":
        state = [r for r in state if r.get("action") == "CANCEL"] or [r for r in hits if r.get("action") == "CANCEL"]
    text = ota_note_text(action, state)
    args.body, args.kind, args.row = None, "ota_note", str(state[0]["_row"])
    args.ref = args.ref or state[0].get("booking_ref", "")
    # Karen, 2026-11-15: "Các email reply đã ghi nhận + bổ sung vào intake sheet, em cho gửi đến haya@haya-hotels.com
    # để tránh bị error": a reply to NOREPLYWyndhamReservations@synxis.com or Agoda's no-reply bounces. The note stays
    # on the notice's thread, to front office alone.
    args.to, args.cc, args.internal, args.sender_only = FRONT_OFFICE, "", True, True
    d = draft_reply(mail, st, args, tg=tg, out=out, text=text)
    new = max((int(n) for n, r in st.data["reviews"].items() if r.get("source") == args.message_id
               and r.get("kind") == "ota_note" and r.get("status") in (REVIEW_OPEN, "approved")
               and n not in had), default=None)
    for old in had:
        review.replaced(mail, st, tg, old, new, out=out)
    return d


SYNXIS_LAST_NAME = re.compile(r"Last\s*Name\s*:[ \t]*([^\r\n]+)", re.I)
SYNXIS_ARRIVAL = re.compile(r"Arrival\s*(?:Date)?\s*:\s*(?:[A-Za-z]+,\s*)?([A-Za-z]+\s+\d{1,2},\s*\d{4}|\d{1,2}/\d{1,2}/\d{4})", re.I)


def notice_rows(mail, m, rows):
    """The intake rows of one notice: by the numbers in its subject, then in its body (a multi-room booking's row may
    carry the OTA's number and the first SynXis number only), then by surname + arrival. (rows, how)."""
    numbers = booking_numbers(m.get("subject", ""))
    hits = rows_for_numbers(rows, numbers) if numbers else []
    if hits:
        return hits, "number"
    try:
        body = (mail.get_message_text(m["id"]).get("body") or {}).get("content", "")
    except Exception:
        return [], "body not readable"
    hits = rows_for_numbers(rows, booking_numbers(body))
    if hits:
        return hits, "number in the email"
    name, arrival = SYNXIS_LAST_NAME.search(body), SYNXIS_ARRIVAL.search(body)
    if name and arrival:
        try:
            raw = arrival.group(1)
            day = (datetime.strptime(raw, "%d/%m/%Y") if "/" in raw else datetime.strptime(raw, "%B %d, %Y"))
        except ValueError:
            return [], "no match"
        surname, when = payments._plain(name.group(1)).strip(), day.strftime("%d/%m/%Y")
        hits = [r for r in rows if surname and surname in payments._plain(r.get("guest_names", ""))
                and (r.get("arrival") or "").strip() == when]
        if hits:
            return hits, f"surname {surname.upper()} + arrival {when}"
    return [], "no match"


def ota_audit(mail, st, rows, days=7, out=print, now=None):
    """ota-audit [--days N], read only (Karen, 14/11: "rất nhiều New booking hoặc cancel bị miss"): every OTA or
    SynXis booking notice in the inbox of the last N days against the intake sheet and Emi's own record. One line per
    notice: OK, CHECK (on the sheet, something to look at) or MISSING (not on the sheet as it should be). Done-ness is
    known for 7 days (processed ids are kept that long)."""
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    notices = [m for m in mail.list_inbox_since(since) if is_ota_notice(_sender(m), m.get("subject", ""))]
    rows = _dedupe(rows)
    drafts = {}
    for n, r in st.data["reviews"].items():
        if r.get("status") != "denied" and r.get("source"):
            drafts.setdefault(r["source"], []).append(f"#{n} {r.get('kind', '')}")
    counts = {"OK": 0, "CHECK": 0, "MISSING": 0}
    out(f"OTA notices in the inbox since {vn(since)} Vietnam time: {len(notices)}")
    for m in notices:
        subject = m.get("subject", "")
        action = notice_action(subject)
        hits, how = notice_rows(mail, m, rows)
        done = st.data["processed"].get(m["id"])
        missing, check = [], []
        if not hits and done is not None and STOP_SALE_LEAK.search(done.get("outcome", "")):
            pass  # dev 26/11: sold after our stop sale, declined, no row by rule
        elif not hits:
            missing.append(f"no row on the sheet ({how})")
        elif action == "CANCEL" and not any(r.get("action") == "CANCEL" for r in hits):
            missing.append("cancelled, but no CANCEL row")
        elif action == "CHANGE" and not any(r.get("action") == "CHANGE" for r in hits):
            check.append("modification: no CHANGE row (fine only if the NEW row was updated before the build)")
        recent = m["receivedDateTime"][:19] >= (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
        if done is None and recent:  # done-ness is only kept 7 days (State.mark_scanned)
            (missing if not hits else check).append("never marked done by Emi")
        mark = "MISSING" if missing else "CHECK" if check else "OK"
        counts[mark] += 1
        where = ", ".join(f"{r['_row']} {r.get('action', '')}" for r in hits[-6:]) or "-"
        if hits and how != "number":
            where += f" (found by {how})"
        out(f"{mark} {vn(m['receivedDateTime'])} {action} | {subject[:80]}\n    rows: {where} | drafts: "
            f"{', '.join(drafts.get(m['id'], [])) or 'none'}" + (f" | done: {done['outcome'][:100]}" if done else "")
            + (f"\n    → {'; '.join(missing + check)}" if missing or check else ""))
    out(f"\nOK {counts['OK']}, CHECK {counts['CHECK']}, MISSING {counts['MISSING']}")
    return counts


def _numbers(subject):
    """booking_numbers, bare: 'Pegas Touristik (#11138234, …)' and 'Pegas 11138234' are the same booking."""
    return {re.sub(r"[^0-9a-z]", "", n.lower()) for n in booking_numbers(subject or "")} - {""}


def reply_audit(mail, st, since, out=print):
    """reply-audit [--since DD/MM/YYYY], read only (dev, 15/11: "CÁC EMAIL 13/11 - CHO EMI CHẠY REPLY HẾT NHÉ, thấy sót
    nhiều lắm"). Every inbox email since `since` (UTC ISO) put against what answers it:
      SENT      a message in Sent Items on its thread, or naming its booking number, sent after it arrived
      DRAFTED   Emi's draft for it still waits on a person (Telegram review or Outlook Drafts)
      DELETED   Emi's draft left Drafts and nothing went out: a person deleted it (look, don't redo blindly)
      NO REPLY  nothing at all: the work list
      noise     spam / OTP / alerts / bounces / Palma / internal closed as such, not listed
    An OTA or SynXis robot notice is answered only by its intake note (ota-note, Karen 14/11)."""
    from .day_check import AUTO_MAIL, AUTO_SENDER
    inbox = [m for m in mail.list_inbox_since(since) if _sender(m) not in PHISHING_SENDERS]
    sent = mail.list_sent_since(since)
    by_conv, by_number = {}, {}
    for s in sent:
        when = s.get("sentDateTime") or s.get("receivedDateTime") or ""
        by_conv.setdefault(s.get("conversationId"), []).append(when)
        for number in _numbers(s.get("subject", "")):  # a new email on the same booking (Odeon's confirmation)
            by_number.setdefault(number, []).append(when)
    reviews = st.data["reviews"]
    counts = {"SENT": 0, "DRAFTED": 0, "DELETED": 0, "NO REPLY": 0, "noise": 0}
    work = []
    out(f"emails in the inbox since {vn(since)} Vietnam time: {len(inbox)}; sent items: {len(sent)}")
    for m in inbox:
        sender, subject, got = _sender(m), m.get("subject", ""), m["receivedDateTime"][:19]
        done = st.data["processed"].get(m["id"])
        outcome = (done or {}).get("outcome", "")
        if (NO_REPLY_OK.search(outcome) or NO_REPLY_THANKS.search(outcome) or AUTO_MAIL.search(subject)
                or AUTO_SENDER.search(sender)):
            counts["noise"] += 1
            continue
        robot = is_ota_robot_notice(sender, subject)
        mine = [n for n, r in reviews.items() if r.get("status") != "denied"
                and (r.get("source") == m["id"] or f"#{n}" in re.findall(r"#\d+", outcome))
                and (not robot or r.get("kind") == "ota_note")]
        times = by_conv.get(m.get("conversationId"), []) + [t for n in _numbers(subject)
                                                             for t in by_number.get(n, [])]
        went = sorted(t for t in times if t[:19] >= got)
        if robot and not mine:
            went = []  # only the intake note answers a robot notice; an old confirmation sent to the guest doesn't
        open_ = [n for n in mine if reviews[n].get("status") != "gone"]
        if robot and mine and not open_:
            went = went or ["note"]  # the note is a signal for the team, nobody has to send it (Karen, 14/11)
        if went or ANSWERED_BY_STAFF.search(outcome):
            mark, why = "SENT", outcome[:60] if not went else "intake note" if went[0] == "note" else f"sent {vn(went[0])}"
        elif open_:
            mark, why = "DRAFTED", ", ".join(f"#{n} {reviews[n].get('status')}" for n in open_) + ": waits on a person"
        elif mine:
            mark, why = "DELETED", ", ".join(f"#{n}" for n in mine) + " left Drafts, nothing on its thread in Sent Items"
        else:
            mark = "NO REPLY"
            why = ("OTA notice without its intake note (ota-note)" if robot else "no draft, nothing sent") + \
                  ("" if done else "; never marked done")
        counts[mark] += 1
        if mark in ("NO REPLY", "DELETED", "DRAFTED"):
            work.append({"id": m["id"], "mark": mark, "subject": subject})
            out(f"{mark} {vn(m['receivedDateTime'])} {sender} | {subject[:90]}\n    id: {m['id']}\n    → {why}"
                + (f"\n    done: {outcome[:140]}" if done else ""))
    out(f"\nSENT {counts['SENT']}, DRAFTED {counts['DRAFTED']}, DELETED {counts['DELETED']}, "
        f"NO REPLY {counts['NO REPLY']}, noise {counts['noise']}")
    return counts, work


OLD_RULE_FROM = "2026-11-13T00:00:00Z"  # the dev's 13/11 rule: OTA notices answered with a confirmation / to the guest


def ota_old_drafts(mail, st, out=print):
    """Drafts written under the 13/11 rule on an OTA or SynXis notice (a confirmation or a reply to the guest's
    email), still open, accepted, or gone from Drafts (a person sent or deleted it). [(n, review, source subject)]."""
    found = []
    for n, r in sorted(st.data["reviews"].items(), key=lambda x: int(x[0])):
        if (r.get("status") not in (REVIEW_OPEN, "approved", "gone") or r.get("kind") == "ota_note" or r.get("how") != "reply"
                or (r.get("opened_at") or "") < OLD_RULE_FROM or not r.get("source")):
            continue
        if r.get("kind") not in ("confirmation", "cancellation", "reply", "request"):
            continue
        try:
            msg = mail.get_message_text(r["source"])
        except Exception as e:
            out(f"#{n}: source email not readable ({str(e).splitlines()[0][:80]}), skipped")
            continue
        sender = ((msg.get("from") or {}).get("emailAddress") or {}).get("address", "")
        if is_ota_robot_notice(sender, msg.get("subject", "")) or (r.get("ota_row") and r.get("kind") == "confirmation"):
            found.append((n, r, msg.get("subject", "")))
    return found


def ota_drafts(mail, sheet, st, tg=None, fix=False, out=print, live=None):
    """ota-drafts [--fix] (dev, 2026-11-14: "các draft cũ nếu cần thì sửa đi"): the 13/11-rule drafts on OTA notices.
    --fix: an open one is denied (out of Drafts) and its notice gets its intake note (ota-note); an accepted one is
    only listed, Karen accepted it herself. A note that can't be written (rows missing) is named, not forced."""
    found = ota_old_drafts(mail, st, out=out)
    notes = {r.get("source"): n for n, r in st.data["reviews"].items()
             if r.get("kind") == "ota_note" and r.get("status") != "denied"}
    found = [f for f in found if not (f[1]["status"] == "gone" and f[1]["source"] in notes)]
    out(f"drafts written to OTA notices under the 13/11 rule (open, accepted, or gone without a note yet): {len(found)}")
    for n, r, subject in found:
        line = f"#{n} {r.get('kind')} [{r.get('status')}] {r.get('ref') or '-'} | {subject[:70]}"
        if not fix:
            out(line)
            continue
        if r["status"] == "approved":
            out(line + " → accepted by Karen: left as it is (deny it on Telegram if it should not go)")
            continue
        if r["status"] != "gone":  # gone: a person sent or deleted it; nothing to deny, the notice still gets its note
            try:
                review.deny(mail, st, tg, n, reason="OTA: intake note instead (Karen 14/11)", by="Emi",
                            out=lambda *_: None)
            except review.ReviewError as e:
                if st.data["reviews"][n]["status"] != "gone":
                    out(line + f" → not denied: {e}")
                    continue
        if r.get("awaiting_pdf"):
            st.drop_awaiting(r.get("ref") or "", int(r.get("row") or 0))
        done_word = "gone from Drafts (sent or deleted by a person)" if r["status"] == "gone" else "denied"
        if r["source"] in notes:
            out(line + f" → {done_word}; its notice already has note #{notes[r['source']]}")
            continue
        args = argparse.Namespace(message_id=r["source"], ref=r.get("ref") or "", replaces="")
        lines = []
        try:
            d = ota_note(mail, sheet, st, args, tg=tg, out=lines.append, live=live)
            notes[r["source"]] = st.review_by_draft(d["id"]) or "?"
            out(line + f" → {done_word}; {' '.join(lines)[:120]}")
        except Refused as e:
            out(line + f" → {done_word}; NO NOTE: {str(e)[:160]}")


def _message_bodies(mail, message_id):
    """The email with uniqueBody (its own text) and hasAttachments; SimMail's get_message_text already has both."""
    get = getattr(mail, "get_message_bodies", None)
    return get(message_id) if get else mail.get_message_text(message_id)


def check_email_answered(st, message_id, outcome, load_message, out=print, load_headers=None, load_bodies=None):
    """done's second check (dev, 2026-11-13): the email has its reply, or the outcome says why not.
    load_bodies() gives the email with uniqueBody and hasAttachments, read for 'NO REPLY: thanks' (dev 27/11).
    load_message() gives the email (sender, subject); None or an error = not readable, said as a GAP.
    load_headers() gives its headers (an OTA robot not named as one, dev 27/11); None or an error = by name only."""
    if NO_REPLY_OK.search(outcome) or ANSWERED_BY_STAFF.search(outcome):
        return
    if MYTOUR_OUTCOME.search(outcome):
        try:
            subject = (load_message() or {}).get("subject", "")
        except Exception as e:
            raise Refused(f"MYTOUR AVAILABILITY: the email couldn't be read ({str(e).splitlines()[0][:120]}). Not marked.")
        if not is_mytour_availability(subject):
            raise Refused(f"NOT A MYTOUR AVAILABILITY REQUEST: {subject[:100]!r} is not '[MYTOUR PARTNER SOLUTION] "
                          f"Xác nhận phòng trống …'. Not marked.")
        # Karen 14/12: an accept/decline request, no row, no ota-note; it still gets its accept or decline
        # (skills/inbox-triage.md), checked below like any email
    if NO_REPLY_THANKS.search(outcome):
        try:
            why = inbound_thanks_refusal((load_bodies or load_message)() or {})
        except Exception as e:
            why = f"the email couldn't be read ({str(e).splitlines()[0][:120]})"
        if why:
            raise Refused(f"NOT ONLY THANKS: {why}. Only an email whose own text is a plain thank-you goes without a "
                          f"reply (dev, 27/11); this one gets its reply (draft-reply …), then done. Not marked.")
        return
    try:
        msg = load_message() or {}
    except Exception as e:
        msg = {}
        out(f"GAP: email not readable for the reply check ({str(e).splitlines()[0][:120]})")
    sender = ((msg.get("from") or {}).get("emailAddress") or {}).get("address", "")
    if STOP_SALE_LEAK.search(outcome):
        declines = {n for n, r in st.data["reviews"].items()
                    if r.get("kind") == "stop_sale_decline" and r.get("status") != "denied"}
        if (any(st.data["reviews"][n].get("source") == message_id for n in declines)
                or set(re.findall(r"#(\d+)", outcome)) & declines):
            return
        raise Refused("STOP SALE LEAK WITHOUT ITS DECLINE: a booking sold after our stop sale gets no row, but the "
                      "partner hears that we can't accept it (dev, 26/11): draft-reply <id> <body> --kind "
                      "stop_sale_decline --ref <ref> (email-templates.md 9c), then done <id> \"STOP SALE LEAK: "
                      "declined #n, no row\". Not marked.")
    headers = {}
    if load_headers is not None and is_ota_sender(sender):
        try:
            headers = load_headers() or {}
        except Exception:
            headers = {}
    ota = is_ota_notice(sender, msg.get("subject", ""), headers)
    if ota and NO_ROW.search(outcome) and not ROW_NAMED.search(outcome):
        raise Refused("OTA BOOKING WITHOUT A ROW: an OTA or SynXis booking notice always gets its rows (OTA bookings "
                      "are always accepted, Karen 04/11) and is never held for a question to Karen. A missing field "
                      "is listed in transfer (column AJ) as 'THIẾU: Country; …' and the row goes in (dev, 13/11). "
                      "Write the rows, then ota-note <id> --ref <booking_ref>, then done with the row numbers. "
                      "Not marked.")
    reviews = st.data["reviews"]
    if ota and is_ota_robot(sender, headers):
        notes = {n for n, r in reviews.items() if r.get("kind") == "ota_note" and r.get("status") != "denied"}
        if any(reviews[n].get("source") == message_id for n in notes) or set(re.findall(r"#(\d+)", outcome)) & notes:
            return
        raise Refused("NO OTA NOTE: an OTA or SynXis notice is answered by its intake note (Karen, 14/11): rows "
                      "first, then 'ota-note <id> --ref <booking_ref>'. The other email of the same booking (the "
                      "Agoda copy of a SynXis notice) names that note: 'same booking as #712'. Not marked.")
    if any(r.get("source") == message_id for r in reviews.values()):
        return
    if any(n in reviews for n in re.findall(r"#(\d+)", outcome)):
        return  # answered by a draft written on another email of the same booking (Agoda + SynXis pair)
    waiting = [v for v in st.open_questions().values() if v.get("message_id") == message_id]
    # dev, 2026-11-15, Anex 113002157 (on request, E-538, no reply at all): "với case on req thì phải draft lại đã
    # nhận dc thông tin". Karen still decides; the operator hears at once that we have the request.
    if waiting and any(operators._ON_REQUEST.search(f"{v.get('ask', '')} {outcome}") for v in waiting):
        raise Refused("ON REQUEST WITHOUT ITS RECEIVED NOTE: an on-request booking waits on Karen for yes or no, "
                      "but the operator gets 'we have received your request and will get back to you shortly' "
                      "now (dev, 15/11; email-templates.md 6c): draft-reply <id> <body> --kind reply --ref <ref>, "
                      "then done <id> \"on request, waiting on Karen E-…, received note #n\". Not marked.")
    if waiting and not ota:
        return  # Karen decides first; her answer brings the draft
    raise Refused("NO REPLY DRAFTED: every email gets its reply, a no-reply sender too (dev, 2026-11-13). Draft it "
                  "first (draft-reply / draft-confirmation; an OTA or SynXis notice: ota-note; another no-reply "
                  "notice is answered to the email printed in the booking, draft-reply finds it). Answered on another email of the same booking → name that "
                  "draft in the outcome ('same booking as #712'). No reply only for: 'NO REPLY: spam' / 'NO REPLY: "
                  "OTP' / 'NO REPLY: alert' / 'NO REPLY: internal' / 'NO REPLY: Palma' (forwarded) / 'NO REPLY: thanks' (the "
                  "email only says thank you, dev 27/11), or 'ANSWERED BY "
                  "STAFF <when>' when a person at HAYA already replied (Sent Items). Not marked.")


def _rows_for_done():
    try:
        return config.sheet().rows() + live_rows(config.live_sheet(), out=lambda *_: None)
    except Exception:
        return None


def mail_find(mail, text, out=print, work_dir=None, days=ATTACHMENT_LOOKBACK_DAYS):
    """Emails matching text in subject, body or sender (Graph search), and, since 2026-11-09, emails whose attached
    file carries it: Graph doesn't search inside a PDF, and front office's vouchers come with no subject, the ref only
    in the PDF (OV613LLPX_11_1: voucher in on 05/11 17:47, booking built 09/11 from Odeon's reminder, guests TBA,
    no offers). The inbox's emails with files of the last `days` days are read once each; their text stays in
    emi-work, so the next search doesn't download them again."""
    work_dir = work_dir or WORK_DIR
    hits = mail.search(text)
    out(f"emails found: {len(hits)} (newest first)")
    for m in hits:
        out(f"\n- id: {m['id']}\n  received: {vn(m.get('receivedDateTime'))}\n  from: {addr(m.get('from'))}"
            f"\n  subject: {m.get('subject', '')}")
    if not _squash(text) or days <= 0:
        return hits
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with_files = [m for m in mail.list_inbox_since(since, with_files=True) if m.get("hasAttachments")]
    except Exception as e:  # network or permission: the subject/body search above still stands, and the gap is said
        out(f"\nGAP: attached files not searched ({str(e).splitlines()[0][:120]}) — read front office's emails "
            f"with files by hand")
        return hits
    with_files.sort(key=lambda m: m.get("receivedDateTime") or "", reverse=True)
    want, seen = _squash(text), {m["id"] for m in hits}
    in_files, downloaded, left = [], 0, 0
    for m in with_files:
        idx = _read_index(work_dir, m["id"])
        if idx is None:
            if downloaded >= ATTACHMENT_SCAN_MAX:
                left += 1
                continue
            downloaded += 1
            try:
                idx = _index_message(mail, m, work_dir)
            except Exception as e:
                out(f"\nGAP: files of {m['id']} ({vn(m.get('receivedDateTime'))}, {addr(m.get('from'))}) not read: "
                    f"{str(e).splitlines()[0][:120]}")
                continue
        names = [f["name"] for f in (idx or {}).get("files", []) if want in _squash(f.get("text"))]
        if names and m["id"] not in seen:
            in_files.append(m)
            seen.add(m["id"])
            out(f"\n- id: {m['id']}\n  received: {vn(m.get('receivedDateTime'))}\n  from: {addr(m.get('from'))}"
                f"\n  subject: {m.get('subject', '') or '(no subject)'}\n  found in attached file: {', '.join(names)}")
    out(f"\nin attached files: {len(in_files)} email(s) (inbox, last {days} days, {len(with_files)} with files, "
        f"{downloaded} read now)")
    if left:
        out(f"NOT ALL READ: {left} email(s) with files not read yet — run mail-find again before saying it isn't here")
    return hits + in_files


def sent_dump(mail, days, path, own_chars=3000, quoted_chars=800, out=print):
    """HAYA's sent mail of the last `days` days, to learn how the team writes each kind of reply. Read-only.
    Per message: time, to/cc, subject, its own text and the start of what it answers. Emi's own drafts
    (category Emi) are marked, so they can be left out of the style study."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    msgs = mail.list_sent_since(since)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    emi_n = 0
    with open(path, "w", encoding="utf-8") as f:
        for i, m in enumerate(msgs, 1):
            full = mail.get_message_bodies(m["id"])
            own = (full.get("uniqueBody") or {}).get("content", "").strip()
            body = (full.get("body") or {}).get("content", "").strip()
            quoted = body[len(own):].strip() if own and body.startswith(own[:50]) else ""
            by_emi = "Emi" in (full.get("categories") or [])
            emi_n += by_emi
            cc = ", ".join(addr(r) for r in full.get("ccRecipients", []))
            f.write(f"\n##### {i} | {vn(m.get('sentDateTime'))} | {'EMI DRAFT' if by_emi else 'staff'}\n"
                    f"to: {', '.join(addr(r) for r in full.get('toRecipients', []))}\n"
                    + (f"cc: {cc}\n" if cc else "")
                    + f"subject: {full.get('subject', '')}\n--- text\n{own[:own_chars]}\n"
                    + (f"--- answering\n{quoted[:quoted_chars]}\n" if quoted else ""))
    out(f"sent since {vn(since)}: {len(msgs)} message(s), {emi_n} written by Emi -> {os.path.abspath(path)} "
        f"({os.path.getsize(path)} bytes)")
    return len(msgs)


def _sender(m):
    return (m.get("from") or {}).get("emailAddress", {}).get("address", "").lower()


def show(mail, message_id, work_dir=None, out=print):
    work_dir = work_dir or WORK_DIR
    target = mail.get_message_text(message_id)
    thread = [m for m in mail.get_thread(target["conversationId"], text=True) if not m.get("isDraft")]
    if not any(m["id"] == message_id for m in thread):
        thread.append(target)
    out(f"thread: {len(thread)} message(s), oldest first. Target = the one marked >>>.")
    opened = set()  # a link quoted again further down the thread is opened once
    for m in thread:
        is_target = m["id"] == message_id
        mark = ">>> " if is_target else ""
        out(f"\n===== {mark}{vn(m.get('receivedDateTime'))} | from {addr(m.get('from'))}")
        out(f"to: {', '.join(addr(r) for r in m.get('toRecipients', []))}")
        if m.get("ccRecipients"):
            out(f"cc: {', '.join(addr(r) for r in m['ccRecipients'])}")
        out(f"subject: {m.get('subject', '')}")
        out(f"id: {m['id']}")
        # Target: full body, so quoted history from outside this mailbox is still there.
        # Earlier messages: only their own new text.
        body = (m.get("body") if is_target else m.get("uniqueBody") or m.get("body")) or {}
        out("")
        out(body.get("content", "").strip())
        # Not gated on hasAttachments: Graph leaves inline images out of it, and a UNC pasted into the
        # body is an inline image (UMA AVD-4246445, 05/11: slip never read, payment not recorded).
        _show_attachments(mail, m, work_dir, out)
        if auto_reply.sharepoint_alert(m.get("subject")):
            # dev 10/12: the notice's links need a sign-in (403) and are never the voucher; 20:25 09/12 Emi read
            # that 403 as "the vouchers can't be opened" though it had read them from the sharing email at 16:55.
            out("\n[SharePoint sharing-link notice: not a voucher, its links are not opened. The file was shared "
                "in an earlier email: mail-find <the number in the file name> finds it and what was done with it]")
        else:
            _show_links(mail, m["id"], body.get("content", ""), work_dir, out, opened)
        _show_pegasys(body.get("content", ""), out, opened)


def _show_pegasys(text, out, opened, client=None):
    """A Pegas robot mail is only a link to the booking on provider.pegasys.pegast.com (dev, 2026-11-20, Pegas
    11120333: three link-only mails on 03–05/11, never entered). With the Pegas account on the host the page is read
    and printed under the mail: guests, dates, room, meal, flights, requests, status. Read only."""
    from . import pegasys
    for bid, guid in pegasys.LINK.findall(text or ""):
        if ("pegasys", bid) in opened:
            continue
        opened.add(("pegasys", bid))
        try:
            client = client or pegasys.from_env()
            lines = pegasys.render_details(bid, client.details(bid, guid))
        except (pegasys.PegasysError, OSError) as e:
            out(f"\n[Pegasys page not read: booking {bid} — {e}. pegas-booking {bid} tries again]")
            continue
        out("\n[Pegasys page, read now]")
        for line in lines:
            out(line)


def _show_links(mail, message_id, text, work_dir, out, opened):
    """A voucher sent as a OneDrive/SharePoint link (dev, 2026-11-09, Odeon 8649178 row 1609 left blank): the file
    is opened with the sign-in's Files.Read.All and read like an attachment. Not opened → the line says so. Either
    way front office is asked to send the PDF attached, not a link (email-templates.md 10)."""
    if not hasattr(mail, "fetch_shared"):
        return
    folder = attachments.message_dir(work_dir, message_id)
    for url in share_links(text):
        if url in opened:
            continue
        opened.add(url)
        try:
            files = mail.fetch_shared(url)
        except httpjson.HttpError as e:
            why = {401: "sign-in has no Files.Read.All yet", 403: "no access: link not shared with sales@, or the "
                   "sign-in has no Files.Read.All yet", 404: "link not found or not shared with sales@"}.get(e.status,
                                                                                                         "error")
            detail = " ".join(e.body.split())[:160]
            out(f"\n[link not opened: {url} — HTTP {e.status}, {why} ({detail}). "
                "Front office: ask for the PDF attached, email-templates.md 10]")
            continue
        for f in files:
            if "data" not in f:
                out(f"\n[link file not saved: {f['name']!r} from {url} — {f['error']}]")
                continue
            path = attachments.save(folder, f)
            out(f"\n[link file saved: {os.path.abspath(path)} ({len(f['data'])} bytes) from {url}]")
            out(attachments.clip(attachments.extract_text(path, f["data"])))


def _show_attachments(mail, m, work_dir, out):
    folder = attachments.message_dir(work_dir, m["id"])
    files = []
    for att in mail.list_attachments(m["id"]):
        if "data" not in att:
            out(f"\n[attachment {att.get('name')!r}: {att.get('@odata.type', '')} — not a file, not saved]")
            continue
        if attachments.skip(att):
            continue
        path = attachments.save(folder, att)
        out(f"\n[attachment saved: {os.path.abspath(path)} ({len(att['data'])} bytes)]")
        out(attachments.clip(attachments.extract_text(path, att["data"])))
        files.append({"name": att.get("name") or "", "text": attachments.search_text(att.get("name"), att["data"])})
    if files:  # mail-find searches this text: a ref printed only inside the file is found later (OV613LLPX_11_1)
        _write_index(work_dir, m, files)


# --- sheet ---

def live_rows(live, out=print):
    """The live intake sheet's rows, read only (dev 30/10); [] with a GAP line when it can't be read."""
    if live is None:
        return []
    try:
        return live.rows()
    except Exception as e:  # not shared yet (403), network: look on Emi's own sheet only, and say so
        out(f"GAP: live intake sheet not readable ({str(e).splitlines()[0][:120]}) — looked on Emi's sheet only; "
            "a booking from before 22/10 may be there")
        return []


def direct_ref(sheet, live=None, out=print):
    """The next booking_ref for a direct guest: HAYA-D + a running number, counted over Emi's sheet and the live
    one (dev 30/10, live sheet row 2). The live sheet must be readable: a number taken there must not repeat."""
    rows = sheet.rows()
    if live is not None:
        try:
            rows += live.rows()
        except Exception as e:
            raise Refused(f"live intake sheet not readable ({str(e).splitlines()[0][:120]}): a direct booking's "
                          "number can't be picked without it") from None
    nums = [m.group(1) for r in rows for p in schema.ref_parts(r.get("booking_ref") or "")
            if (m := re.fullmatch(r"HAYA-D(\d+)", p.strip(), re.I))]
    width = max([3] + [len(n) for n in nums])
    ref = f"HAYA-D{max([0] + [int(n) for n in nums]) + 1:0{width}d}"
    out(f"{ref}  (highest so far: {max(nums, key=int) if nums else 'none'}). Write the row with sheet-append "
        f"before asking for the next one.")
    return ref


def _where(r):
    return f"live row {r['_row']}" if r.get("_sheet") == "live" else f"row {r['_row']}"


def sheet_find(sheet, text, out=print, live=None):
    """booking_ref, guest_names or confirmation_no containing text, or arrival equal to it (DD/MM/YYYY): a guest
    writing with the OTA's own number and a Cyrillic name is found by the arrival date (dev 30/10, Booking.com
    5486733008, on the sheet only as SynXis 92777EF003114 'Anna Ivanova').
    Accents and word order don't count (dev 10/11: 'Edita Šarenac' writing with Booking.com 5859857089 was live
    row 1792 'EDITA SARENAC', SynXis 92777EF003335 (Booking.com), and the draft said 'not found on the sheet').
    The EZFOLIO group code too, whole, with or without '#' (dev 28/11: front office asked about 'mã đoàn 31280';
    Emi answered 'not on the intake sheet' though it was live row 2356, Mytour H7232588)."""
    t = text.strip()
    words = payments._plain(t).split()
    code = t.lstrip("#").strip()
    match = lambda r: (any(words and all(w in payments._plain(r.get(c, "")) for w in words)
                           for c in ("booking_ref", "guest_names", "confirmation_no"))
                       or t == r.get("arrival", "").strip()
                       or (code and code in {str(r.get(c) or "").strip().lstrip("#")
                                             for c in ("ezfolio_group_code", "Group code")}))
    hits = [r for r in sheet.rows() if match(r)]
    found_live = [r for r in live_rows(live, out) if match(r)]
    out(f"rows found: {len(hits)}" + (f" on Emi's sheet, {len(found_live)} on the live sheet (read only; "
                                       "'_sheet': 'live')" if live is not None else ""))
    for r in hits + found_live:
        out(json.dumps({k: v for k, v in r.items() if v}, ensure_ascii=False))
    if not (hits or found_live) and re.fullmatch(r"[A-Za-z]{0,4}\d{6,}\w*", t):
        out("NOT FOUND BY NUMBER — not yet 'not on the sheet'. An OTA booking is often on the sheet only under its "
            "SynXis number ('SynXis 92777EF003335 (Booking.com)', no Booking.com number). Run sheet-find <guest "
            "surname> and sheet-find <arrival DD/MM/YYYY> (the Booking.com / Agoda message prints the stay), and "
            "mail-find this number for the SynXis notice.")
    return hits + found_live


def expand_booking(data):
    """{"booking": {shared columns}, "room_lines": [{room columns}, ...]} -> one row per room type.
    A plain list of rows (or one row) passes through unchanged."""
    if isinstance(data, dict) and "room_lines" in data:
        shared = data.get("booking") or {}
        lines = data["room_lines"]
        if not lines:
            raise Refused("room_lines is empty: one entry per room type")
        return [{**shared, **line} for line in lines]
    return [data] if isinstance(data, dict) else list(data)


BACKDATED_DAYS = 2


def _earlier_arrivals(sheet, records):
    """{booking_ref: arrivals on its rows already on the sheet}, read only when a CHANGE needs it (F-04)."""
    refs = {rec.get("booking_ref") for rec in records if rec.get("action") == "CHANGE" and rec.get("booking_ref")}
    if not refs:
        return {}
    rows = sheet.rows()
    return {ref: {str(r.get("arrival", "")).strip() for r in rows if _parts(r.get("booking_ref")) & _parts(ref)
                  and str(r.get("arrival", "")).strip()} for ref in refs}


# A CANCEL that is HAYA's own decline, not the sender's cancellation (build_watch.DECLINE_REASON, its notes)
OWN_DECLINE = re.compile(r"no availability|cannot be accommodated|declined at once|no room", re.I)


def check_rows(sheet, records, fresh=True):
    """Check every row against tools/intake_schema.py; all problems at once, so one fix covers them.
    fresh=True: rows about to be written (not sheet-update of a row already there)."""
    codes = schema.room_codes(sheet)
    errors, warnings = [], []
    earlier = _earlier_arrivals(sheet, records)
    for i, rec in enumerate(records, 1):
        unknown = sorted(set(rec) - set(sheet.header) - {"_row"})
        label = f"row {i} ({rec.get('room_code') or 'no room_code'})"
        if unknown:
            errors.append(f"{label}: not sheet columns {unknown} — run sheet-schema for the exact names")
        e, w = schema.check_row(rec, codes, earlier_arrivals=earlier.get(rec.get("booking_ref")))
        if not fresh:  # a row written before 30/10 without COD: updating another cell isn't blocked by it
            w += [x for x in e if x.startswith("COD:")]
            e = [x for x in e if not x.startswith("COD:")]
        received = schema._date(rec.get("received_at") or "", "%d/%m/%Y %H:%M")
        if fresh and rec.get("action") == "NEW" and received and (
                (_today_vn() - received.date()).days > BACKDATED_DAYS):
            # audit 30/10 (F-03): NEW rows dated back to the original email for bookings HAYA already had
            w.append(f"received_at: {rec['received_at']} — a NEW dated {(_today_vn() - received.date()).days} days "
                     f"back. If the thread shows HAYA already has this booking (its confirmation, a confirmation "
                     f"number or group code, a modification, a payment, the guest in house), it is in EZFOLIO: "
                     f"CHANGE rows with 'original booking not on the sheet', not NEW (booking-intake.md)")
        if (fresh and rec.get("action") == "CHANGE" and str(rec.get("channel_type") or "").strip() in ("TA", "Direct")
                and re.search(r"original booking not on the sheet", str(rec.get("missing_info") or ""), re.I)
                and not str(rec.get("ezfolio_group_code") or "").strip()
                and not str(rec.get("confirmation_no") or "").strip()
                and not re.search(r"HAYA confirmed", str(rec.get("internal_notes") or ""), re.I)):
            # dev 21/11, row 2521 (Turtle Adventure TA-08Jan2027-GGT06): a deposit on a booking HAYA had only quoted
            # went in as CHANGE; the build tool found no group anywhere and stopped. A payment slip alone doesn't
            # show HAYA has the booking: its confirmation (group code, confirmation no.) does.
            e = e + ["action: CHANGE 'original booking not on the sheet' for a travel agency or direct guest with "
                     "no group code and no confirmation number: if HAYA only quoted and the sender accepted or "
                     "paid, the booking was never entered — NEW rows (booking-intake.md, 'Quote accepted'). If "
                     "the thread does show HAYA's own confirmation, put its group code or confirmation no. on the "
                     "row, or write 'HAYA confirmed on DD/MM (<how>)' in internal_notes"]
        if fresh and rec.get("action") == "CANCEL" and build_watch.is_ota(rec) and OWN_DECLINE.search(" ".join(
                str(rec.get(k) or "") for k in ("what_changed", "Cancellation Reason", "internal_notes"))):
            # dev 25/11, Booking.com 5349803632 / SynXis 92777EF003597 (live row 2572): CANCEL "No availability"
            # written by Emi with no cancellation email; SynXis still said Confirmed and the guest arrived
            e = e + ["action: CANCEL on an OTA / B2B booking because of no room or Emi's own decline: refused (dev "
                     "25/11, R2572). An OTA booking is entered exactly as the OTA's email says; a CANCEL row only "
                     "from the OTA's (or SynXis's) own cancellation email. No room in EZFOLIO → leave the NEW rows, "
                     "the question goes to Karen (build-stuck)"]
        if fresh and rec.get("action") == "NEW" and str(rec.get("channel_type") or "").strip() == "Tour operator":
            gate = operators.on_request_gate(rec, sheet.header)
            if gate:
                e = e + [gate]
        errors += [f"{label}: {x}" for x in e]
        warnings += [f"{label}: {x}" for x in w]
    if len({r.get("booking_ref", "") for r in records}) > 1:
        errors.append("rows of one booking must share one booking_ref")
    # 30/10: MG AGIN2194622610520001 went in as rows 857-858, two identical room_lines, each the whole booking
    seen = {}
    for i, rec in enumerate(records, 1):
        key = json.dumps({k: str(v).strip() for k, v in rec.items() if k != "_row"}, sort_keys=True)
        code = rec.get("room_code") or "no room_code"
        if key in seen:
            errors.append(f"row {i} ({code}): same as row {seen[key]} — one room_lines entry per room type, "
                          f"'rooms' says how many; delete the copy")
        else:
            seen[key] = i
    codes_seen = [rec.get("room_code") for rec in records if rec.get("room_code")]
    for code in sorted({c for c in codes_seen if codes_seen.count(c) > 1}):
        warnings.append(f"room_code {code} on {codes_seen.count(code)} rows — one room_lines entry per room type "
                        f"with 'rooms' = how many; two entries only when the rate, dates or meal differ")
    return errors, warnings


def sheet_check(sheet, data, out=print):
    records = expand_booking(data)
    errors, warnings = check_rows(sheet, records)
    for w in warnings:
        out(f"WARNING {w}")
    if errors:
        raise Refused("fix these, then run sheet-check again:\n  " + "\n  ".join(errors))
    out(f"OK: {len(records)} row(s) pass the checks")
    return records


def sheet_rows(sheet, first, last=None, out=print):
    """Rows first..last as they are on the sheet, filled cells only. Read-only."""
    rows = [r for r in sheet.rows() if r["_row"] >= first and (last is None or r["_row"] <= last)]
    for r in rows:
        out(f"row {r['_row']}: " + json.dumps({k: v for k, v in r.items() if v and k != "_row"}, ensure_ascii=False))
    out(f"{len(rows)} row(s)")


def change_replay(rows, out=print):
    """Every CHANGE email on the sheet, against the booking as it stood before it, through the CHANGE checks that
    compare with the booking (keep_room_types). Read only. Run it after a new CHANGE rule: a rule tried on the one
    case that prompted it collided with others (dev, 2026-11-10: 'never TW-DLX to agencies' + a backfill 'TA' +
    09/11's 'TA Deluxe Twin = DLX-SV' wrote row 1784 DLX-SV)."""
    def when(r):
        try:
            return datetime.strptime(str(r.get("received_at", "")).strip(), "%d/%m/%Y %H:%M")
        except ValueError:
            return None
    groups = {}
    for r in rows:
        if r.get("action") == "CHANGE" and when(r) and _parts(r.get("booking_ref")):
            groups.setdefault((min(_parts(r["booking_ref"])), r["received_at"]), []).append(r)
    checked = refused = 0
    for recs in groups.values():
        mine, at = _parts(recs[0]["booking_ref"]), when(recs[0])
        earlier = sorted((x for x in rows if _parts(x.get("booking_ref")) & mine and when(x) and when(x) < at
                          and x.get("action") in ("NEW", "CHANGE", "EXISTING BOOKING")),
                         key=lambda x: (when(x), x["_row"]))
        if not earlier:
            continue
        checked += 1
        try:
            keep_room_types(recs, [x for x in earlier if when(x) == when(earlier[-1])])
        except Refused as e:
            refused += 1
            out(f"rows {', '.join(str(r['_row']) for r in recs)} ({recs[0].get('ez_status') or 'no ez_status'}): {e}")
    out(f"{refused} of {checked} CHANGE emails would be refused today")
    return refused


def sheet_audit(sheet, first_row=3, out=print):
    """Check rows already on the sheet (from first_row on) with the same rules as sheet-check, one line each.
    For finding rows written before a rule existed, or by hand."""
    codes = schema.room_codes(sheet)
    bad = 0
    rows = [r for r in sheet.rows() if r["_row"] >= first_row]
    for r in rows:
        e, w = schema.check_row(r, codes)
        if not (e or w):
            continue
        bad += bool(e)
        out(f"row {r['_row']} {r.get('action', '')} {r.get('booking_ref') or '(no ref)'} "
            f"{r.get('room_code') or ''}".rstrip()
            + "".join(f"\n  ERROR {x}" for x in e) + "".join(f"\n  warning {x}" for x in w))
    out(f"\n{len(rows)} row(s) checked from row {first_row}: {bad} with errors")
    return bad


# Cached: one payments-due over 1,060 rows made 1.1 million calls, 17 s, and the host's shell calls stop at 30 s.
@functools.lru_cache(maxsize=None)
def _parts(ref):
    """The reference numbers in a booking_ref, for matching. Rows written the live sheet's way name the channel
    before each number ('Booking.com 5486733008 / SynXis 92777EF003114', 'SynXis 92777EF002779 (Booking.com
    5550972513)', 'MG AGSG0528672610514149 / HB2610327806'): each number counts on its own. A TA code with
    spaces ('Thu1230 TVR149') stays whole, and dates ('23/11-26/11') never count."""
    ref = (ref or "").strip()
    out = {p.lower() for p in schema.ref_parts(ref)}
    if re.match(r"[^\d\s]+\s", ref):
        out |= {n.lower() for n in schema.ref_numbers(ref)
                if re.search(r"[A-Za-z]", n) or len(re.sub(r"\D", "", n)) >= 6}
    return frozenset(out)


def booking_state(rows, ref):
    """The booking as it stands: the rows of the last email written for this ref (one per room type).
    Each number counts on its own: '1783017402' finds '1783017402 / 92777EF002717'."""
    mine = _parts(ref)
    hits = [r for r in rows if mine and _parts(r.get("booking_ref")) & mine]
    if not hits:
        return []
    key = (hits[-1].get("action"), hits[-1].get("received_at"))
    state = []
    for r in reversed(hits):
        if (r.get("action"), r.get("received_at")) != key:
            break
        state.insert(0, r)
    return state


# Copied from the booking's current rows onto a CHANGE / CANCEL row where left blank (Rules tab: "repeat the
# full new booking details for CHANGE"). Live sheet 2026-10-27: CHANGE rows with no company, channel, rates or
# adults; CANCEL rows with no group code and without the Indian or child surcharge. Not copied: what the new
# email itself says (transfer, requests, status, notes).
CARRY_BOOKING = ("channel_type", "company", "contact_person", "company_email", "ezfolio_group_code",
                 "confirmation_no", "guest_names", "nationality", "arrival", "departure", "nights", "prepaid",
                 "invoice_details", "COD")
# Payment 1 / 2 and their dates are not carried room by room: payments_of_booking puts them on the first room row
# (dev 09/11).
CARRY_ROOM = ("room_code", "rooms", "meal_plan")
# Copied as a block, only when its first column is blank: a change that sets a new rate (a surcharge waived)
# must not get the old surcharge back.
CARRY_BLOCKS = (("adults", "children", "child_ages"),
                ("rate_per_night_vnd", "rate_source", "discount_promo", "Average rate per night after discount",
                 "surcharge", "Surcharge amount", "total_vnd"))


# Tracy audit 29/10: Karen's EZFOLIO tool copies only the LATEST CHANGE row's notes into the Notice, so every
# CHANGE row (not only a tour operator's) holds the full notes 1-8 and its own rate fields.
CHANGE_OWN = ("notes", "rate_source", "rate_per_night_vnd", "Average rate per night after discount", "total_vnd",
              "status", "nights", "meal_plan")


def _blank(v):
    return not str(v if v is not None else "").strip()


def carry_over(records, state, out=print):
    """Fill the blanks of CHANGE / CANCEL rows from the booking's current rows; returns the rows to write.
    A CANCEL given as one line with no room_code becomes one CANCEL row per room line of the booking."""
    if not state:
        return records
    if (len(records) == 1 and records[0].get("action") == "CANCEL" and _blank(records[0].get("room_code"))
            and len(state) > 1):
        records = [dict(records[0], room_code=r.get("room_code", "")) for r in state]
    for rec in records:
        if rec.get("action") not in ("CHANGE", "CANCEL"):
            continue
        same = [r for r in state if r.get("room_code") == rec.get("room_code")]
        if not same and _blank(rec.get("room_code")) and len(state) == 1:
            same = state
        cols = [k for k in CARRY_BOOKING if _blank(rec.get(k))]
        if same:
            cols += [k for k in CARRY_ROOM if _blank(rec.get(k))]
            for block in CARRY_BLOCKS:
                if _blank(rec.get(block[0])):
                    cols += [k for k in block if _blank(rec.get(k))]
        src = (same or state)[0]
        filled = [k for k in cols if not _blank(src.get(k))]
        for k in filled:
            rec[k] = src[k]
        if rec["action"] == "CANCEL":
            rec["Remaining amount"] = "0"  # dev 30/10: 22 CANCEL rows kept the full total
        if filled:
            out(f"{rec['action']} {rec.get('room_code') or ''}: blanks copied from {_where(src)}: "
                f"{', '.join(filled)}")
    return records


def fill_group_code(records, rows, group_cols, out=print):
    """CHANGE / CANCEL rows carry the group code in every group-code column (Tracy audit 29/10). Not on the
    booking's latest rows -> any earlier row of the booking (the NEW row usually has it)."""
    for rec in records:
        if rec.get("action") not in ("CHANGE", "CANCEL"):
            continue
        code = next((rec.get(c) for c in group_cols if not _blank(rec.get(c))), "")
        if not code:
            mine = _parts(rec.get("booking_ref"))
            earlier = [r for r in rows if mine and _parts(r.get("booking_ref")) & mine
                       and any(not _blank(r.get(c)) for c in group_cols)]
            if earlier:
                src = earlier[-1]
                code = next(src[c] for c in group_cols if not _blank(src.get(c)))
                out(f"{rec['action']} {rec.get('room_code') or ''}: group code {code} from row {src['_row']}")
        if code:
            for c in group_cols:
                if _blank(rec.get(c)):
                    rec[c] = code
    return records


def _group_codes(r, group_cols):
    return {str(r.get(c) or "").strip() for c in group_cols} - {""}


def own_ref(rec, rows, group_cols, out=print):
    """A CHANGE / CANCEL row carries the booking's own ref, never its EZFOLIO group code (dev 07/11). The build tool
    matches a row to its group by booking_ref: Amara rows 1614/1615 written as '30124' stopped because group 30124
    belongs to 'AMARA 14-16/12 (no agency code)'; Ohmyhotel CANCEL 1595 '28286' (booking V26090710084H01) waited on
    approval; the name change of S26082711291H01, once as '27984' (1594) and once under its number (1634), was
    written twice. A ref that is a group code on rows holding another ref becomes that ref."""
    ref = str(rec.get("booking_ref") or "").strip()
    if rec.get("action") not in ("CHANGE", "CANCEL") or not ref:
        return ref
    mine = _group_codes(rec, group_cols)
    if mine and ref not in mine:
        return ref
    owners = [r for r in rows if ref in _group_codes(r, group_cols)
              and str(r.get("booking_ref") or "").strip() not in ("", ref)]
    if not owners:
        return ref
    src = next((r for r in owners if r.get("action") != "EXISTING BOOKING"), owners[0])
    real = src["booking_ref"].strip()
    out(f"{rec['action']} {rec.get('room_code') or ''}: booking_ref {ref} is the EZFOLIO group code; the booking is "
        f"{real} ({_where(src)}), written as that")
    for c in group_cols:
        if _blank(rec.get(c)):
            rec[c] = ref
    rec["booking_ref"] = real
    return real


NEWS = ("guest_names", "arrival", "departure", "room_code", "rooms", "adults", "children", "child_ages", "meal_plan",
        "nationality", "arrival_time", "special_requests", "rate_per_night_vnd", "total_vnd", "surcharge",
        "Surcharge amount")


REQUESTS = ("arrival_time", "special_requests")
ARROW = re.compile(r"([^;→]+?)\s*→\s*([^;]+)")


def _arrows(text):
    return {(" ".join(a.split()).casefold(), " ".join(b.split()).casefold())
            for a, b in ARROW.findall(str(text or ""))}


PAID = re.compile(r"payment|paid|deposit|balance|slip|UNC|remittance|thanh toán|chuyển khoản|cọc", re.I)


def _same(a, b):
    return " ".join(str(a or "").split()).casefold() == " ".join(str(b or "").split()).casefold()


def check_not_a_repeat(records, state):
    """A CHANGE that says nothing the booking's current rows don't already say is a chase or a second email about
    the same change, not a change (Ohmyhotel S26082711291H01, 06/11: the name change on row 1594 at 06:29 and again
    on row 1634 at 16:42). A payment always passes."""
    changes = [r for r in records if r.get("action") == "CHANGE"]
    if not changes or not state or len(changes) != len(records) or any(
            r.get(p) for r in changes for p in schema.PAYMENT) or any(
            PAID.search(str(r.get("what_changed") or "")) for r in changes):
        return
    for rec in changes:
        old = [s for s in state if s.get("room_code") == rec.get("room_code") and s.get("action") != "CANCEL"]
        if not old or any(not _same(rec.get(k), old[0].get(k)) for k in NEWS if k not in REQUESTS):
            return
        # the second Ohmyhotel row put the change itself in special_requests: the same "old → new" in what_changed
        # is the same change whatever the request cells say
        same_change = _arrows(rec.get("what_changed")) and _arrows(rec.get("what_changed")) == _arrows(
            old[0].get("what_changed"))
        if not same_change and any(not _same(rec.get(k), old[0].get(k)) for k in REQUESTS):
            return
    src = state[0]
    raise Refused(f"{changes[0].get('booking_ref')}: this CHANGE repeats {_where(src)} ({src.get('received_at', '')}) "
                  f"cell for cell: a chase or a second email about the same change, not a new one. No row: mark the "
                  f"email done (built → the confirmation comes from job 2; stuck → build-stuck). If the email does "
                  f"change something, put it in its column")


ROOM_WORDS = re.compile(r"room|phòng|hạng|twin|double|triple|quad|suite|deluxe|superior|standard|family", re.I)
ROOM_MOVE = re.compile(r"→|->|chang|upgrad|downgrad|replac|remov|add|adjust|split|mix|lock|more|instead|swap|extra|"
                       r"đổi|thay|nâng|chuyển|thêm|bớt|bỏ|tách", re.I)
ROOM_GONE = re.compile(r"→|->|remov|cancel|drop|replac|instead|release|no longer|bỏ|hủy|huỷ|thay|bớt", re.I)


def keep_room_types(records, state):
    """A CHANGE keeps the booking's room types unless the email changes them, and says so in what_changed.
    - A type that appears or swaps: what_changed names a room and a move (dev, 2026-11-10, Ohmyhotel
      V26082610068H01: a pick-up request went on CHANGE row 1784 as DLX-SV, the booking being TW-DLX on row 1459,
      and the build tool stopped to move 2 rooms to another type).
    - A type left out: the CHANGE is the whole booking as it stands, so a type it leaves out is gone (the scan of
      10/11: AAT261116.553 row 250 'add 2 children' and 141C0127Y row 668 'fix child surcharge' each wrote one room
      type of three). what_changed names that type or its removal.
    A payment CHANGE leaving a type out is refused earlier in sheet_append."""
    changes = [r for r in records if r.get("action") == "CHANGE"]
    old = {s.get("room_code") for s in state or [] if s.get("action") != "CANCEL" and s.get("room_code")}
    new = {r.get("room_code") for r in changes if r.get("room_code")}
    if not changes or not old or not new or new == old:
        return
    said = " ".join(str(r.get("what_changed") or "") for r in changes)
    src, ref = state[0], changes[0].get("booking_ref")
    room_named = ROOM_WORDS.search(said) or any(c.lower() in said.lower() for c in old | new)
    if new - old and not (room_named and ROOM_MOVE.search(said)):
        raise Refused(f"{ref}: the booking is {', '.join(sorted(old))} ({_where(src)}); this CHANGE writes "
                      f"{', '.join(sorted(new))} and what_changed says nothing about a room change. A CHANGE keeps the "
                      f"booking's room_code: copy it from {_where(src)}, or leave room_code blank for a one-type "
                      f"booking and sheet-append copies it. Only when the email itself changes the room type, "
                      f"what_changed says it ('Room type {sorted(old)[0]} → {sorted(new - old)[0]}'). An OTA's or B2B "
                      f"site's 'Deluxe Twin Sea View' is TW-DLX; only a travel company's 'Deluxe Twin' is DLX-SV")
    gone = sorted(c for c in old - new if c.lower() not in said.lower())
    if gone and not (new - old) and not ROOM_GONE.search(said):  # a stated swap (passed above) replaces the old type
        raise Refused(f"{ref}: the booking also has {', '.join(gone)} ({_where(src)}), which this CHANGE leaves out. A "
                      f"CHANGE repeats every room type of the booking as it stands (one room_lines entry each, copied "
                      f"from {_where(src)}); a type the email removes is named in what_changed ('{gone[0]} "
                      f"removed')")


PROVISIONAL = re.compile(r"provisional|tạm tính|giá tạm", re.I)


def keep_known_rate(records, rows, group_cols):
    """A provisional TA-card figure is for a booking with no price at all (dev 04/11), never for one that has one.
    Ohmyhotel #27984, 06/11: a name change carried 'TA card rate, provisional' 1,900,000 on CHANGE row 1594, and the
    build tool wrote it into EZFOLIO over the booking's 1,487,500 (row 1436). The booking is found by its numbers or
    its group code (that row had the group code as its ref)."""
    def codes(r):
        return {str(r.get(c) or "").strip() for c in group_cols} - {""}
    for rec in records:
        if rec.get("action") != "CHANGE":
            continue
        if not PROVISIONAL.search(" ".join(str(rec.get(k) or "") for k in ("notes", "missing_info", "rate_source"))):
            continue
        mine, code = _parts(rec.get("booking_ref")), codes(rec)
        rate = operators._amount(rec.get("rate_per_night_vnd"))
        if rate and any((mine & _parts(r.get("booking_ref")) or code & codes(r) or mine & codes(r))
                        and r.get("room_code") == rec.get("room_code") and r.get("action") != "CANCEL"
                        and operators._amount(r.get("rate_per_night_vnd")) == rate for r in rows):
            # dev 21/11, Trip.com 1539369423489374 (row 2471): the booking's own price carried forward replaces
            # nothing. Its NEW row was provisional (SynXis figure, no Ebooking), so the pick-up CHANGE had to say
            # "provisional" for sheet-check and was refused here for it, three runs in a row.
            continue
        known = [r for r in rows
                 if (mine & _parts(r.get("booking_ref")) or code & codes(r) or mine & codes(r))
                 and r.get("room_code") == rec.get("room_code") and operators._amount(r.get("rate_per_night_vnd"))
                 and r.get("action") != "CANCEL"
                 and not PROVISIONAL.search(" ".join(str(r.get(k) or "") for k in ("notes", "missing_info", "rate_source")))]
        built = [r for r in rows if (mine & _parts(r.get("booking_ref")) or code & codes(r) or mine & codes(r))
                 and (r.get("pdf_link") or "").strip()]
        if not known and built:
            # dev 16/11, Ohmyhotel S26082711285H01: a built booking with no price on the sheet has the PDF's
            raise Refused(f"TAKE THE PDF'S PRICE: {rec.get('booking_ref')} is built in EZFOLIO ({_where(built[-1])} has "
                          f"its pdf_link) but no row has its price. The price is the EZFOLIO PDF's, not the TA card: "
                          f"pdf-fetch {built[-1]['_row']}, then total = the PDF total, rate = total ÷ nights ÷ rooms, "
                          f"notes item 6 'Price from the EZFOLIO PDF, group <code>' (booking-intake.md, Rates)")
        if known and operators._amount(known[-1].get("rate_per_night_vnd")) != operators._amount(rec.get("rate_per_night_vnd")):
            src = known[-1]
            raise Refused(f"CHANGE {rec.get('room_code') or ''}: the booking already has its price, "
                          f"{operators._amount(src.get('rate_per_night_vnd')):,} per night on {_where(src)}; a "
                          f"provisional TA-card figure never replaces it (the build tool would write it into EZFOLIO). "
                          f"Copy that rate, its total and rate_source, unless this email gives a new price")


def verify_appended(sheet, records):
    """Read the sheet back after a write: every row written must be there with its key cells (Tracy audit 29/10:
    re-read, write, verify)."""
    keys = ("action", "booking_ref", "received_at", "room_code", "total_vnd")
    rows = sheet.rows()
    missing = [rec for rec in records
               if not any(all(str(r.get(k, "")).strip() == str(rec.get(k, "") or "").strip() for k in keys)
                          for r in rows)]
    if missing:
        raise Refused(f"wrote {len(records)} row(s) but {len(missing)} not found on the sheet afterwards "
                      f"({', '.join(str(m.get('room_code') or '?') for m in missing)}): check with sheet-find "
                      f"before writing again, never append twice")


PAY_COLUMNS = ("Payment 1", "Payment 2")
LEFT = "Remaining amount"


def _digits(v):
    v = str(v or "").strip()
    return int(v) if v.isdigit() else None


def _on_first_row(lines, out=print, cols=PAY_COLUMNS + (LEFT,)):
    """Payment 1, Payment 2 and Remaining amount once per booking, at full amount, on the first room row; the other
    room rows leave them blank (dev 09/11, Quang Tool payment_split_across_rows: Footprint 111W1126P's 10,000,000
    slip was 4,600,000 on the TPL row and 5,400,000 on the QPL row). Amounts found on several rows are added up."""
    if len(lines) < 2:
        return lines
    lines = [dict(line) for line in lines]
    moved = []
    for col in cols:
        have = [line for line in lines if not _blank(line.get(col))]
        if not have or (len(have) == 1 and have[0] is lines[0]):
            continue
        amounts = [_digits(line.get(col)) for line in have]
        if None in amounts:
            raise Refused(f"{col}: VND digits only, not {[line.get(col) for line in have]!r}")
        when = next((line.get(f"{col} date + time") for line in have if not _blank(line.get(f"{col} date + time"))),
                    "") if col != LEFT else None
        for line in lines[1:]:
            line[col] = ""
            if when is not None:
                line[f"{col} date + time"] = ""
        lines[0][col] = str(sum(amounts))
        if when is not None:
            lines[0][f"{col} date + time"] = lines[0].get(f"{col} date + time") or when
        moved.append(f"{col} {sum(amounts):,}")
    if moved:
        out(f"{', '.join(moved)}: for the whole booking, on the first room row "
            f"({lines[0].get('room_code') or '?'}); the other room rows left blank")
    return lines


def split_payments(data, out=print):
    """A slip in `booking` is one payment for the whole booking: written once, at full amount, on the first room
    row, with the booking's Remaining amount (total of the room rows − the payments); the other room rows leave
    them blank (dev 09/11, replaces Tracy 31/10's share by total_vnd). Never the slip on every row: Footprint
    141C0127Y rows 845-847 had 15,825,000 three times."""
    if not isinstance(data, dict) or len(data.get("room_lines") or []) < 2:
        return data
    shared, lines = dict(data.get("booking") or {}), [dict(line) for line in data["room_lines"]]
    pays = [p for p in PAY_COLUMNS if not _blank(shared.get(p)) and all(_blank(line.get(p)) for line in lines)]
    for p in pays:
        if _digits(shared[p]) is None:
            raise Refused(f"{p}: VND digits only, not {shared[p]!r}")
        lines[0][p] = str(shared.pop(p)).strip()
        lines[0][f"{p} date + time"] = (lines[0].get(f"{p} date + time")
                                        or shared.pop(f"{p} date + time", ""))
        shared.pop(f"{p} date + time", None)
    if not _blank(shared.get(LEFT)) and all(_blank(line.get(LEFT)) for line in lines):
        lines[0][LEFT] = str(shared.pop(LEFT)).strip()
    elif pays and all(_blank(line.get(LEFT)) for line in lines):
        totals = [_digits(line.get("total_vnd")) for line in lines]
        if all(totals):
            paid = sum(_digits(lines[0].get(p)) or 0 for p in PAY_COLUMNS)
            lines[0][LEFT] = str(sum(totals) - paid)
        shared.pop(LEFT, None)
    lines = _on_first_row(lines, out)
    if any(not _blank(lines[0].get(c)) for c in PAY_COLUMNS + (LEFT,)):
        for line in lines[1:]:
            for c in PAY_COLUMNS + tuple(f"{p} date + time" for p in PAY_COLUMNS) + (LEFT,):
                line.setdefault(c, "")
    return {**data, "booking": shared, "room_lines": lines}


def payments_of_booking(records, current, out=print):
    """CHANGE / CANCEL rows: the payments already received ride on the first room row of every new email's rows
    (the build tool reads the latest CHANGE row), the other room rows blank (dev 09/11). Not given in this email →
    the booking's latest rows: added up when they were shared out by room (rows written before 09/11), one of them
    when the same slip was on every row."""
    mine = [rec for rec in records if rec.get("action") in ("CHANGE", "CANCEL")]
    if not mine or not current:
        return records
    # one row per room type, the last: PMQ Loan1107TUS's 09/11 email wrote rows 1718-1721, two sets of the same
    # two room types, and adding all four counted the slips twice
    last = {}
    for r in current:
        last[r.get("room_code") or r.get("_row")] = r
    current = list(last.values())
    booking_total = sum(_digits(r.get("total_vnd")) or 0 for r in current)
    for p in PAY_COLUMNS:
        if any(not _blank(rec.get(p)) for rec in mine):
            continue
        have = [r for r in current if _digits(r.get(p))]
        if not have:
            continue
        amounts = [_digits(r.get(p)) for r in have]
        amount = sum(amounts)
        if len(set(amounts)) == 1 and len(amounts) > 1 and booking_total and amount > booking_total:
            amount = amounts[0]  # the whole slip on every room row (before 31/10)
        mine[0][p] = str(amount)
        mine[0][f"{p} date + time"] = (mine[0].get(f"{p} date + time")
                                       or next((r.get(f"{p} date + time") for r in have
                                                if not _blank(r.get(f"{p} date + time"))), ""))
        out(f"{mine[0]['action']} {mine[0].get('room_code') or ''}: {p} {amount:,} already received, from "
            f"{_where(have[0])}")
    # a CANCEL row's Remaining amount is 0 on every row (dev 30/10)
    first = _on_first_row(mine, out, cols=PAY_COLUMNS if mine[0].get("action") == "CANCEL" else PAY_COLUMNS + (LEFT,))
    swap = {id(rec): new for rec, new in zip(mine, first)}
    return [swap.get(id(rec), rec) for rec in records]


def _rooms(rows):
    return sum(int(r["rooms"]) if str(r.get("rooms") or "").strip().isdigit() else 1 for r in rows)


def rooms_still_booked(rows, ref):
    """Rooms of the booking not cancelled yet: the last booking email's rooms minus the CANCEL rows after it.
    Tracy 31/10, Sobiesiak 5714547701: two SynXis numbers (003106, 003107), one cancel email each; the first
    CANCEL made the second one look like a duplicate."""
    mine = [r for r in rows if _parts(r.get("booking_ref")) & _parts(ref)]
    last = max((i for i, r in enumerate(mine) if r.get("action") != "CANCEL"), default=None)
    if last is None:
        return 0
    return _rooms(booking_state(mine[:last + 1], ref)) - _rooms(
        [r for r in mine[last + 1:] if r.get("action") == "CANCEL"])


REBOOK = re.compile(r"\brebook", re.I)


def _later(a, b):
    """received_at a (DD/MM/YYYY HH:MM) after b; True when either can't be read (nothing to compare)."""
    try:
        return datetime.strptime(str(a).strip(), "%d/%m/%Y %H:%M") > datetime.strptime(str(b).strip(), "%d/%m/%Y %H:%M")
    except ValueError:
        return True


def cancelled_in_ezfolio(rows, ref):
    """The booking's last CANCEL row, when the build tool has cancelled the group (ez_status done) and nothing was
    built on it since: a later CHANGE there gets ez_status no_change ("group đã huỷ (CX)", Pegas 11131133 row 1864).
    Also a CANCEL of a booking that never had a group (dev, 2026-11-26, Pegas 11162942: Emi declined it for no room
    before the build, Karen took it back; the CHANGE written for that got out_of_scope and the booking stayed New on
    Pegasys): there too only NEW rows build it. None otherwise."""
    mine = [r for r in rows if _parts(r.get("booking_ref")) & _parts(ref)]
    never_built = not any((r.get("ez_status") or "") in payments.BUILT_STATUSES for r in mine)
    cancels = [i for i, r in enumerate(mine) if r.get("action") == "CANCEL"
               and ((r.get("ez_status") or "") == "done" or never_built)]
    if not cancels:
        return None
    after = mine[cancels[-1] + 1:]
    if any(r.get("action") == "NEW" or (r.get("ez_status") or "") in payments.BUILT_STATUSES for r in after):
        return None
    return mine[cancels[-1]]


SYNXIS_NO = re.compile(r"\d{5}E[A-Z]\d{6}X?", re.I)


def ota_whole_cancel(rec, rows):
    """Dev 21/11, Agoda 698918623 (live rows 1081 / 1082): one Agoda booking of two rooms reaches SynXis as two
    numbers (92777EE002243, 92777EE002244). Agoda's own cancellation (ref Agoda 698918623 / SynXis 2244) cancels the
    whole booking; SynXis's notice for 2243 then became a second CANCEL row that the build tool never closed, and job 2
    reported it 'not picked up' for 444 hours. The CANCEL row already written from the OTA's own notice (it carries
    the OTA's number, not only SynXis's) for the same company, stay and guest; None when there is none."""
    if rec.get("action") != "CANCEL":
        return None
    nums = schema.ref_numbers(rec.get("booking_ref") or "")
    if not nums or not all(SYNXIS_NO.fullmatch(n) for n in nums):
        return None  # the OTA's own notice, or no SynXis number: not this case
    company = payments._plain(rec.get("company")).strip()
    names = payments._names([rec])
    if not company or not names:
        return None
    for r in rows:
        if (r.get("action") == "CANCEL" and payments._plain(r.get("company")).strip() == company
                and all((r.get(k) or "").strip() == (rec.get(k) or "").strip() for k in ("arrival", "departure"))
                and payments._names([r]) & names
                and any(not SYNXIS_NO.fullmatch(n) for n in schema.ref_numbers(r.get("booking_ref") or ""))):
            return r
    return None


MOVE_KEYS = ("rooms", "arrival", "departure", "adults")


def moves_the_booking(changes, state):
    """A CHANGE that changes what is booked: a room type in or out, a room count, the dates or the adults. A payment,
    a cancellation amount, a name or a note doesn't."""
    old = [s for s in state or [] if s.get("action") != "CANCEL"]
    if not old:
        return False
    if {r.get("room_code") for r in changes if r.get("room_code")} != {s.get("room_code") for s in old}:
        return True
    by_code = {s.get("room_code"): s for s in old}
    return any(not _blank(r.get(k)) and not _same(r.get(k), by_code.get(r.get("room_code"), {}).get(k))
               for r in changes for k in MOVE_KEYS)


def check_change_has_email(records, state, mail, own=None, out=print):
    """A change of rooms or dates goes on the sheet from the sender's own email, received in the row's received_at
    minute (dev 03/12, Long on Zalo 02/12: Victoria GD0512 CHANGE rows 2924/2925 at 30/11 14:51 and 3021/3022 at
    02/12 15:19 were written from Karen's answer and the offer in Emi's own draft, #2228 and #2378, never sent; the
    agency had agreed to neither, and no email came in at those minutes). What HAYA offers is not booked until the
    agency writes back accepting it. A payment, a cancellation amount, a name or a note passes."""
    changes = [r for r in records if r.get("action") == "CHANGE"]
    if mail is None or not changes or any(r.get(p) for r in changes for p in schema.PAYMENT):
        return
    if not moves_the_booking(changes, state):
        return
    when = schema._date(changes[0].get("received_at") or "", "%d/%m/%Y %H:%M")
    ref = changes[0].get("booking_ref")
    if when is None:
        raise Refused(f"{ref}: received_at {changes[0].get('received_at')!r} is not DD/MM/YYYY HH:MM — a change of "
                      f"rooms or dates carries the minute of the email that asked for or accepted it")
    start = when.replace(tzinfo=VN).astimezone(timezone.utc)
    end = start + timedelta(minutes=1)
    try:
        got = mail.received_between(start.strftime("%Y-%m-%dT%H:%M:%SZ"), end.strftime("%Y-%m-%dT%H:%M:%SZ"))
    except Exception as e:  # network: say so, don't stop the row on it
        out(f"GAP: mail not readable ({str(e).splitlines()[0][:120]}): the email at {changes[0]['received_at']} "
            f"was not checked")
        return
    own = {a.lower() for a in (own or {config.MAILBOX})}
    if any(_sender(m) not in own for m in got):
        return
    raise Refused(f"NO EMAIL BEHIND THIS CHANGE: {ref}, received_at {changes[0]['received_at']}: no email came in "
                  f"that minute (drafts and sales@'s own mail don't count). A change of rooms, room types, dates or "
                  f"adults goes on the sheet only from the agency's or guest's own email: the one asking for it, or "
                  f"the one accepting what HAYA offered, with that email's minute as received_at (show prints it). "
                  f"Karen's yes to an offer, or the offer in a draft, is not the agency's yes: the booking stays as it "
                  f"is until they write back. No row; the email being handled is done when its reply is drafted")


def check_not_mytour_availability(records, mail, out=print):
    """Karen 14/12, again 16/12: a MyTour '[MYTOUR PARTNER SOLUTION] Xác nhận phòng trống H…' asks HAYA to accept or
    decline and is no booking. Emi said 'remembered' on Telegram and wrote it in the skills, yet job 1 wrote NEW rows
    3644 (H7477598) and 3658 (H7484417) on 16/12 from those emails: done refused them without rows as OTA notices.
    A NEW whose received_at minute holds such a request and no 'Đơn phòng … thành công' is refused."""
    news = [r for r in records if r.get("action") == "NEW"]
    if mail is None or not news:
        return
    when = schema._date(news[0].get("received_at") or "", "%d/%m/%Y %H:%M")
    if when is None:
        return
    start = when.replace(tzinfo=VN).astimezone(timezone.utc)
    end = start + timedelta(minutes=1)
    try:
        got = mail.received_between(start.strftime("%Y-%m-%dT%H:%M:%SZ"), end.strftime("%Y-%m-%dT%H:%M:%SZ"))
    except Exception as e:
        out(f"GAP: mail not readable ({str(e).splitlines()[0][:120]}): MyTour availability request not checked")
        return
    asks = [m for m in got if is_mytour_availability(m.get("subject", ""))]
    if asks and not any(MYTOUR_BOOKED.search(payments._plain(m.get("subject", ""))) for m in got):
        raise Refused(f"MYTOUR AVAILABILITY REQUEST: {news[0].get('booking_ref')}, received_at "
                      f"{news[0]['received_at']}: {asks[0].get('subject', '')[:90]!r} asks HAYA to accept or decline; "
                      f"it is not a booking (Karen 14/12). No row, no ota-note: the reply with the concrete accept or "
                      f"decline (draft-reply), then done <id> \"MYTOUR AVAILABILITY: no row, #n\". The NEW rows come from MyTour's 'Đơn phòng … thành công' email.")


def check_cancel_amount(records, booking_rows):
    """No deposit received → no cancellation charge (Karen, 02/12, Prestige DMC PRT-10068803 / 02, CANCEL rows
    3017/3018 written with 5,950,000 each, nothing paid). Travel companies and direct guests: an OTA's charge comes
    from the OTA's own terms and money (VCC), a tour operator's from its contract."""
    cancels = [r for r in records if r.get("action") == "CANCEL"]
    if not cancels:
        return
    channels = {str(r.get("channel_type") or "").strip() for r in cancels}
    if not channels <= {"TA", "Direct"} or any(payments.ota_company(r.get("company")) for r in cancels):
        return
    paid = cancelling.payments(list(booking_rows) + cancels)
    charged = [r for r in cancels if cancelling._num(r.get("Cancellation Amount"))]
    if charged and not paid:
        raise Refused(f"{cancels[0].get('booking_ref')}: no deposit received (no Payment 1 / Payment 2 on its rows), "
                      f"so the cancellation charge is 0 (Karen 02/12). Write Cancellation Amount 0 on every CANCEL "
                      f"row and say it in Cancellation Reason; nothing to ask Karen")


CANCEL_NOTICE = "cancel_notice"


def deposit_on_cancel(rows, ref):
    """dev, 2026-12-12: a travel company's or direct guest's booking cancelled after money came in. The charge is
    the TA table's (cancel-fee, on the CANCEL rows' Cancellation Amount) and accounting (chị Hải) must hear of it.
    (CANCEL rows, payments, charge), or None: not cancelled, an OTA / tour operator, or nothing paid."""
    now = booking_state(rows, ref) if ref else []
    if not now or any(r.get("action") != "CANCEL" for r in now):
        return None
    channels = {str(r.get("channel_type") or "").strip() for r in now}
    if not channels <= {"TA", "Direct"} or any(payments.ota_company(r.get("company")) for r in now):
        return None
    mine = _parts(ref)
    paid = cancelling.payments([r for r in rows if _parts(r.get("booking_ref")) & mine])
    if not paid:
        return None
    return now, paid, sum(cancelling._num(r.get("Cancellation Amount")) for r in now)


def _amounts(text):
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d.,\s]*\d|\d", text)}


def check_cancel_notice(rows, ref, to, text):
    """draft-forward --kind cancel_notice: the cancellation with its deposit, told to accounting with the figures the
    sheet holds (email-templates.md 4f)."""
    if {a.lower() for a in to} != {ACCOUNTING}:
        raise Refused(f"a cancel_notice goes to {ACCOUNTING} alone (--to {ACCOUNTING})")
    if not ref:
        raise Refused("a cancel_notice needs --ref: the cancelled booking's booking_ref")
    got = deposit_on_cancel(rows, ref)
    if got is None:
        raise Refused(f"{ref}: no cancel_notice needed — its current rows are not CANCEL rows of a travel company or "
                      f"direct guest, or nothing was paid (Payment 1 / Payment 2). Write the CANCEL rows first "
                      f"(cancel-fee gives Cancellation Amount); an OTA or tour operator follows its own terms")
    _, paid, fee = got
    paid_total = sum(a for a, _ in paid)
    need = {"phí huỷ (Cancellation Amount)": fee, "đã thanh toán": paid_total, "chênh lệch": abs(paid_total - fee)}
    have = _amounts(text)
    missing = [f"{k} {quoting.money(v)}" for k, v in need.items() if v and str(v) not in have]
    if missing:
        raise Refused(f"the cancel_notice must carry the sheet's figures: {'; '.join(missing)} VND not in the text "
                      f"(email-templates.md 4f). No draft made.")


def cancel_notice_drafted(st, ref):
    mine = _parts(ref)
    return any(r.get("kind") == CANCEL_NOTICE and r.get("status") != "denied" and _parts(r.get("ref")) & mine
               for r in st.data["reviews"].values())


def check_cancel_notice_first(st, rows, ref):
    """The agency's cancellation reply waits until accounting has its notice (dev, 12/12)."""
    got = deposit_on_cancel(rows, ref)
    if got is None or cancel_notice_drafted(st, ref):
        return
    _, paid, fee = got
    raise Refused(f"CANCEL NOTICE TO ACCOUNTING FIRST: {ref} was cancelled after {quoting.money(sum(a for a, _ in paid))} "
                  f"VND was paid; the charge on its CANCEL rows is {quoting.money(fee)} VND. Tell accounting first: "
                  f"draft-forward <id> <note> --to {ACCOUNTING} --kind {CANCEL_NOTICE} --ref {ref} "
                  f"(email-templates.md 4f), then this reply. No draft made.")


def sheet_append(sheet, data, out=print, live=None, st=None, mail=None):
    data = split_payments(data, out)
    records = expand_booking(data)
    if not records:
        raise Refused("no rows given")
    check_stop_sale_leak(st, records, out=out)
    check_not_mytour_availability(records, mail, out=out)
    rows = None
    elsewhere = None  # the live sheet's rows, read once: a booking from before 22/10 is only there (dev 30/10)
    cancelled_here = {p for rec in records if rec.get("action") == "CANCEL" for p in _parts(rec.get("booking_ref"))}
    for rec in records:
        ref = str(rec.get("booking_ref", "")).strip()
        if not ref:
            continue
        if rows is None:
            rows = sheet.rows()
            elsewhere = live_rows(live, out)
        ref = own_ref(rec, rows + elsewhere, sheet.group_code_columns(), out=out)
        state = booking_state(rows, ref) or booking_state(elsewhere, ref)
        if rec.get("action") == "NEW" and state:
            # Rules tab: a CHANGE or CANCEL is a new row with the same booking_ref; only NEW must be unique.
            # Except a cancel-and-rebuild (GD0512, 26/10): CANCEL rows and NEW rows from the same email.
            rebuild = bool(_parts(ref) & cancelled_here) or (
                state[0].get("action") == "CANCEL" and state[0].get("received_at") == rec.get("received_at"))
            rebook = cancelled_in_ezfolio(rows + elsewhere, ref)
            if rebook and REBOOK.search(str(rec.get("internal_notes") or "")):
                rebuild = True  # dev, 2026-11-12, Pegas 11131133: the cancelled group is not built again by a CHANGE
                if not _later(rec.get("received_at"), rebook.get("received_at")):
                    # dev 26/11, 11162942: the build tool goes by received_at; a row dated before the CANCEL is the
                    # older one and is left out_of_scope
                    raise Refused(f"booking_ref {ref!r}: received_at {rec.get('received_at')!r} is not after the "
                                  f"CANCEL row {rebook['_row']} ({rebook.get('received_at')}); the build tool would "
                                  f"read the CANCEL as the newer row. Write the time the booking was taken back "
                                  f"(Karen's answer, or now)")
            if not rebuild and rebook:
                raise Refused(f"booking_ref {ref!r} was cancelled (CANCEL row {rebook['_row']}, ez_status "
                              f"{rebook.get('ez_status') or 'blank'}). Booked again under the same number (a tour operator's on-request type declined, "
                              f"another type sent in the allotment): NEW rows are right, the build tool makes a new "
                              f"group. Write internal_notes \"Rebooked after cancellation row {rebook['_row']}\" (plus "
                              f"\"Allotment\" for a tour operator) and run this again. A CHANGE row would get "
                              f"ez_status no_change and no PDF")
            if not rebuild:
                hit = next(r for r in rows + elsewhere if _parts(r.get("booking_ref")) & _parts(ref))
                raise Refused(f"booking_ref {ref!r}: {', '.join(sorted(_parts(hit['booking_ref']) & _parts(ref)))} "
                              f"is already on the {'live ' if hit.get('_sheet') == 'live' else ''}sheet "
                              f"({_where(hit)}): this is not a NEW booking. Use action CHANGE (new rows, what_changed "
                              f"filled)" + ("" if hit.get("_sheet") == "live" else f", or sheet-update row "
                              f"{hit['_row']} --ref {hit['booking_ref']} to add the other number") + ". A cancel-and-rebuild: the CANCEL rows "
                              "and the NEW rows in one file")
        if rec.get("action") == "CHANGE" and not any(r.get(p) for r in records for p in schema.PAYMENT) and state and all(
                r.get("action") == "NEW" and r.get("_sheet") != "live" for r in state):
            # dev 30/10: the live sheet folds news into the NEW row until the booking is built (Victoria
            # INBOM04540000001: nationality and adults went into NEW row 803, no CHANGE row)
            mine = [r for r in rows + elsewhere if _parts(r.get("booking_ref")) & _parts(ref)]
            if not any(schema.is_built(r) for r in mine):
                raise Refused(f"{ref} isn't built yet (no pdf_link on either sheet): news before the build goes into "
                              f"the NEW row — sheet-update {' and '.join(str(r['_row']) for r in state)} --ref {ref} with the "
                              f"cells this email changes, as the live sheet does. A CHANGE row once it's built; a "
                              f"payment is always a CHANGE row")
        if rec.get("action") == "CHANGE":
            missing = [k for k in CHANGE_OWN if _blank(rec.get(k))]
            if missing:
                raise Refused(f"CHANGE {rec.get('room_code') or ''}: fill {', '.join(missing)} on this row, not "
                              f"copied from the old rows. The build tool copies only the latest CHANGE row's notes "
                              f"into the Notice: notes 1-8 in full, rate fields as the booking now stands "
                              f"(tour operator: to-price)")
        whole = None if state else ota_whole_cancel(rec, rows + elsewhere)
        if whole:
            raise Refused(f"SAME BOOKING: {ref!r} is one room of {whole.get('company', '')} {whole['booking_ref']!r}, "
                          f"cancelled whole by the OTA's own notice on {_where(whole)} ({whole.get('received_at', '')}"
                          f", same guest and stay). One OTA booking, one set of rows: no second CANCEL row (the build "
                          f"tool can't match a SynXis number alone and leaves it open). This notice's reply: ota-note "
                          f"<id> --ref \"{whole['booking_ref']}\", or done <id> \"same booking as #<that note>, CANCEL "
                          f"{_where(whole)}\"")
        if (rec.get("action") == "CANCEL" and state and state[0].get("action") == "CANCEL"
                and rooms_still_booked(rows if booking_state(rows, ref) else elsewhere, ref) <= 0):
            # 2026-10-27: operators' cancel notices for bookings already closed as declined on request.
            # A booking with rooms still open (one of two SynXis numbers cancelled) takes the next CANCEL.
            raise Refused(f"booking_ref {ref!r} is already cancelled (row {state[0]['_row']}, "
                          f"{state[0].get('received_at', '')}): no second CANCEL row; mark the email done")
    if rows is not None and any(r.get("action") == "CHANGE" and any(r.get(p) for p in schema.PAYMENT)
                                for r in records):
        # Audit 03/11, PMQ Loan1107TUS row 1097: the balance slip went on the DLX-SV row only and the TPL-SV row
        # dropped out of the booking. A payment changes no room: the CHANGE repeats every room type.
        ref0 = records[0].get("booking_ref")
        state = booking_state(rows, ref0) or booking_state(elsewhere, ref0)
        left_out = sorted({r.get("room_code") for r in state if r.get("action") != "CANCEL" and r.get("room_code")}
                          - {r.get("room_code") for r in records})
        if left_out:
            raise Refused(f"{ref0}: a payment CHANGE repeats every room type of the booking; {', '.join(left_out)} "
                          f"missing ({_where(state[0])}). One room_lines entry per room type, the slip in `booking` "
                          f"(written once, on the first room row)")
    if rows is not None and any(r.get("action") in ("CHANGE", "CANCEL") for r in records):
        ref0 = records[0].get("booking_ref")
        current = booking_state(rows, ref0) or booking_state(elsewhere, ref0)
        records = carry_over(records, current, out=out)
        records = payments_of_booking(records, current, out=out)
        check_not_a_repeat(records, current)
        keep_room_types(records, current)
        check_change_has_email(records, current, mail, out=out)
        check_cancel_amount(records, [r for r in rows + elsewhere if _parts(r.get("booking_ref")) & _parts(ref0)])
        records = fill_group_code(records, rows + elsewhere, sheet.group_code_columns(), out=out)
        keep_known_rate(records, rows + elsewhere, sheet.group_code_columns())
    for rec in records:  # dev 26/11: no rounding line; a CHANGE copies one from an older row, or it is written in
        if rec.get("action") in ("NEW", "CHANGE") and schema.strip_rounding(rec) is not None:
            out(f"{rec['action']} {rec.get('room_code') or ''}: rounding line taken out of surcharge / Surcharge "
                f"amount (dev 26/11: the few đồng are left as they are)")
    sheet_check(sheet, records, out=out)
    sheet.append_rows(records)
    verify_appended(sheet, records)
    out(f"appended {len(records)} row(s), read back from the sheet. Check them below; fix a wrong cell with "
        f"sheet-update <row> <fields.json> --ref <booking_ref> by column name.")
    for ref in dict.fromkeys(rec["booking_ref"] for rec in records if rec.get("booking_ref")):
        for r in sheet.find_by_ref(ref):
            out(f"row {r['_row']}: " + json.dumps({k: v for k, v in r.items() if v and k != "_row"},
                                                  ensure_ascii=False))
    if any(rec.get("action") == "NEW" for rec in records):
        zalo_lines([rec for rec in records if rec.get("action") == "NEW"], out=out)


def check_row_is(current, ref, group_cols):
    """Row numbers move: the build tool inserts rows mid-sheet when it reconciles (07/11: Church Travels was row
    1617 in Emi's report and 1623 on the sheet, 1617 had become Booking.com 29201). A row number is checked against
    the booking it was taken for before anything is written to it."""
    if ref is None:
        return
    want = _parts(ref) | ({str(ref).strip()} - {""})
    have = _parts(current.get("booking_ref")) | _group_codes(current, group_cols)
    if not want & have:
        raise Refused(f"row {current['_row']} is now {current.get('booking_ref') or '(no ref)'} "
                      f"({current.get('company') or '?'}), not {ref}: rows were inserted above since the number was "
                      f"taken. sheet-find {ref} for its row now, then run this again")


def sheet_update(sheet, row, fields, work_dir=None, out=print, ref=None):
    """Correct or update a NEW row not yet built: a wrong cell, or news from a later email (nationality, pax,
    names, a request) — the live sheet folds those into the NEW row until the build (dev 30/10). After the build,
    and for a payment at any time, a CHANGE row instead.
    The row as it was is saved to <work_dir>/sheet-backup first, and read back after (Tracy audit 29/10)."""
    if not fields:
        raise Refused("no fields given")
    current = next((r for r in sheet.rows() if r["_row"] == int(row)), None)
    if current is None:
        raise Refused(f"row {row} is empty or not a data row")
    check_row_is(current, ref, sheet.group_code_columns())
    pay = sorted(set(fields) & {"Payment 1", "Payment 1 date + time", "Payment 2", "Payment 2 date + time"})
    if pay:
        raise Refused(f"{pay}: a payment is a CHANGE row (sheet-template CHANGE, what_changed 'Payment 1 "
                      f"received …'), not an edit of row {row}")
    if schema.is_built(current):
        raise Refused(f"row {row} is already built in EZFOLIO (pdf_link or tracy_status set): write a CHANGE row, "
                      f"or report the wrong cell to Karen")
    group = sorted(set(fields) & set(sheet.group_code_columns()))
    if group and current.get("action") != "CANCEL":
        raise Refused(f"{group}: the group code is written only on CHANGE / CANCEL rows (sheet-append carries it), "
                      f"or when Karen asks")
    merged = {k: v for k, v in {**current, **fields}.items() if k != "_row"}
    errors, warnings = check_rows(sheet, [merged], fresh=False)
    for w in warnings:
        out(f"WARNING {w}")
    if errors:
        raise Refused(f"row {row} would not pass the checks after this update:\n  " + "\n  ".join(errors))
    folder = os.path.join(work_dir or WORK_DIR, "sheet-backup")
    os.makedirs(folder, exist_ok=True)
    backup = os.path.join(folder, f"row{int(row)}-{datetime.now(VN):%Y%m%d-%H%M%S}.json")
    with open(backup, "w", encoding="utf-8") as f:
        json.dump(current, f, ensure_ascii=False, indent=1)
    sheet.update_cells(int(row), fields)
    after = next((r for r in sheet.rows() if r["_row"] == int(row)), {})
    wrong = [k for k, v in fields.items() if str(after.get(k, "")).strip() != str(v).strip()]
    if wrong:
        raise Refused(f"row {row} read back after the update does not show {wrong}; the row as it was is in "
                      f"{backup}. Report to Karen, don't retry blindly")
    out(f"updated row {row}: {sorted(fields)} (read back OK; backup {backup})")


def sheet_schema(sheet, out=print):
    """Every column with where it goes, what it takes and the sheet's own instruction (row 2)."""
    instr = schema.instructions(sheet)
    out("COLUMNS (exact names). level: booking = same on every row of the booking; room_lines = one per room type;")
    out("build tool / payment (later) = not filled when a booking first arrives.")
    for h in sheet.header:
        req = ("REQUIRED (NEW/CHANGE)" if h in schema.REQUIRED_BOOKING_ROW else
               "never blank" if h in schema.ALWAYS else "")
        allowed = (f"one of {list(schema.ENUMS[h])}" if h in schema.ENUMS else
                   "starts with Yes / No" if h in schema.PREFIX_ENUMS else
                   "DD/MM/YYYY" if h in schema.DATES else "DD/MM/YYYY HH:MM" if h in schema.DATETIMES else
                   "whole number" if h in schema.INTEGERS else "VND digits only" if h in schema.AMOUNTS else
                   "VND digits, minus allowed (rounding)" if h in schema.SIGNED_AMOUNTS else
                   "Room codes tab, below" if h == "room_code" else "")
        out(f"- {h} | {schema.level(h)} | {req} | {allowed} | {instr.get(h, '')}".replace(" |  |", " |"))
    codes = schema.room_codes(sheet) or {}
    # Agencies write the TA table's names ("Standard Double"), EZFOLIO's names differ ("STANDARD GARDEN").
    ta_names = {r["code"]: r["name_en"] for r in quoting.load()["rooms"]}
    ta_names.setdefault("STD-TWN", "Standard Twin (quoted at the Superior Twin rate)")
    # OTA listings use their own names; the live sheet maps them like this (2026-10-27).
    ota_names = {"TW-DLX": "Deluxe Twin Sea View", "TPL": "Triple City View",
                 # Mytour's one listing for both beds, "Deluxe Twin/ Double" (dev, 2026-11-09, H7174280)
                 "DLX-SV": "Deluxe Double Sea View\" or \"Deluxe Twin/ Double"}
    out("\nROOM CODES (room_code). Match the name in the email against the 'agencies call it' name:")
    for code, (name, note) in codes.items():
        alias = f" — agencies call it \"{ta_names[code]}\"" if code in ta_names else ""
        # TA: Deluxe Double and Deluxe Twin are sold as one type, DLX-SV (dev, 2026-11-09)
        alias += " or \"Deluxe Twin\" / \"Deluxe Double/Twin\"" if code == "DLX-SV" else ""
        alias += f" — OTAs call it \"{ota_names[code]}\"" if code in ota_names else ""
        out(f"- {code} = {name}{alias}" + (f" — {note}" if note else ""))
    out("A room name in the email that matches none of these → leave room_code blank and name it in missing_info.")
    out("\nRULES (Rules tab):")
    for r in schema.rules(sheet):
        out(f"- {r}")
    out("\nWrite a booking with: sheet-template NEW <file>, fill it, sheet-check <file>, then sheet-append <file>.")


def sheet_template(sheet, action, path, out=print):
    if action not in schema.ENUMS["action"]:
        raise Refused(f"action must be one of {list(schema.ENUMS['action'])}")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(schema.template(sheet, action), f, ensure_ascii=False, indent=2)
    out(f"wrote {path}: fill the values (one room_lines entry per room type), delete nothing, "
        f"leave unknowns blank and name them in missing_info")


# --- drafts ---

def _record(st, draft, args):
    st.record_draft(draft["id"], args.ref or "", int(args.row or 0), args.kind)


def telegram_first(tg):
    """EMI_DRAFT_MODE=telegram: drafts go to Telegram only and reach Outlook on Accept. Without a working
    Telegram set-up the draft goes straight to Outlook, so no draft is ever lost."""
    return os.environ.get("EMI_DRAFT_MODE", "outlook").lower() == "telegram" and tg is not None


def pending_store():
    return os.path.join(config.SIM_DIR or WORK_DIR, "pending")


def _addresses(text):
    return [a.strip() for a in (text or "").split(",") if a.strip()]


def _sender_of(mail, message_id):
    return (mail.get_message_text(message_id).get("from") or {}).get("emailAddress", {}).get("address", "")


# Dev, 2026-11-13 (Trip.com / SynXis 92777EF003348–3350, missed 10/11): every email gets its reply, a no-reply sender
# too. A no-reply notice is answered to the email address printed in the booking (SynXis "Email : lodgingsupport@
# trip.com", the guest's own or the OTA's); none printed → to the no-reply address itself, as the dev chose.
NO_REPLY_SENDER = re.compile(r"(?:^|[._-])(?:no-?reply|do-?not-?reply|donotreply)", re.I)
EMAIL_IN_BOOKING = re.compile(r"\bE-?mail(?:\s*address)?\s*:?\s*([\w.+-]+@[\w-]+(?:\.[\w-]+)+)", re.I)


def is_no_reply(address):
    return bool(NO_REPLY_SENDER.search((address or "").split("@")[0]))


def booking_email(text):
    """The first 'Email: …' address in a notice that is neither ours nor another no-reply robot."""
    for m in EMAIL_IN_BOOKING.finditer(text or ""):
        a = m.group(1).strip(".").lower()
        if not is_internal(a) and not is_no_reply(a):
            return a
    return ""


# Drafts that speak to a guest or an agency. They never go to our own staff, --internal or not.
GUEST_KINDS = ("request", "inquiry", "confirmation", "cancellation", "deposit_reminder", "balance_reminder", "pickup",
               "booking_status", "thanks", "invoice", "stop_sale_decline", "arrival_note", "name_change", "reconfirm")
REMINDERS = ("deposit_reminder", "balance_reminder")

FORWARDED_IN = ("this email is from {sender}, our own staff, not the guest or agency: a reply would go back to "
                "{sender}. If it is a forward (Fw:), the real sender is the 'From:' line in the quoted header: "
                "reply to that address with --to <address> --cc {sender} (skills/email-templates.md, 'Who the "
                "reply goes to'). Only if you really are answering a colleague: --internal (--kind reply).")


OTA_NOTICE_REFUSAL = (
    "OTA NOTICE: an OTA's or SynXis's booking notice, sent by a robot, gets no confirmation and no reply of its own "
    "(Karen, 14/11), whatever its language. Write its rows, then 'ota-note <message_id> --ref <booking_ref>': the note "
    "goes to front office on this thread and is sent by the command. A robot's mail that is not a booking (a payout: "
    "forward-slip; a report: done 'NO REPLY: alert') gets no draft-reply either. No draft made.")
# The kinds that may answer an OTA robot's notice: the intake note itself, and the stop-sale decline (sent to the
# partner's stop-sale desk, never to the robot).
NOT_AN_OTA_NOTICE_REPLY = ("ota_note", "stop_sale_decline")


def reply_recipients(mail, args, kind):
    """(to, cc) for a reply: the --to / --cc lists, or (None, None) to let the mailbox answer the sender.
    Refuses a reply that would land on our own staff: the bug of 2026-10-22, when replies to guests whose
    mail front office had forwarded in went to haya@haya-hotels.com."""
    to, cc = _addresses(getattr(args, "to", "")), _addresses(getattr(args, "cc", ""))
    internal = getattr(args, "internal", False)
    if cc and not to:
        raise Refused("--cc goes with --to: name the main recipient too")
    if to and getattr(args, "all", False):
        raise Refused("--to sets the recipients itself: drop --all and list everyone in --to / --cc")
    if internal and kind in GUEST_KINDS:
        raise Refused(f"--internal is for a reply to a colleague; a {kind} draft goes to the guest or agency")
    if kind not in NOT_AN_OTA_NOTICE_REPLY:
        # dev, 2026-11-27 (Trip.com 1359049748321348): checked with --to too, so no address given by hand gets round it
        try:
            src = mail.get_message_text(args.message_id)
        except Exception:
            src = None
        if src is not None:
            src_sender = (src.get("from") or {}).get("emailAddress", {}).get("address", "")
            if (not operators.robot_operator(src_sender)
                    and is_ota_robot_notice(src_sender, src.get("subject", ""),
                                            message_headers(mail, args.message_id))):
                raise Refused(OTA_NOTICE_REFUSAL)
    if to:
        ours = [a for a in to if is_internal(a)]
        if ours and not internal:
            raise Refused(f"--to {', '.join(ours)} is our own address. Put the guest's or agency's address in --to "
                          f"(the 'From:' of the forwarded mail) and our colleague in --cc")
        return to, cc
    msg = mail.get_message_text(args.message_id)
    sender = (msg.get("from") or {}).get("emailAddress", {}).get("address", "")
    robot = operators.robot_operator(sender)
    if robot:
        # tour-operators.md: Anex mails from a no-reply robot; replies go to its reservations desk
        return list(operators.OPERATORS[robot]["reply_to"]), []
    if is_no_reply(sender):
        found = booking_email((msg.get("body") or {}).get("content", ""))
        if found:
            return [found], []
        return None, None  # no address in the booking: the reply goes to the no-reply sender (dev, 13/11)
    if is_internal(sender) and not internal:
        raise Refused(FORWARDED_IN.format(sender=sender))
    return None, None


def _to_line(to, cc):
    if not to:
        return ""
    return f" (to {', '.join(to)}" + (f", cc {', '.join(cc)}" if cc else "") + ")"


# '[Indoor or outdoor: hotel to confirm]', '[giá đưa đón: khách sạn xác nhận]': a fact Emi doesn't have.
GAP = re.compile(r"\[[^\]\n]*(?:to confirm|xác nhận)[^\]\n]*\]", re.I)
# Tracy audit 29/10: the uncertain part of a best-answer draft is named in one first line, bold red in Outlook.
CHECK_LINE = re.compile(r"^\[CHECK BEFORE SENDING:[^\]\n]+\]$")
KAREN = re.compile(r"\bKaren\b", re.I)
# Dev, 2026-11-26, Pegas 11152394 (#1841): "Confirmation on the Pegas extranet is awaiting the required manager
# approval" went to Pegas. That was the build tool's own approval of the room change in EZFOLIO (E-696), never
# Pegas's business, and it was wrong: the revised PDF had gone, so the site is confirmed with it (pegas-confirm).
# An outgoing email never names HAYA's own approval steps, the build tool or an E-nnn question.
INTERNAL_PROCESS = re.compile(
    r"\b(?:manager(?:'s|s')?|management|internal|supervisor)\s+(?:approval|sign[- ]off)"
    r"|\b(?:awaiting|pending|waiting (?:for|on))\s+(?:the\s+)?(?:required\s+|internal\s+|final\s+)?"
    r"(?:manager(?:'s)?\s+|management\s+)?approval\b"
    r"|\bapproval\s+(?:from|by)\s+(?:the\s+|our\s+)?(?:manager|management)"
    r"|\bbuild tool\b|\bE-\d{3,4}\b"
    r"|\bchờ\s+(?:quản lý\s+|sếp\s+)?(?:duyệt|phê duyệt)|\bquản lý\s+(?:duyệt|phê duyệt)", re.I)
# AGENTS rule 9: no holding replies. Odeon 1462822 (26/11, #31528): Odeon asked for the proforma, Emi answered "The
# proforma invoice will follow" and forwarded the request to accounting, though invoice-make makes it in a minute.
# dev: "nói rất nhiều lần là không được ghi câu chữ như là 'chúng tôi sẽ kiểm tra lại'… phải gửi luôn".
HOLDING = re.compile(
    r"\b(?:will|to) follow\b(?! up)"
    r"|\b(?:we|i)(?:'ll| will| shall| would)\s+(?:double[- ]?)?(?:check|look into|revert|get back|come back|update you"
    r"|keep you|let you know|send (?:it|them|this|the \w+(?: \w+)?)? ?(?:later|shortly|soon|separately|in due course))"
    r"|\bget back to you\b|\brevert to you\b|\bin due course\b"
    r"|\bwill be (?:sent|provided|shared|issued) (?:to you )?(?:later|shortly|soon|separately)\b"
    r"|\bsẽ (?:kiểm tra|phản hồi|báo lại|liên hệ lại|cập nhật|xem lại|gửi (?:lại|sau|bổ sung))|\bgửi sau\b"
    r"|(?:проверим|свяжемся|вернёмся|вернемся|сообщим (?:позже|дополнительно))", re.I)
# The two acknowledgements rule 9 allows: 6b (an Odeon notice) and 6c (an on-request booking), in their own words.
RECEIVED_NOTE = re.compile(r"our reservations team (?:is now reviewing it\.\s*We )?will get back to you as soon as "
                           r"possible", re.I)
INVOICE_WORD = re.compile(r"\b(?:pro-?forma|invoice|hóa đơn|hoá đơn|сч[её]т)", re.I)
HTML_TAG = re.compile(r"</?(?:p|br|b|i|u|div|span|table|tr|td|th|ul|ol|li|strong|em|a|font|html|body|h[1-6])\b[^>]*>",
                      re.I)


def check_no_gaps(text, message_id="<message_id>"):
    """A draft is the complete best answer (Tracy audit 29/10; before that, dev 2026-10-22: no draft until
    Karen answers). A gap inside the text is refused; what is uncertain goes in one first line
    '[CHECK BEFORE SENDING: …]' and to Karen with ask-karen. Karen's name is never in a draft."""
    lines = text.strip().splitlines()
    if lines and lines[0].strip() in STOP_LINES:  # a confirmation waiting for its PDF or its invoice
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines.pop(0)
    if any(x.strip().upper().startswith(tuple(s[:-1] for s in STOP_LINES)) for x in lines):
        raise Refused(f"'{DO_NOT_SEND}' / '{NO_INVOICE}' is only ever the first line, and draft-confirmation or "
                      f"confirmation-attach writes it")
    text = "\n".join(lines)
    first = lines[0].strip() if lines else ""
    body = "\n".join(lines[1:]) if CHECK_LINE.match(first) else text
    misplaced = [x.strip() for x in body.splitlines() if x.strip().upper().startswith("[CHECK BEFORE SENDING")]
    if misplaced:
        raise Refused(f"'[CHECK BEFORE SENDING: …]' is one line at the very top of the draft, nothing else on it, "
                      f"closed with ']': {' | '.join(misplaced)}")
    gaps = list(dict.fromkeys(GAP.findall(body)))
    if gaps:
        raise Refused(f"the text still has {len(gaps)} gap(s): {' | '.join(gaps)}. Write the best full answer "
                      f"instead, and name what is uncertain in a first line '[CHECK BEFORE SENDING: <what to check>]'; "
                      f"then ask-karen {message_id} \"<the uncertain fact, as a question>\" --ref <ref>.")
    check_no_holding(body)
    m = INTERNAL_PROCESS.search(body)
    if m:
        raise Refused(f"INTERNAL STEP IN THE TEXT ('{m.group(0)}'): an email never tells the sender about HAYA's own "
                      f"approvals, the build tool or an E-nnn question (dev 26/11, Pegas 11152394: "
                      f"'awaiting the required manager approval' went to Pegas). Say what is true for them: a Pegas "
                      f"booking whose confirmation has gone is confirmed on Pegasys too (pegas-confirm; pegas-booking "
                      f"<id> shows the site's status). Unsure → the full answer with a first line "
                      f"[CHECK BEFORE SENDING: …] and ask-karen. No draft made.")
    if KAREN.search(text):
        raise Refused("the draft names Karen: never put Karen's name in a draft (Tracy audit 29/10). The sign-off "
                      "is Reservations Team; an internal note says 'khách sạn' / 'sales'.")
    tags = sorted(set(HTML_TAG.findall(text)))
    if tags:
        # Audit 03/11, Midzio: tags written into the text showed as '<br>' in the email
        raise Refused(f"the text has HTML tags ({', '.join(tags)}): write plain text — a blank line for a new "
                      f"paragraph, '• ' for a list, **label** for bold; the HTML is made from it")


def check_no_holding(body):
    """AGENTS rule 9: every reply is the real answer, never "we'll check / will follow / get back to you". The only
    such words allowed are 6b's and 6c's own sentence, and never in a reply about an invoice (Odeon 1462822, 26/11:
    Emi makes Odeon's proforma itself, so it goes with the reply: --kind invoice)."""
    received = bool(RECEIVED_NOTE.search(body))
    m = HOLDING.search(RECEIVED_NOTE.sub("", body))
    if not m and received and INVOICE_WORD.search(body):
        m = RECEIVED_NOTE.search(body)
    if m:
        raise Refused(f"HOLDING REPLY ('{m.group(0)}'): never 'we'll check', 'will follow', 'will get back to you', "
                      f"'sẽ kiểm tra', 'sẽ gửi sau' (AGENTS rule 9; dev 26/11, Odeon 1462822). Do the thing now and "
                      f"send it in this reply. A tour operator asking for our proforma invoice → draft-reply <id> "
                      f"<body> --kind invoice --ref <ref>: Emi makes it (invoice-make) and attaches it. Only 6b (Odeon "
                      f"notice) and 6c (on request) may say 'our reservations team will get back to you as soon as "
                      f"possible'. A fact Emi can't find → the full answer with a first line [CHECK BEFORE SENDING: …] "
                      f"and ask-karen. No draft made.")


ODEON_COMPANY = re.compile(r"odeon|coral|sunmar", re.I)


def check_received_note_fits(text, ref, rows):
    """6c's "received, our reservations team will get back to you" is for an on-request booking Karen hasn't
    answered yet, and 6b's for an Odeon notice. Never for a booking the operator gave us inside its allotment or one
    already built: its answer is the confirmation (dev 12/12, Anex 112997973 CHANGED RESERVATION, Allotment, row
    3484 built 14:27 with the revised PDF and confirmation #3088 drafted; Emi still wrote #3093 "we are reviewing
    it"; Karen 04/11, Anex 112970549: "ghi allotment mà sao Emi báo là chúng tôi tiếp nhận thông tin")."""
    if not RECEIVED_NOTE.search(text):
        return
    if not ref:
        raise Refused("RECEIVED NOTE WITHOUT --ref: 6b / 6c is only for an Odeon notice or an on-request booking "
                      "waiting on Karen; give --ref so the booking can be checked. No draft made.")
    state = booking_state(rows(), ref)
    if not state or any(ODEON_COMPANY.search(str(r.get("company") or "")) for r in state):
        return  # on request: no row until Karen answers; Odeon: 6b on every notice
    built = [r for r in state if str(r.get("pdf_link") or "").strip()
             or str(r.get("ez_status") or "").strip().lower() in ("done", "existing")]
    if built and state[0].get("action") != "CANCEL":
        raise Refused(f"RECEIVED NOTE ON A BUILT BOOKING: {ref} is built (row {built[0].get('_row', '?')}), so the "
                      f"reply is the confirmation with its PDF (confirmations-due → draft-confirmation / "
                      f"confirmation-attach), never 'we are reviewing it'. A confirmation draft already open for it: "
                      f"done <id> \"answered by #n\". No draft made.")
    notes = " ".join(str(r.get("internal_notes") or "") for r in state)
    if operators._ALLOTMENT.search(notes) and not operators._ON_REQUEST.search(notes):
        raise Refused(f"RECEIVED NOTE ON AN ALLOTMENT BOOKING: {ref} is inside the allotment (internal_notes "
                      f"'{notes[:80]}'), which HAYA honours: no 'received' note (Karen 04/11, Anex 112970549). The "
                      f"reply is the confirmation (draft-confirmation --before-pdf until the PDF lands). A NEW / "
                      f"CHANGED notice on it is not on request because the robot's status says 'No answer'. "
                      f"No draft made.")


def invoice_files(args, make_invoice, out=print):
    """--kind invoice (dev 26/11, Odeon 1462822): the operator asked for our proforma, so it is made now and goes on
    this reply. Not made → no draft: a 'will follow' note is exactly what this replaces."""
    if not args.ref:
        raise Refused("an invoice reply needs --ref: the operator's booking_ref on the intake sheet")
    path = make_invoice(args.ref) if make_invoice else None
    if not path:
        raise Refused(f"NO INVOICE {args.ref}: the proforma could not be made (reason in the NO INVOICE line above). "
                      f"No draft made. Fix the cause and run this again; if it needs a person (workbook access, a "
                      f"room with no Odeon name), ask-karen <id> \"<the cause>\" --ref {args.ref}. Never a 'will "
                      f"follow' reply.")
    return read_pdfs([path] + list(getattr(args, "attach", None) or []))


ATTACHED_WORD = re.compile(r"attach|đính kèm|kèm theo|во вложении|прилага|прикреп", re.I)


def reply_all_default(args, to):
    """Always reply all, keeping To and Cc (Tracy audit 29/10), unless --to sets the recipients itself or
    --sender-only asks for the sender alone."""
    return not to and not getattr(args, "sender_only", False)


BANK_ACCOUNT = "1020729617"


def check_bank_details_booked(text, kind, ref, rows):
    """dev 21/11 (Turtle Adventure TA-08Jan2027-GGT06): on 13/11 the agency answered HAYA's quote "cung cấp số tài
    khoản để kế toán bên em cọc cho booking này"; the reply gave the bank account and asked for names, and no NEW row
    was written, so the deposit of 21/11 found no booking (row 2521). An agency asking how to pay has booked: the
    NEW rows come first, and the bank details go to a booking on the sheet. rows: callable, the sheet's rows."""
    if BANK_ACCOUNT not in (text or "") or kind not in ("reply", "inquiry", "request"):
        return
    if ref and booking_state(rows(), ref):
        return
    raise Refused(
        f"the reply gives HAYA's bank account but {'--ref ' + ref + ' is on no intake row' if ref else 'has no --ref'}"
        ". An agency asking for the account to pay a deposit has accepted the quote: that is a booking — write its "
        "NEW rows first (booking-intake.md, 'Quote accepted'; a missing guest name goes in transfer 'THIẾU: Name'), "
        "then the reply is the confirmation (draft-confirmation --before-pdf), which carries the bank account and "
        "the deposit deadline. A booking already on the sheet: give its --ref. No draft made.")


# dev, 2026-11-21: "các thông tin booking cần checking thêm cái thông tin khách hàng đã req trước qua Zalo chưa".
# Sunny notes on the host what she told an agency on Zalo (sold out, a quote); a booking email that follows is put
# against it, and the reviewer sees the note on the draft's Telegram notice.
ZALO_KINDS = ("reply", "request", "inquiry", "confirmation", "decline")


def zalo_lines(rows, out=print):
    """The Zalo notes about the booking on these intake rows, one line each, printed as ZALO: lines. No file: a GAP
    line when the shared folder is there (Sunny's file missing or unreadable), nothing where there is no such folder."""
    notes, gap = zalo_notes.load(config.ZALO_NOTES)
    if gap:
        if os.path.isdir(os.path.dirname(config.ZALO_NOTES) or "."):
            out(f"GAP: {gap}")
        return []
    lines = zalo_notes.for_rows(notes, rows)
    for line in lines:
        out(f"ZALO: {line}")
    if lines:
        out("ZALO: what Sunny told them on Zalo is above. Sold out on Zalo, or a price/room type other than Zalo's: "
            "the reply gets a CHECK line naming it ('[CHECK BEFORE SENDING: Zalo N… đã báo …]'); the reviewer sees "
            "the note on the draft's Telegram notice")
    return lines


def zalo_done(rows, ref):
    """The booking is built (a row of it has its pdf_link): what Sunny said on Zalo before it was booked is history.
    A reply after that (a payment reminder, a question) gets no Zalo lines (dev, 2026-11-21, draft #1565, Victoria
    Tour #31215: nine Zalo warnings on a payment reminder). The confirmation itself still gets them
    (draft-confirmation, not through here)."""
    mine = _parts(ref)
    return any(mine and _parts(r.get("booking_ref")) & mine and str(r.get("pdf_link") or "").strip() for r in rows)


def run_zalo_notes(args, out=print):
    notes, gap = zalo_notes.load(config.ZALO_NOTES)
    if gap:
        out(f"GAP: {gap}")
        return []
    arr, dep = zalo_notes.parse_dmy(args.arrival), zalo_notes.parse_dmy(args.departure)
    if args.text:
        want = zalo_notes.fold(args.text)
        hits = [n for n in notes if want in zalo_notes.fold(" ".join(str(v) for v in n.values()))]
        if arr and dep:
            hits = [n for n in hits if not zalo_notes.stay(n)
                    or (zalo_notes.stay(n)[0] < dep and arr < zalo_notes.stay(n)[1])]
    else:
        if not (args.agency or args.guest):
            raise Refused("give --agency and/or --guest (with --arrival/--departure DD/MM/YYYY), or --text <words>")
        hits = zalo_notes.match(notes, args.agency or "", args.guest or "", arr, dep)
    out(f"{len(notes)} Zalo note(s) in {config.ZALO_NOTES}; {len(hits)} about this:")
    for n in hits:
        out(f"  {zalo_notes.describe(n)}")
    if not hits:
        out("  NO ZALO NOTE: nothing on Zalo about this agency/guest for these dates")
    return hits


REMINDER_TEXT_MAX_AGE = 6 * 3600


def check_fresh_reminder_text(args):
    """A reminder's text is written for this run, from the payments-due line (26/12: job 3 sent Victoria DMC's and
    Asian Classic's follow-ups with the first reminder's files of 09/11 and 09/12, and failed on Azart, which had no
    old file)."""
    if args.kind not in REMINDERS or not getattr(args, "body", None) or not os.path.exists(args.body):
        return
    age = time.time() - os.path.getmtime(args.body)
    if age > REMINDER_TEXT_MAX_AGE:
        raise Refused(f"{args.body} was written {age / 3600:.0f} h ago: an old reminder's text. Write this reminder "
                      f"now from the payments-due line (amount, deadline, REPEAT form) into the file it names")


def check_reminder(st, args):
    """A payment reminder: --ref and --row from payments-due; a second or third one for the same deadline only with
    --repeat, 48 hours after the last, at most payments.MAX_REMINDERS (Karen 26/12: one reminder, then silence)."""
    if args.kind not in REMINDERS:
        return
    if not (args.ref and args.row):
        raise Refused(f"a {args.kind} draft needs --ref and --row: take them from payments-due")
    check_fresh_reminder_text(args)
    entry = st.data["reminders"].get(f"{args.ref}|{args.kind.split('_')[0]}")
    if not entry or _replaces(args):
        return
    if not getattr(args, "repeat", False):
        raise Refused(f"{args.ref} already had its {args.kind}: the next one only when payments-due prints it with "
                      f"--repeat (48 hours after the last, at most {payments.MAX_REMINDERS})")
    if entry.get("count", 1) >= payments.MAX_REMINDERS:
        raise Refused(f"{args.ref}: all {payments.MAX_REMINDERS} reminders went for this deadline: OVERDUE, Karen decides")
    last = datetime.fromisoformat(entry["drafted_at"].replace("Z", "+00:00"))
    if datetime.now(timezone.utc) - last < payments.REPEAT_EVERY - timedelta(hours=1):
        raise Refused(f"{args.ref}: the last {args.kind} went {last.astimezone(VN):%d/%m %H:%M}; the next one 48 hours "
                      f"after it")


def draft_reply(mail, st, args, tg=None, out=print, text=None, rows=None, make_invoice=None):
    """text: the body made by the command itself (ota-note); otherwise read from args.body.
    rows: callable giving the intake rows (the command passes it), for the bank-details check.
    make_invoice: ref -> path of our proforma PDF or None (--kind invoice; the command passes _auto_invoice)."""
    if args.kind == "confirmation" and not (args.ref and args.row):
        raise Refused("a confirmation draft needs --ref and --row")
    check_reminder(st, args)
    if args.kind == "pickup":
        check_pickup_decided(st, args.ref)
    check_not_stop_sales(args.kind)
    text = read_text(args.body) if text is None else text
    check_no_gaps(text, args.message_id)
    if args.kind == "pickup":
        check_pickup_one_answer(text)
    if rows is not None:
        rows = functools.lru_cache(maxsize=None)(rows)  # read the sheet once
        check_bank_details_booked(text, args.kind, args.ref, rows)
        check_received_note_fits(text, args.ref, rows)
    if args.kind == "booking_status":
        check_booking_status(rows, args.ref)
    if args.kind == "cancellation" and rows is not None and args.ref:
        check_cancel_notice_first(st, rows(), args.ref)
    if args.kind == "thanks":
        check_thanks(text, getattr(args, "attach", None))
    if args.kind in NOTE_CHECKS:
        if rows is None:
            raise Refused(f"a {args.kind} needs the intake sheet, which couldn't be read. No draft made.")
        NOTE_CHECKS[args.kind](rows, args.ref, text)
    if args.kind == "stop_sale_decline":
        leak = check_stop_sale_decline(st, args.ref, text)
        if not getattr(args, "to", ""):
            args.to = ",".join(leak["to"])  # the partner's stop-sale desk: the booking robot's address bounces
    files = []
    if args.kind == "invoice":
        if not ATTACHED_WORD.search(text):
            raise Refused("an invoice reply says the invoice is attached ('Please find attached our proforma "
                          "invoice …', email-templates.md 6d). No draft made.")
        files = invoice_files(args, make_invoice, out=out)
    elif getattr(args, "attach", None):
        raise Refused("--attach goes with --kind invoice only (a confirmation's files: draft-confirmation)")
    zalo = (zalo_lines(booking_state(rows(), args.ref) or [], out=out)
            if rows is not None and args.ref and args.kind in ZALO_KINDS and not zalo_done(rows(), args.ref) else [])
    to, cc = reply_recipients(mail, args, args.kind)
    args.all = reply_all_default(args, to)
    older = check_one_open_draft(mail, st, "reply", args.kind, args.ref, to, args.message_id, _replaces(args))
    auto = args.kind in auto_send_kinds()
    if telegram_first(tg) and not auto:
        n = review.propose(mail, st, tg, pending_store(), how="reply", source=args.message_id, kind=args.kind,
                           ref=args.ref, row=int(args.row or 0), text=text, reply_all=args.all,
                           to=to, cc=cc, mailbox=config.MAILBOX, zalo=zalo, files=files)
        st.record_draft(review.PENDING + n, args.ref or "", int(args.row or 0), args.kind)
        out(f"draft #{n} sent to Telegram for review, not in Outlook until Accept: {review.PENDING}{n}"
            + _to_line(to, cc))
        close_replaced(mail, st, tg, older, n, out=out)
        return {"id": review.PENDING + n}
    suffix = {"subject_suffix": args.subject_suffix} if getattr(args, "subject_suffix", "") else {}
    d = mail.reply_draft_with_text(args.message_id, text, reply_all=args.all, to=to, cc=cc, **suffix)
    _record(st, d, args)
    for fname, fdata, ctype in files:
        mail.add_attachment(d["id"], fname, fdata, content_type=ctype)
    n = review.opened(mail, st, tg, d["id"], how="reply", source=args.message_id, kind=args.kind, ref=args.ref,
                      row=int(args.row or 0), text=text, reply_all=args.all, to=to, cc=cc, override=bool(to),
                      notice=not auto, zalo=zalo, attachments=[f[0] for f in files])
    close_replaced(mail, st, tg, older, n, out=out)
    if args.kind == "cancellation":
        close_confirmations_of_cancelled(mail, st, tg, rows, args.ref, n, out=out)
    if auto:
        return auto_send(mail, st, tg, n, d, args, text, out=out, rows=rows)
    out(f"draft #{n} saved in Drafts: {d['id']}" + (f" with {', '.join(f[0] for f in files)}" if files else "")
        + _to_line(to, cc))
    return d


def auto_send_kinds():
    """EMI_AUTO_SEND=deposit_reminder,balance_reminder,ota_note,pickup (Karen, 2026-11-19, the auto-send list: "không
    cần phải chị Karen duyệt"): these kinds are sent by Emi with nobody pressing Send. Each must be named; a name
    outside AUTO_KINDS is ignored. Needs Karen's Mail.Send sign-in, like the slips. Unset = every draft waits."""
    named = {k.strip() for k in os.environ.get("EMI_AUTO_SEND", "").split(",")}
    return {k for k in AUTO_KINDS if k in named}


# A pick-up reply's outcome must be in its text: the paid transfer's price, never in the free one
PICKUP_PRICE = re.compile(r"200[.,\s]?000|200\s*k\b", re.I)


def check_pickup_decided(st, ref):
    """email-templates.md 7: the answer comes from `pickup`, never from one row. A pick-up reply names the booking,
    and `pickup <ref>` has run for it."""
    if not ref:
        raise Refused("a pickup reply needs --ref: the booking_ref you ran 'pickup' on")
    if ref not in st.data.get("pickups", {}):
        raise Refused(f"run 'pickup {ref} --ota-rooms N' first: the free-or-paid answer comes from it "
                      f"(email-templates.md 7). No draft made.")


def auto_hold(st, args, text, rows=None):
    """Why this auto-send draft must wait for a person, or '' to send it. Unsure = hold, as for the slips."""
    if CHECK_MARK.lower() in text.lower():
        return "còn dòng [CHECK BEFORE SENDING], một người phải xem trước"
    if args.kind == "cancellation":
        # AGENTS rule 7: a clear cancellation is answered once its CANCEL rows are written; anything else waits
        now = booking_state(rows(), args.ref) if rows is not None and args.ref else []
        if not args.ref:
            return "thư huỷ không có --ref: không đối chiếu được với intake sheet"
        if not now or any(r.get("action") != "CANCEL" for r in now):
            return f"{args.ref} chưa có dòng CANCEL trên intake sheet"
    if args.kind in ("booking_status", "vat_request") + tuple(NOTE_CHECKS) and rows is None:
        return "không đọc được intake sheet"
    if args.kind == "thanks" and thanks_refusal(text):
        return f"không phải thư cảm ơn đơn giản: {thanks_refusal(text)}"
    if args.kind == "pickup":
        outcome = (st.data.get("pickups", {}).get(args.ref) or {}).get("outcome")
        if outcome not in (pickups.FREE, pickups.PAID):
            return f"pickup {args.ref} ra {outcome or 'chưa chạy'}, không phải FREE/PAID: một người quyết"
        priced = bool(PICKUP_PRICE.search(text))
        if outcome == pickups.PAID and not priced:
            return "pickup ra PAID nhưng thư không ghi giá 200,000 VND"
        if outcome == pickups.FREE and priced:
            return "pickup ra FREE nhưng thư lại ghi giá 200,000 VND"
    return ""


def auto_send(mail, st, tg, n, d, args, text, out=print, rows=None):
    """Send an auto-send draft just made in Outlook (Karen 19/11). Anything that stops it leaves the normal draft
    with the reason on Telegram, so nothing is lost and nothing unsure goes out."""
    held = auto_hold(st, args, text, rows)
    st.save()  # before the send: a run that stops after it must not send again
    if not held:
        try:
            mail.send_auto_draft(d["id"], args.kind)
            review.sent(st, tg, n, by=f"auto-send {args.kind}")
            st.save()
            out(f"#{n} ({args.kind}) SENT, no review needed: {', '.join(st.data['reviews'][n].get('to') or [])}")
            return d
        except (SendBlocked, PermissionError, OSError, httpjson.HttpError) as e:
            held = f"gửi lỗi ({type(e).__name__}: {str(e)[:120]})"
    review.notify(tg, n, st.data["reviews"][n], held=held)
    out(f"draft #{n} saved in Drafts: {d['id']}, NOT sent: {held}")
    return d


# email-templates.md 7: one answer, free or paid. Utegelova/Gelnara (Trip.com 1539369445053786, #1550, 21/11) got
# both: "applies when the amount paid is above USD 250 … If the booking is below that amount, … VND 200,000".
PICKUP_BOTH = re.compile(r"\bif (?:the|your) (?:booking|amount|total|stay)\b[^.]{0,60}\b(?:below|above|under|over|qualif)"
                         r"|confirm the (?:paid|total) amount|before sending this|whether (?:the|your) booking qualifies",
                         re.I)


def check_pickup_one_answer(text):
    if PICKUP_BOTH.search(text):
        raise Refused("a pick-up reply gives one answer, free or paid, never both and never the rule as a condition "
                      "(email-templates.md 7). pickup said CHECK → still one form, with the CHECK BEFORE SENDING "
                      "line on top for the person. No draft made.")


def check_booking_status(rows, ref):
    """dev 21/11: a guest asking whether HAYA has their booking is answered at once, sent by Emi, when the booking
    is on the intake sheet. Not on it → no such answer (find it, write the row, or --kind reply for a person)."""
    if not ref:
        raise Refused("a booking_status reply needs --ref: the booking_ref on the intake sheet")
    now = booking_state(rows(), ref) if rows is not None else []
    if not now:
        raise Refused(f"{ref} is not on the intake sheet: a booking_status answer only says what the sheet holds. "
                      "sheet-find the surname and arrival first; still nothing → --kind reply (a person sends it)")
    if all(r.get("action") == "CANCEL" for r in now):
        raise Refused(f"{ref} is cancelled on the sheet: not a booking_status answer, --kind reply for a person")
    channel = (now[0].get("channel_type") or "").strip()
    if channel not in ("OTA", "Direct"):
        raise Refused(f"{ref} is a {channel or '?'} booking: an agency asking whether HAYA has it gets the "
                      "confirmation (draft-confirmation), not a booking_status note")


def check_thanks(text, attach=None):
    """dev 22/11, on the reply to Trip.com Lodging Support (stop-sale thread): "Email đơn giản cảm ơn Khách thì ko
    cần phải duyệt. Được auto gửi". Widened by Karen 08/12 (code 10/12): a simple thanks, receipt or acknowledgement
    with no confirmation, PDF, price, payment or other decision is auto-sent too (email-templates.md 9). Anything
    more is --kind reply."""
    if attach:
        raise Refused("--kind thanks carries no file (Karen 08/12: no PDF in an auto-sent acknowledgement): a reply "
                      "with a file is --kind reply, or --kind invoice for our proforma. No draft made.")
    why = thanks_refusal(text)
    if why:
        raise Refused(f"{why}. --kind thanks is only a thank-you or acknowledgement of email-templates.md 9 (e.g. "
                      f"'Thank you for your email. We look forward to welcoming your guests.', 'We have received your "
                      f"email regarding booking <ref>, thank you.'). No draft made.")


# dev, 2026-12-23, Google Doc "HAYA PALMA - Emails to send automatically" (approved): four more kinds Emi sends by
# itself. Each says only what the intake sheet already holds, so each is checked against the booking's rows; anything
# more (a price, a payment, a promise, a question) is --kind reply / request for a person.
NOTE_MONEY = re.compile(r"\b\d{1,3}(?:[.,]\d{3})+\b|\bVND\b|\bUSD\b|\bđồng\b|\bprices?\b|\brates?\b|\btotal\b|"
                        r"\bamount\b|deposit|\bcọc\b|\bbank|tài khoản|discount|giảm giá|\bfree\b|miễn phí|"
                        r"complimentary|upgrade|nâng hạng|refund|hoàn tiền|\bwaive|скидк|бесплат|\bцен[аыу]\b|"
                        r"оплат|\?", re.I)
NOTE_OTHER = re.compile(r"cancel|\bhu[ỷỹ]\b|\bhủy\b|invoice|hoá đơn|hóa đơn|отмен|сч[её]т", re.I)
# The front desk is told by Sunny, never by the reply (AGENTS.md, Front-office work, dev 17/12)
FRONT_DESK_CLAIM = re.compile(r"front[- ]?office|front desk|reception|lễ tân|служб\w* при[её]м", re.I)
TRANSFER_WORD = re.compile(r"pick[- ]?up|transfer|xe đón|đưa đón|трансфер", re.I)
CONFIRM_WORD = re.compile(r"confirm|xác nhận|подтвер", re.I)
HHMM = re.compile(r"\b(\d{1,2})\s*[:hH.]\s*(\d{2})\b")
DMY = re.compile(r"\b(\d{1,2})[./-](\d{1,2})(?:[./-](\d{2,4}))?\b")
TAX_CODE = re.compile(r"\b\d{10}(?:-\d{3})?\b")
TAX_LABEL = re.compile(r"\bMST\b|mã số thuế|tax code|tax id|\bVAT\b", re.I)


def _live_booking(rows, ref, kind):
    if not ref:
        raise Refused(f"a {kind} needs --ref: the booking_ref on the intake sheet")
    now = booking_state(rows(), ref) if rows is not None else []
    if not now:
        raise Refused(f"{ref} is not on the intake sheet: a {kind} only repeats what the sheet holds. Write the row "
                      f"first (sheet-append), or --kind reply / request for a person. No draft made.")
    if all(r.get("action") == "CANCEL" for r in now):
        raise Refused(f"{ref} is cancelled on the sheet: not a {kind}. No draft made.")
    return now


def _bad_words(text, *patterns):
    return sorted({m.group(0).lower() for p in patterns for m in p.finditer(text)})


def _times(text):
    return {(int(h), int(m)) for h, m in HHMM.findall(text or "") if int(h) < 24 and int(m) < 60}


def _day_months(text):
    return {(int(d), int(m)) for d, m, _ in DMY.findall(text or "") if 0 < int(d) <= 31 and 0 < int(m) <= 12}


def check_arrival_note(rows, ref, text):
    """arrival_note: 'we have noted your arrival at around HH:MM on DD/MM/YYYY' (email-templates.md 5, Arrival time
    told), once the time is on the booking's row (arrival_time). The time in the reply is the row's."""
    now = _live_booking(rows, ref, "arrival_note")
    on_row = set().union(*(_times(r.get("arrival_time")) for r in now))
    if not on_row:
        raise Refused(f"{ref}'s current rows have no arrival_time: write the CHANGE row with the arrival time first "
                      f"(booking-intake.md). No draft made.")
    if not on_row & _times(text):
        raise Refused(f"the reply's arrival time is not the row's ({', '.join(f'{h:02d}:{m:02d}' for h, m in sorted(on_row))})"
                      f": the note repeats what is on the sheet. No draft made.")
    bad = _bad_words(text, NOTE_MONEY, NOTE_OTHER, FRONT_DESK_CLAIM, TRANSFER_WORD)
    if bad:
        raise Refused(f"an arrival_note only notes the arrival time and the check-in line ({', '.join(bad)}): a "
                      f"pick-up is --kind pickup, anything else --kind request for a person. No draft made.")


def check_name_change(rows, ref, text):
    """name_change: 'we have noted the guest name change for booking <ref>: <names>', once the CHANGE row with the
    new names is on the sheet. Every name on the row is in the note. No 'confirmed': the change confirmation with
    EZFOLIO's PDF still comes from job 2 (AGENTS.md rule 2)."""
    now = _live_booking(rows, ref, "name_change")
    if any(r.get("action") != "CHANGE" for r in now) or not any(
            re.search(r"name|tên|guest|имя|фамили", str(r.get("what_changed") or ""), re.I) for r in now):
        raise Refused(f"{ref}'s latest rows are not a CHANGE whose what_changed names the guest names: write that "
                      f"CHANGE row first. No draft made.")
    names = payments._names(now)
    said = set(re.findall(r"[a-z]+", payments._plain(text)))
    missing = sorted(names - said)
    if not names or missing:
        raise Refused(f"the note must give the guest names as on the row ({now[0].get('guest_names')}); missing: "
                      f"{', '.join(missing) or 'no names on the row'}. No draft made.")
    bad = _bad_words(text, NOTE_MONEY, NOTE_OTHER, FRONT_DESK_CLAIM, CONFIRM_WORD)
    if bad:
        raise Refused(f"a name_change note only says the new names are noted ({', '.join(bad)}): the change "
                      f"confirmation comes with EZFOLIO's PDF (draft-confirmation). No draft made.")


def check_reconfirm(rows, ref, text):
    """reconfirm: a booking re-confirmed with its EZFOLIO group code (email-templates.md 8), only once it is built
    (group code on the rows). The group code and the stay's dates in the reply are the row's; no amount."""
    now = _live_booking(rows, ref, "reconfirm")
    every = [r for r in rows() if _parts(ref) & _parts(r.get("booking_ref"))]
    codes = set().union(*(_group_codes(r, ("ezfolio_group_code", "Group code")) for r in now + every))
    if not codes:
        raise Refused(f"{ref} has no EZFOLIO group code yet: no reconfirmation before it is built (email-templates.md "
                      f"8, 'chờ EZFOLIO'). No draft made.")
    if not any(re.search(rf"(?<!\d){re.escape(c.lstrip('#'))}(?!\d)", text) for c in codes):
        raise Refused(f"the reconfirmation names the group code ({', '.join(sorted(codes))}). No draft made.")
    stay = _day_months(" ".join(str(now[0].get(k) or "") for k in ("arrival", "departure")))
    if len(stay) < 2 or not stay <= _day_months(text):
        raise Refused(f"the reconfirmation gives the stay as on the sheet ({now[0].get('arrival')} – "
                      f"{now[0].get('departure')}, DD/MM/YYYY). No draft made.")
    bad = _bad_words(text, NOTE_MONEY, FRONT_DESK_CLAIM)
    if bad:
        raise Refused(f"a reconfirmation carries no amount, payment ask or promise ({', '.join(bad)}): that is "
                      f"--kind reply for a person. No draft made.")


def check_vat_request(rows, ref, to, text):
    """vat_request (a forward): the guest's or agency's VAT invoice asked of the company accountant, with the
    company's tax code and the booking's group code in the note (department-forwards.md). An OTA's prepaid booking is
    invoiced by the OTA."""
    now = _live_booking(rows, ref, "vat_request")
    if (now[0].get("channel_type") or "").strip() == "OTA":
        raise Refused(f"{ref} is an OTA booking: its VAT invoice is the OTA's, not ours. No forward made.")
    lower = [a.lower() for a in to or []]
    if len(lower) != 1 or lower[0] not in VAT_ADDRESSES:
        raise Refused(f"a vat_request goes to one of {', '.join(VAT_ADDRESSES)} alone. No forward made.")
    if not (TAX_LABEL.search(text) and TAX_CODE.search(text)):
        raise Refused("the note gives the company's tax code (MST, 10 or 13 digits) as the sender wrote it: no tax "
                      "code in the email → ask the sender (--kind reply), not accounting. No forward made.")
    codes = set().union(*(_group_codes(r, ("ezfolio_group_code", "Group code")) for r in now))
    if codes and not any(c.lstrip("#") in text for c in codes):
        raise Refused(f"the note's first line is the group code (#{', #'.join(sorted(c.lstrip('#') for c in codes))})"
                      f". No forward made.")


NOTE_CHECKS = {"arrival_note": check_arrival_note, "name_change": check_name_change, "reconfirm": check_reconfirm}


def close_confirmations_of_cancelled(mail, st, tg, rows, ref, n, out=print):
    """Travel Concierge 2817840 (21/11): the agency wrote "please IGNORE this booking request, booking was
    cancelled" and confirmation #1547 stayed in Drafts beside the cancellation reply. Once the CANCEL rows are on
    the sheet, every open confirmation draft of that booking goes to Deleted Items."""
    if not ref or rows is None:
        return
    now = booking_state(rows(), ref)
    if not now or any(r.get("action") != "CANCEL" for r in now):
        return
    mine = _parts(ref)
    for old, r in list(st.data["reviews"].items()):
        if (r.get("kind") == "confirmation" and r.get("status") in (REVIEW_OPEN, "approved")
                and mine & _parts(r.get("ref"))):
            review.replaced(mail, st, tg, old, n, out=out)


FRONT_OFFICE = "haya@haya-hotels.com"


def check_no_front_office_forward(to, allow_vcc=False):
    """dev 30/10: front office reads a booking's requests in its EZFOLIO notes, so nothing is forwarded to haya@."""
    if FRONT_OFFICE in {a.lower() for a in to or []} and not allow_vcc:
        raise Refused(f"no forwards to front office ({FRONT_OFFICE}): put the requests in the row's special_requests "
                      "and notes item 5 (a CHANGE row for a booking already on the sheet); front office sees them in "
                      "EZFOLIO (department-forwards.md)")


def note_pending_same(st, how, kind, ref, to, out=print):
    """Audit 30/10 (F-10): an older draft of the same kind for the same booking and recipient still waits on
    Telegram. Nothing is changed; the report tells the reviewer which one to deny."""
    if not ref:
        return []
    lower = {a.lower() for a in to or []}
    older = [n for n, r in st.data["reviews"].items()
             if r.get("status") == REVIEW_OPEN and r.get("how") == how and r.get("kind") == kind
             and (r.get("ref") or "") == ref and (not lower or lower & {a.lower() for a in r.get("to") or []})]
    if older:
        out(f"NOTE: {', '.join('#' + n for n in older)} still pending for {ref} ({how}, {kind}). If this draft "
            f"replaces it, say in the report: 'deny {', '.join('#' + n for n in older)}, replaced by the new one'")
    return older


def _replaces(args):
    return [_review_n(x) for x in re.split(r"[,\s]+", getattr(args, "replaces", "") or "") if x.strip()]


def draft_link(mail, st, n, out=print):
    """dev, 2026-12-22: front office asks Sunny for an email, Emi drafts it and Sunny posts this link. Changes nothing."""
    try:
        n, r = st.review(n)
    except KeyError as e:
        raise Refused(str(e).strip("'\"")) from None
    if not review.in_outlook(r):
        raise Refused(f"#{n} waits on Telegram and is not in Outlook yet: no link")
    try:
        link = mail.draft_link(r["draft_id"])
    except PermissionError as e:
        raise Refused(str(e)) from None
    if not link:
        raise Refused(f"Outlook gave no link for #{n}")
    out(f"#{n} to {', '.join(r.get('to') or [])}: {link}")
    return link


def still_in_drafts(mail, st, n, r):
    if review.in_outlook(r) and mail.get_draft(r["draft_id"]) is None:
        st.close_review(n, "gone", "no longer in Drafts: sent or deleted in Outlook")
        return False
    return True


def check_one_open_draft(mail, st, how, kind, ref, to, source, replaces):
    """Audit 03/11: three Odeon drafts for one booking, and an old 'not received yet' reply sent after the new
    decision. A guest or agency gets one open draft per booking (or per email when there is no ref): an older one
    still waiting or accepted but unsent is refused unless the new one replaces it (--replaces N)."""
    if kind not in GUEST_KINDS + ("reply", "decline"):
        return []
    lower = {a.lower() for a in to or []}
    older = []
    for n, r in st.data["reviews"].items():
        if r.get("status") not in (REVIEW_OPEN, "approved") or r.get("how") not in ("reply", "new"):
            continue
        same = (r.get("ref") or "") == ref if ref else r.get("source") == source
        if not same or r.get("kind") != kind or (lower and not lower & {a.lower() for a in r.get("to") or []}):
            continue
        if still_in_drafts(mail, st, n, r):
            older.append(n)
    unnamed = [n for n in older if n not in replaces]
    if unnamed:
        names = ", ".join("#" + n for n in unnamed)
        raise Refused(f"{names} ({kind}, {ref or 'same email'}) is still in Drafts or waiting on Telegram. One open "
                      f"draft per booking: if this one replaces it, add --replaces {','.join(unnamed)} (the old one "
                      f"goes to Deleted Items); if it says the same thing, don't write it again. Answering a "
                      f"second email of the same booking: one draft that answers both, --replaces the old one")
    stray = [n for n in replaces if n not in older]
    if stray:
        raise Refused(f"--replaces {', '.join('#' + n for n in stray)}: not an open {kind} draft for "
                      f"{ref or 'this email'}")
    return older


def close_replaced(mail, st, tg, older, n, out=print):
    for old in older:
        review.replaced(mail, st, tg, old, n, out=out)


def check_forward(mail, st, args, to, text, out=print):
    """What every forward must pass, drafted or sent."""
    check_no_gaps(text, args.message_id)
    sender = _sender_of(mail, args.message_id)
    if is_internal(sender) and sender.lower() in [a.lower() for a in to]:
        raise Refused(f"{sender} forwarded this email to us: it already has it. Don't forward it back. Answer the "
                      f"guest or agency with draft-reply --to <the quoted From: address> --cc {sender}")
    # Karen's 08/12 VCC routing instruction: only the Mastercard VCC-payment notice may be
    # drafted to HAYA front office; other front-office forwards remain refused.
    source = mail.get_message_text(args.message_id)
    is_vcc_notice = (
        (source.get("subject") or "").strip().lower() == "payment details from room deal mc tac"
        and _sender_of(mail, args.message_id).lower() == "incontrol@mastercard.com"
    )
    allow_vcc = (is_vcc_notice and {a.lower() for a in to or []} == {FRONT_OFFICE})
    check_no_front_office_forward(to, allow_vcc=allow_vcc)
    note_pending_same(st, "forward", args.kind, args.ref, to, out=out)
    lower = {a.lower() for a in to}
    for n, r in st.data["reviews"].items():
        # Slips and Palma mail are forwarded once (Tracy audit 29/10); a denied draft may be redone
        if (r.get("how") == "forward" and r.get("source") == args.message_id and r.get("status") != "denied"
                and lower & {a.lower() for a in r.get("to") or []}):
            if r.get("status") == "gone" and deleted_not_sent(mail, args.message_id, lower):
                continue  # gone = sent or deleted: #525 of 05/11 was deleted, and this blocked doing it again
            raise Refused(f"this email already has a forward to {', '.join(sorted(lower & {a.lower() for a in r['to']}))}"
                          f" (draft #{n}, {r.get('status')}): never forward twice")


def draft_forward(mail, st, args, tg=None, out=print, rows=None):
    """rows: callable giving the intake rows, for --kind cancel_notice (dev 12/12)."""
    to = _addresses(args.to)
    text = read_text(args.body)
    check_forward(mail, st, args, to, text, out=out)
    if args.kind == CANCEL_NOTICE:
        if rows is None:
            raise Refused("a cancel_notice needs the intake sheet, which couldn't be read")
        check_cancel_notice(rows(), args.ref, to, text)
    elif args.kind == "vat_request":
        if rows is None:
            raise Refused("a vat_request needs the intake sheet, which couldn't be read. No forward made.")
        rows = functools.lru_cache(maxsize=None)(rows)
        check_vat_request(rows, args.ref, to, text)
    elif ACCOUNTING in {a.lower() for a in to}:
        out("NOTE: a payment slip goes with forward-slip, not draft-forward (department-forwards.md)")
    auto = args.kind in auto_send_kinds()
    if telegram_first(tg) and not auto:
        n = review.propose(mail, st, tg, pending_store(), how="forward", source=args.message_id, kind=args.kind,
                           ref=args.ref, row=int(args.row or 0), text=text, to=to)
        st.record_draft(review.PENDING + n, args.ref or "", int(args.row or 0), args.kind)
        out(f"forward draft #{n} sent to Telegram for review, not in Outlook until Accept: {review.PENDING}{n} "
            f"(to {', '.join(to)})")
        return {"id": review.PENDING + n}
    d = mail.forward_draft_with_text(args.message_id, to, text)
    _record(st, d, args)
    n = review.opened(mail, st, tg, d["id"], how="forward", source=args.message_id, kind=args.kind, ref=args.ref,
                      row=int(args.row or 0), text=text, to=to, notice=not auto)
    if auto:
        return auto_send(mail, st, tg, n, d, args, text, out=out, rows=rows)
    out(f"forward draft #{n} saved in Drafts: {d['id']} (to {', '.join(to)})")
    return d


def send_slips():
    """EMI_SEND_SLIPS=1 (dev, 2026-11-04): forward-slip sends. Needs Karen's Mail.Send sign-in. Off = a draft."""
    return os.environ.get("EMI_SEND_SLIPS", "") == "1"


def deleted_not_sent(mail, message_id, to):
    """A forward that left Drafts and isn't in Sent Items. Sent Items unreadable = not known, so False."""
    try:
        return not in_sent_items(mail, message_id, to)
    except (OSError, httpjson.HttpError):
        return False


def in_sent_items(mail, message_id, addresses=(ACCOUNTING,)):
    """A forward of this email to these addresses already in Sent Items, by subject, since the email arrived: a
    person's own forward, or a run that stopped after sending. A second slip with the same subject can match too,
    which is why this holds the forward as a draft instead of refusing it."""
    src = mail.get_message_text(message_id)
    subject = clean_subject(src.get("subject", "")).lower()
    for m in mail.list_sent_since(src.get("receivedDateTime", "")):
        to = {x["emailAddress"]["address"].lower() for x in m.get("toRecipients") or []}
        if to & set(addresses) and subject in clean_subject(m.get("subject", "")).lower():
            return True
    return False


def slip_hold(mail, args, text):
    """Why this slip must wait for a person, or '' to send it. Unsure = hold: an unsent draft costs a click, a
    wrong send can't be taken back."""
    if CHECK_MARK.lower() in text.lower():
        return "còn dòng [CHECK BEFORE SENDING], một người phải xem trước"
    try:
        if in_sent_items(mail, args.message_id):
            return "Sent Items đã có forward cùng tiêu đề cho kế toán, kiểm tra xem có trùng không"
    except (OSError, httpjson.HttpError) as e:
        return f"không đọc được Sent Items ({type(e).__name__})"
    return ""


def forward_slip(mail, st, args, tg=None, out=print):
    """A payment slip to accounting, sent with nobody pressing Send (dev, 2026-11-04, Karen's OK). The one exception
    to AGENTS.md rule 1: a fixed address, no --to. Anything that stops the send leaves a normal draft in Outlook
    with the reason on Telegram, so a slip is never lost. Always through Outlook, whatever EMI_DRAFT_MODE says."""
    to = [ACCOUNTING]
    text = read_text(args.body)
    check_forward(mail, st, args, to, text, out=out)
    auto = send_slips()
    held = slip_hold(mail, args, text) if auto else ""
    d = mail.forward_draft_with_text(args.message_id, to, text)
    _record(st, d, args)
    n = review.opened(mail, st, tg, d["id"], how="forward", source=args.message_id, kind=args.kind, ref=args.ref,
                      row=int(args.row or 0), text=text, to=to, notice=False)
    st.save()  # before the send: a run that stops after it must not forward the slip again
    if auto and not held:
        try:
            mail.send_slip_forward(d["id"])
            review.sent(st, tg, n)
            out(f"forward #{n} SENT to {ACCOUNTING}, no review needed")
            return d
        except (SendBlocked, OSError, httpjson.HttpError) as e:
            held = f"gửi lỗi ({type(e).__name__}: {str(e)[:120]})"
    review.notify(tg, n, st.data["reviews"][n], held=held)
    out(f"forward draft #{n} saved in Drafts: {d['id']} (to {ACCOUNTING})" + (f", NOT sent: {held}" if held else ""))
    return d


def draft_attach(mail, st, draft_id, path, out=print):
    if re.fullmatch(r"#?\d+", draft_id.strip()):  # dev 22/12: staff's "attach it" through Sunny names draft #n
        try:
            n, r = st.review(_review_n(draft_id))
        except KeyError as e:
            raise Refused(str(e).strip("'\"")) from None
        if r["status"] != REVIEW_OPEN:
            raise Refused(f"#{n} is {r['status']}: nothing to attach to")
        if r.get("awaiting_pdf") or r.get("awaiting_invoice"):
            raise Refused(f"#{n} waits for its own PDF or invoice: confirmation-attach {n}")
        if review.in_outlook(r) and mail.get_draft(r["draft_id"]) is None:
            st.close_review(n, "gone", "no longer in Drafts: sent or deleted in Outlook")
            raise Refused(f"#{n} is no longer in Drafts: a person sent or deleted it in Outlook")
        draft_id = r["draft_id"]
    with open(path, "rb") as f:
        data = f.read()
    name = os.path.basename(path)
    ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    if draft_id.startswith(review.PENDING):
        if review.attached(st, draft_id, name, data, ctype, store=pending_store()) is None:
            raise Refused(f"no draft {draft_id}")
        out(f"attached {name} to {draft_id} (goes into Outlook with the draft on Accept)")
        return
    mail.add_attachment(draft_id, name, data, content_type=ctype)
    review.attached(st, draft_id, name)
    out(f"attached {name} to {draft_id}")


def _review_n(text):
    m = re.fullmatch(r"#?(\d+)", text.strip())
    if not m:
        raise Refused(f"a draft number looks like 12 or #12 — got {text!r}")
    return m.group(1)


# --- inquiries (no booking yet) ---

OTHER_CHANNELS = {
    "Tour operator": "to-price --operator <Anex|Crystal Bay|Odeon|Pegas|Selfie> prices from that operator's own "
                     "contract; Fun and Sun has no contract — Karen",
    "OTA": "OTAs book through their own systems; an OTA inquiry by email goes to Karen",
}


def _today_vn():
    return datetime.now(VN).date()


def load_availability(out=print):
    """The availability sheet, or None with a GAP line when it can't be read."""
    try:
        return config.availability()
    except Exception as e:  # sheet not shared, network, layout changed: the quote still prints its prices
        out(f"GAP: availability sheet not readable ({e}) — availability and stop-sale NOT checked; "
            f"a person must check before sending")
        return None


AVAILABILITY_GAP_NEXT = ("AVAILABILITY NOT CHECKED: a direct booking — write the row as the email asks, with "
                         "'availability: not checked – Future Availability sheet not readable' in missing_info, and "
                         "carry on with the run (mark-scanned as usual); one line for Karen at the top of the report. "
                         "TA, OTA and B2B bookings need no check (Karen, 04/11)")
STALE_NEXT = ("Its figures can miss recent bookings: don't tell anyone a room is free or full from it. Inquiry: "
              "the full best answer with prices, 'subject to availability', and first line '[CHECK BEFORE SENDING: "
              "availability – sheet {age}]', plus ask-karen. Direct booking: 'availability: not checked – sheet "
              "{age}' in missing_info. One line for Karen at the top of the report.")


def _stale(data):
    return avail.stale(data, datetime.now(VN))


def run_availability(args, data, out=print):
    try:
        result = avail.check(data, quoting.parse_date(args.arrival), quoting.parse_date(args.departure), _today_vn())
    except (avail.AvailabilityError, quoting.QuoteError) as e:
        raise Refused(str(e)) from None
    out(avail.render(data, result))
    age = _stale(data)
    if age:
        out(f"AVAILABILITY STALE: sheet {age}. " + STALE_NEXT.format(age=age))
    if args.alloc:
        alloc = {k.strip(): int(v) for k, v in (part.split(":") for part in args.alloc.split(","))}
        problems = avail.fits(result, alloc)
        if problems:
            out("DOES NOT FIT: " + "; ".join(problems))
        else:
            out(("NOT VERIFIED (stale sheet): " if age else "FITS: ") + args.alloc)
    return result


def check_not_stop_sales(kind, subject=""):
    """04/11: 26+ stop-sales drafts in a day, written by job 1 on every run. The list has one maker now."""
    if kind == "stop_sales" or "stop sale" in subject.lower():
        raise Refused("the stop-sell list goes out only from the daily stop-sales command, never as a written draft")


def stop_sales_gap(tg, why, out=print):
    out(f"STOP SALES NOT CHECKED: {why}. No list today; the last one stands")
    if tg is not None:
        try:
            tg.send(f"⚠️ Stop sell hôm nay chưa làm được: {telegram.esc(why)}", topic="report")
        except Exception as e:  # the line above is still in the job's output
            out(f"Telegram: {type(e).__name__}")


def draft_stop_sales(mail, st, tg, chart, text, subject, out=print):
    """One open list at a time: the new chart takes the place of any list nobody has sent yet (the whole chart is in
    every file). EMI_AUTO_SEND names stop_sales → sent at once (Karen's auto-send list, item 2; dev 21/11)."""
    older = [n for n, r in st.data["reviews"].items() if r.get("kind") == "stop_sales"
             and r.get("status") in (REVIEW_OPEN, "approved") and still_in_drafts(mail, st, n, r)]
    files = [chart]
    bcc = list(stop_sales.RECIPIENTS)
    auto = "stop_sales" in auto_send_kinds()
    if telegram_first(tg) and not auto:
        n = review.propose(mail, st, tg, pending_store(), how="new", source="", kind="stop_sales", text=text, bcc=bcc,
                           files=files, new_subject=subject)
        st.record_draft(review.PENDING + n, "", 0, "stop_sales")
        out(f"stop-sale draft #{n} sent to Telegram for review, not in Outlook until Accept: {review.PENDING}{n}")
        close_replaced(mail, st, tg, older, n, out=out)
        return n
    d = mail.create_new_draft([], subject, text, bcc=bcc)
    try:
        for fname, fdata, ctype in files:
            mail.add_attachment(d["id"], fname, fdata, content_type=ctype)
    except Exception:  # a list without its chart must not sit in Drafts; the next run writes it again
        mail.delete_draft(d["id"])
        raise
    st.record_draft(d["id"], "", 0, "stop_sales")
    n = review.opened(mail, st, tg, d["id"], how="new", source="", kind="stop_sales", text=text, bcc=bcc,
                      attachments=[f[0] for f in files], notice=not auto)
    close_replaced(mail, st, tg, older, n, out=out)
    if auto:
        auto_send(mail, st, tg, n, d, SimpleNamespace(kind="stop_sales", ref=""), text, out=out)
    else:
        out(f"stop-sale draft #{n} saved in Drafts: {d['id']} (bcc {', '.join(bcc)})")
    return n


def load_stop_sale(out=print):
    """(Long's newest OTA chart, the transport to export it), or (None, the reason it can't be read)."""
    try:
        call = config.stop_sale_transport()
        return stop_sales.load(call, config.STOP_SALE_FOLDER_ID), call
    except Exception as e:  # folder not shared, network, Long's layout changed: no email, a line for the team
        return None, f"Long's stop-sale chart not readable ({type(e).__name__}: {str(e)[:200]})"


def run_stop_sales(mail, st, tg, data, call, preview=False, out=print):
    """Job 5 (dev, 2026-11-21: 09:00, 12:00, 17:00): Long's newest "Stop Sale OTA — HAYA" chart to the partners, only
    when its closed nights differ from the last list they got. Same closed nights → no email."""
    today = _today_vn()
    why = stop_sales.stale(data, datetime.now(timezone.utc), today)
    if why:
        stop_sales_gap(tg, why, out=out)
        return None
    last = st.data.get("stop_sales_report") or {}
    before = stop_sales.from_state(last["rows"]) if "rows" in last else None
    new, reopened = stop_sales.changes(data["closed"], before, today)
    out(f"STOP SALES {today:%d/%m/%Y}: {data['name']} ({data['id']}), {len(data['closed'])} line(s) closed, "
        f"{len(new)} new, {len(reopened)} reopened"
        + (f", last list sent {last['at']}" if last.get("at") else ""))
    if preview:
        return new, reopened
    first = before is None
    if not ((first and new) or (not first and (new or reopened))):
        out("STOP SALES: no change since the last list, nothing to the partners")
        return new, reopened
    chart = (stop_sales.attachment_name(today), stop_sales.export_xlsx(call, data["id"]), stop_sales.XLSX)
    text = stop_sales.body(new, reopened, today, first)
    draft_stop_sales(mail, st, tg, chart, text, stop_sales.subject(today), out=out)
    st.data["stop_sales_report"] = {"date": today.isoformat(), "at": datetime.now(VN).strftime("%d/%m/%Y %H:%M"),
                                    "file": data["name"], "file_id": data["id"],
                                    "rows": stop_sales.to_state(data["closed"])}
    return new, reopened


STOP_SALE_FROM = "2026-11-20T00:00:00Z"  # Long's charts went as .xlsx from 21/11; Emi's PDFs before it aren't read
# Karen took the booking all the same (her answer to the partner's reply, or E-nnn)
STOP_SALE_ACCEPTED = re.compile(r"accepted by Karen despite (?:the )?stop sale", re.I)


def sync_stop_sale_history(mail, st, rebuild=False, out=print):
    """Read the stop-sale charts that left sales@ (Sent Items, the .xlsx) into st['stop_sales_history'], oldest first:
    {"spans": {"QPL|2027-01-03": [[since, until], ...]}, "seen": [message ids], "through": sentDateTime}."""
    h = st.data.get("stop_sales_history")
    if rebuild or not h:
        h = {"spans": {}, "seen": [], "through": ""}
    seen = set(h["seen"])
    sent = [m for m in mail.list_sent_since(h["through"] or STOP_SALE_FROM)
            if m["id"] not in seen and stop_sales.is_chart_mail(m.get("subject")) and m.get("hasAttachments", True)]
    read, gaps = 0, []
    for m in sorted(sent, key=lambda m: m.get("sentDateTime") or ""):
        files = [a for a in mail.list_attachments(m["id"])
                 if stop_sales.ATTACHMENT.match(a.get("name") or "") and a.get("data")]
        if files:
            try:
                closed, codes = stop_sales.read_chart_xlsx(files[0]["data"])
            except Exception as e:  # a chart Emi can't read is said, never guessed
                gaps.append(f"{m.get('sentDateTime')} {files[0]['name']}: {type(e).__name__}: {str(e)[:120]}")
                continue
            pairs, unknown = stop_sales.closed_codes(closed, codes)
            if unknown:
                gaps.append(f"{files[0]['name']}: room types with no room code: {', '.join(unknown)}")
            stop_sales.apply_sent(h["spans"], pairs, m["sentDateTime"])
            read += 1
        h["through"] = max(h["through"], m.get("sentDateTime") or "")
        seen.add(m["id"])
    stop_sales.prune(h["spans"], _today_vn())
    h["seen"] = sorted(seen)[-300:]
    st.data["stop_sales_history"] = h
    shut = sum(1 for sp in h["spans"].values() if sp and sp[-1][1] is None)
    out(f"STOP SALE HISTORY: {read} chart(s) read, last sent {h['through'] or 'none'}, {shut} room-code night(s) "
        f"closed now")
    for g in gaps:
        out(f"GAP: {g}")
    return h


def sync_stop_sale_history_safe(mail, st, out=print):
    try:
        return sync_stop_sale_history(mail, st, out=out)
    except Exception as e:  # job 5's email is out already; the history waits for the next run
        out(f"GAP: stop-sale history not updated ({type(e).__name__}: {str(e)[:200]})")
        return None


def _vn_time(text):
    when = schema._date(text or "", "%d/%m/%Y %H:%M")
    return when.replace(tzinfo=VN) if when else None


def stop_sale_hits(spans, code, arrival, departure, received):
    a, d = schema._date(arrival or "", "%d/%m/%Y"), schema._date(departure or "", "%d/%m/%Y")
    when = _vn_time(received)
    if not (a and d and when and code):
        return []
    return stop_sales.leaks(spans, code, a.date(), d.date(), when)


def check_stop_sale_leak(st, records, out=print, chart=None):
    """dev, 2026-11-26 (MG AGIN303795261, Tiket 80887501): a NEW booking from a stop-sale partner on nights the
    partner had been told were stopped (24 hours before it came in, still stopped) is not accepted: no row, the
    partner is told (draft-reply --kind stop_sale_decline). A booking that came through SynXis was sold from HAYA's
    own channel manager, not the partner's mistake: not checked.
    Long, 18/12 (Trip.com 1433816956494328, MG AGRU526570261284454 declined on 16/12's stop, both nights reopened by
    his chart of 17/12 15:06): his tool opens and closes the extranets from its newest hourly chart, so a night that
    chart sells is taken, and a chart Emi can't read or that is old declines nothing. chart: Long's newest chart
    (tests), else read from Drive."""
    news = [r for r in records if r.get("action") == "NEW"]
    if not news:
        return
    company, ref = str(news[0].get("company") or ""), str(news[0].get("booking_ref") or "").strip()
    name = stop_sales.partner(company)
    if not name or "synxis" in ref.lower() or any(STOP_SALE_ACCEPTED.search(str(r.get("internal_notes") or ""))
                                                    for r in news):
        return
    spans = ((st.data.get("stop_sales_history") or {}).get("spans") if st else None) or {}
    if not spans:
        out("STOP SALE NOT CHECKED: no stop-sale history on this host yet (stop-sales-history --rebuild)")
        return
    hits = []
    for r in news:
        hits += stop_sale_hits(spans, str(r.get("room_code") or ""), r.get("arrival"), r.get("departure"),
                               r.get("received_at"))
    if not hits:
        return
    data = chart if chart is not None else load_stop_sale()[0]
    now = datetime.now(timezone.utc)
    stopped, why = stop_sales.still_closed(hits, data, now, _today_vn())
    if stopped is None:
        out(f"STOP SALE NOT CHECKED: {company} {ref} is on nights the partners were told were stopped, but {why}: "
            f"not declined, the row goes in. A person checks the extranet")
        return
    if len(stopped) < len(hits):
        gone = ", ".join(f"{n:%d/%m/%Y} {c}" for n, c, _ in sorted(set(hits) - set(stopped)))
        out(f"STOP SALE REOPENED: {gone} open again in Long's chart of "
            f"{data['created'].astimezone(VN):%d/%m/%Y %H:%M}" if data.get("created") else
            f"STOP SALE REOPENED: {gone} open again in Long's newest chart")
    hits = stopped
    if not hits:
        return
    since = min(h[2] for h in hits).astimezone(VN)
    made = f" ({data['created'].astimezone(VN):%d/%m/%Y %H:%M})" if data.get("created") else ""
    lines = ", ".join(f"{n:%d/%m/%Y} {c}" for n, c, _ in sorted(hits))
    st.data.setdefault("stop_sale_leaks", {})[ref] = {
        "partner": name, "to": list(stop_sales.PARTNERS[name][0]), "company": company, "nights": lines,
        "since": since.strftime("%d/%m/%Y %H:%M"), "received": news[0].get("received_at") or "",
        "at": datetime.now(VN).strftime("%d/%m/%Y %H:%M")}
    st.save()
    raise Refused(f"STOP SALE LEAK: {company} {ref}, received {news[0].get('received_at')}: {lines} stopped in the "
                  f"chart sent to {name} since {since:%d/%m/%Y %H:%M} (Vietnam time), and still stopped in Long's "
                  f"newest chart{made}. Not accepted (dev, 26/11): NO "
                  f"ROW. Reply: draft-reply <message_id> <body> --kind stop_sale_decline --ref \"{ref}\" "
                  f"(email-templates.md 9c; goes to {', '.join(stop_sales.PARTNERS[name][0])}); then done "
                  f"<message_id> \"STOP SALE LEAK: declined #n, no row\". Karen takes it all the same → "
                  f"internal_notes \"Accepted by Karen despite stop sale E-…\" and run this again")


STOP_SALE_WORDS = re.compile(r"\bstop[- ]?(?:sale|sell)s?\b|\bclosed (?:for sale|out)\b", re.I)


def check_stop_sale_decline(st, ref, text):
    """The decline goes only for a leak sheet-append found, and says why: the stop sale, the booking's number."""
    leak = (st.data.get("stop_sale_leaks") or {}).get(ref or "")
    if not leak:
        raise Refused(f"--kind stop_sale_decline needs --ref of a booking sheet-append refused as STOP SALE LEAK "
                      f"({ref or 'no --ref'} is not one). No draft made.")
    numbers = [p for p in re.findall(r"[A-Z0-9]{5,}", ref.upper()) if any(ch.isdigit() for ch in p)]
    if not STOP_SALE_WORDS.search(text) or (numbers and not any(p in text.upper() for p in numbers)):
        raise Refused("a stop-sale decline names the booking's number and says the dates were on stop sale "
                      "(email-templates.md 9c). No draft made.")
    return leak


def print_stop_sale_check(st, spec, out=print):
    parts = [p.strip() for p in spec.split("|")]
    if len(parts) != 5:
        raise Refused('--check "COMPANY|ROOM_CODE|DD/MM/YYYY arrival|DD/MM/YYYY departure|DD/MM/YYYY HH:MM received"')
    company, code, arrival, departure, received = parts
    spans = (st.data.get("stop_sales_history") or {}).get("spans") or {}
    hits = stop_sale_hits(spans, code, arrival, departure, received) if stop_sales.partner(company) else []
    name = stop_sales.partner(company)
    if hits:  # Long, 18/12: a night his newest chart sells again is taken
        stopped, why = stop_sales.still_closed(hits, load_stop_sale()[0], datetime.now(timezone.utc), _today_vn())
        if stopped is None:
            out(f"Long's newest chart not checked ({why}): no decline")
            return []
        hits = stopped
    out(f"{company} ({name or 'not a stop-sale partner'}) {code} {arrival}-{departure} received {received}: "
        + ("LEAK " + ", ".join(f"{n:%d/%m/%Y} since {s.astimezone(VN):%d/%m/%Y %H:%M}" for n, _, s in hits)
           if hits else "not a leak"))
    return hits


def run_quote(args, out=print, availability=None):
    if args.channel not in quoting.TABLES:
        raise Refused(f"quote covers the TA and direct-guest tables only. "
                      f"{args.channel}: {OTHER_CHANNELS.get(args.channel, 'Karen')}")
    try:
        kids = [int(x) for x in re.split(r"[;,\s]+", args.children.strip()) if x] if args.children else []
    except ValueError:
        raise Refused(f"--children takes ages separated by ';', e.g. '13;5' — got {args.children!r}") from None
    alloc = None
    if args.alloc:
        try:
            alloc = {k.strip(): int(v) for k, v in (part.split(":") for part in args.alloc.split(","))}
        except ValueError:
            raise Refused(f"--alloc looks like 'STD:3,TPL:1' — got {args.alloc!r}") from None
    try:
        q = quoting.quote(quoting.parse_date(args.arrival), quoting.parse_date(args.departure), args.adults, kids,
                          rooms=args.rooms, room_type=args.room_type, alloc=alloc, twin=args.twin, indian=args.indian,
                          data=quoting.load_channel(args.channel))
    except quoting.QuoteError as e:
        raise Refused(str(e)) from None
    result = None
    if availability is not None:
        try:
            result = avail.check(availability, q["arrival"], q["departure"], _today_vn())
        except avail.AvailabilityError as e:
            q["gaps"] = [g for g in q["gaps"] if not g.startswith("availability")] + [str(e)]
        else:
            q["gaps"] = [g for g in q["gaps"] if not g.startswith("availability")]
    out(quoting.render(q))
    if result is not None:
        if args.channel != "TA":  # the stop-sale is for travel agencies' room requests only (MEMORY.md, Stop-sale)
            result = {**result, "stop_sale": []}
        age = _stale(availability)
        out("\n" + avail.render(availability, result))
        if age:
            out(f"AVAILABILITY STALE: sheet {age}. " + STALE_NEXT.format(age=age))
        for label, o in q["options"]:
            problems = avail.fits(result, o["alloc"])
            if result["stop_sale"]:
                # rooms may be free, but the rule says the dates are not offered at all
                problems = [f"stop-sale on {', '.join(f'{n:%d/%m}' for n in result['stop_sale'])}"] + problems
            state = "NOT VERIFIED (stale sheet)" if age else "AVAILABLE"
            out(f"OPTION {label}: " + (state if not problems else "NOT AVAILABLE — " + "; ".join(problems)))
    q["availability"] = result
    return q


SEA_VIEW = ("DLX-SV", "SUITE-SV")  # the two types the Future Availability sheet names SEAVIEW (dev, 05/11)


def run_upgrade(args, data, out=print):
    """A guest asks for a sea-view room (dev, 05/11): is either sea-view type free every night, and what does it cost
    over the booked type. The difference comes from one table: the sender's, and the TA card for an OTA, which has none
    (dev 04/11). data None = the sheet can't be read."""
    if args.channel == "Tour operator":
        raise Refused("a tour operator's upgrade is priced by its contract, not here: ask-karen")
    table = "TA" if args.channel == "OTA" else args.channel
    rates = quoting.load_channel(table)
    try:
        kids = [int(x) for x in re.split(r"[;,\s]+", (args.children or "").strip()) if x]
        arrival, departure = quoting.parse_date(args.arrival), quoting.parse_date(args.departure)
    except (ValueError, quoting.QuoteError) as e:
        raise Refused(str(e)) from None

    def priced(code):
        return quoting.quote(arrival, departure, args.adults, kids, alloc={code: args.rooms},
                             indian=args.indian and args.channel == "TA", data=rates)

    try:
        booked = priced(args.booked)
    except quoting.QuoteError as e:
        raise Refused(f"{args.booked}: {e}") from None
    result, age = None, None
    if data is not None:
        try:
            result, age = avail.check(data, arrival, departure, _today_vn()), _stale(data)
        except avail.AvailabilityError as e:
            out(f"GAP: {e}")
    n = len(booked["nights"])
    out(f"UPGRADE from {args.booked}, {args.rooms} room(s), {n} night(s), {args.arrival}–{args.departure}, prices from "
        f"{rates.get('label', table)}" + (" (the OTA has no table: TA card)" if args.channel == "OTA" else ""))
    for gap in booked["gaps"]:
        if not gap.startswith("availability"):
            out(f"GAP: {gap}")
    free = 0
    for code in SEA_VIEW:
        name = next(r["name_en"] for r in rates["rooms"] if r["code"] == code)
        if code == args.booked:
            continue
        try:
            extra = priced(code)["options"][0][1]["total"] - booked["options"][0][1]["total"]
        except quoting.QuoteError as e:
            out(f"OPTION {code} {name}: DOES NOT FIT — {e}")
            continue
        if extra <= 0:
            out(f"OPTION {code} {name}: NOT A PAID UPGRADE (no dearer than {args.booked}): ask-karen")
            continue
        problems = avail.fits(result, {code: args.rooms}) if result else []
        if problems:
            out(f"OPTION {code} {name}: NOT AVAILABLE — " + "; ".join(problems))
            continue
        per_night = extra / (n * args.rooms)
        sums = (f"{quoting.money(per_night)} VND × {n} night(s) × {args.rooms} room(s) = {quoting.money(extra)} VND"
                if per_night == int(per_night) else f"{quoting.money(extra)} VND over {n} night(s)")
        verified = result is not None and not age
        free += verified
        out(f"OPTION {code} {name}: {'AVAILABLE' if verified else 'NOT VERIFIED'} | surcharge {sums}")
    if data is None:
        out("AVAILABILITY NOT CHECKED: Future Availability sheet not readable. A CHECK line on the draft and ask-karen; "
            "nothing said to be free")
    elif age:
        out(f"AVAILABILITY STALE: sheet {age}. " + STALE_NEXT.format(age=age))
    elif result is not None and not free:
        out("NO SEA VIEW FREE: say so in the reply, no charge quoted (email-templates.md 5b)")


def run_pickup(sheet, args, out=print, live=None, st=None):
    """Free or paid airport pick-up for one booking: every room of it, every SynXis number (dev 06/11). The outcome
    is kept in the state: a pickup reply needs it, and only FREE or PAID goes out without a person (Karen 19/11)."""
    rows = sheet.rows() + live_rows(live, out)
    res = pickups.check(rows, args.booking_ref, _parts, ota_rooms=args.ota_rooms, paid_vnd=args.paid_vnd,
                        paid_usd=args.paid_usd)
    if res is None:
        raise Refused(f"no rows for booking_ref {args.booking_ref!r} on the sheet: write the booking first")
    out(pickups.render(res, _where))
    if st is not None:
        st.data.setdefault("pickups", {})[args.booking_ref] = {"outcome": res.get("outcome"),
                                                               "why": res.get("why", ""), "at": review.now_iso()}
        st.save()
    return res


def run_cancel_fee(sheet, args, out=print, live=None):
    rows = [r for r in sheet.rows() if _parts(r.get("booking_ref")) & _parts(args.booking_ref)]
    if not rows:
        rows = [r for r in live_rows(live, out) if _parts(r.get("booking_ref")) & _parts(args.booking_ref)]
        if rows:
            out(f"booking found on the live sheet only (live rows {', '.join(str(r['_row']) for r in rows)})")
    if not rows:
        raise Refused(f"no rows for booking_ref {args.booking_ref!r} on the sheet")
    if args.cancelled_at:
        try:
            when = datetime.strptime(args.cancelled_at.strip(), "%d/%m/%Y %H:%M")
        except ValueError:
            raise Refused("--cancelled-at is 'DD/MM/YYYY HH:MM' Vietnam time, from the cancellation email") from None
    else:
        when = datetime.now(VN).replace(tzinfo=None)
    try:
        c = cancelling.cancel_fee(rows, when, no_show=args.no_show)
    except (cancelling.CancelFeeError, quoting.QuoteError) as e:
        raise Refused(str(e)) from None
    out(cancelling.render(c))
    return c


# --- confirmation PDF (job 2) ---

ROW_SUMMARY = ("booking_ref", "company", "guest_names", "arrival", "departure", "nights", "room_code", "rooms",
               "adults", "children", "rate_per_night_vnd", "Average rate per night after discount", "total_vnd")


def _row(sheet, row):
    r = next((x for x in sheet.rows() if x["_row"] == int(row)), None)
    if r is None:
        raise Refused(f"row {row} is empty or not a data row")
    return r


def pdf_fetch(sheet, row, work_dir=None, out=print):
    """Download the file behind pdf_link on one row; print it next to the row so they can be compared."""
    work_dir = work_dir or WORK_DIR
    r = _row(sheet, row)
    url = sheet.link_in_cell(int(row), "pdf_link")
    if not url:
        raise Refused(f"row {row} has no pdf_link: the booking isn't built yet, no confirmation (AGENTS.md rule 2)")
    fid = drive.file_id(url)
    if not fid:
        raise Refused(f"row {row}: pdf_link is not a Google Drive file link: {url}")
    name, mime, data = drive.download(sheet.call, fid)
    folder = os.path.join(work_dir, "confirmations")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, attachments.safe_name(f"{r.get('booking_ref') or 'row'}-row{row}-{name}"))
    with open(path, "wb") as f:
        f.write(data)
    out(f"saved: {os.path.abspath(path)} ({mime}, {len(data)} bytes)")
    out("row: " + json.dumps({k: r.get(k, "") for k in ROW_SUMMARY if r.get(k)}, ensure_ascii=False))
    text = attachments.extract_text(path, data)
    out("file text (check every date, room, rate and total against the row):")
    out(attachments.clip(text))
    amounts = pdf_amounts(text)
    if amounts:  # dev 16/11: a booking with no price on the sheet takes the PDF's (booking-intake.md, Rates)
        out("AMOUNTS IN THE PDF: " + ", ".join(f"{a:,}" for a in amounts))
        line = pdf_rounding_line(booking_state(sheet.rows(), r.get("booking_ref", "")) or [r], amounts)
        if line:
            out(line)
    return path, name, mime, data


def pdf_rounding_line(state, amounts):
    """The PDF's figure a few đồng off the sheet's total is EZFOLIO rounding the nightly rate, not another price
    (Crystal Bay 1107315: 10,625,000 on the row and the PDF's Notice, 10,624,999 in its rate detail, E-668; 1107316
    11,900,000 / 11,899,998, E-728; Pegas 11136304 17,765,004). Under 1 đồng per room-night: the same total."""
    rows = [x for x in state if (x.get("action") or "").upper() != "CANCEL"]
    total = payments.total_of(rows)
    if not total:
        return ""
    room_nights = sum(max(operators._amount(x.get("rooms")), 1) * max(operators._amount(x.get("nights")), 1)
                      for x in rows)
    tol = schema.rounding_slack(room_nights, 1)
    near = [a for a in amounts if a != total and abs(a - total) <= tol]
    if not near:
        return ""
    return (f"PDF TOTAL = SHEET TOTAL (ROUNDING): the sheet says {total:,}; the PDF's "
            + ", ".join(f"{a:,} ({a - total:+,})" for a in near)
            + f" is EZFOLIO rounding the nightly rate (within {tol:,} VND for {room_nights} room-night(s)). The same "
            f"total: confirm with {total:,}. No hold, no question to Karen")


AMOUNT = re.compile(r"(?<![\d.,])([1-9]\d{0,2}(?:[.,]\d{3})+|[1-9]\d{5,9})(?:[.,]\d{1,2})?(?![\d.,]*\d)")


def pdf_amounts(text):
    """Money-sized numbers in the PDF (100,000 VND and up), largest first, each once: the total is usually the first.
    '7,437,500', '7.437.500', '7,437,500.00' and '7437500' are the same amount."""
    found = set()
    for m in AMOUNT.finditer(text or ""):
        n = int(re.sub(r"\D", "", m.group(1)))
        if 100_000 <= n <= 10_000_000_000:
            found.add(n)
    return sorted(found, reverse=True)


# What every confirmation must carry (skills/email-templates.md "Rules that apply to every email").
CONFIRMATION_MUST_HAVE = (
    ("1020729617", "the bank account number"),
    ("CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC", "the bank account name"),
    (("giờ Việt Nam", "Vietnam time"), "the deposit deadline in Vietnam time"),
    (("bao gồm ăn sáng", "including breakfast"), "the total's inclusion line"),
    # Sign-off as the sales mailbox writes it (dev, 2026-10-27; replaces Karen's "Best, / HAYA Team" of 08/10)
    ("Reservations Team", "the sign-off 'Trân trọng, / Best regards, + Reservations Team / HAYA Hotel Phu Quoc…'"),
)


def check_confirmation_text(body):
    missing = [what for needle, what in CONFIRMATION_MUST_HAVE
               if not any(n in body for n in (needle if isinstance(needle, tuple) else (needle,)))]
    if missing:
        raise Refused("the confirmation text doesn't follow skills/email-templates.md (section 1 for a new booking, "
                      f"2 for a change): missing {', '.join(missing)}. Rewrite it from the template; no draft made.")
    # Greeting says anh/chị (gender unknown): no lone "chị"/"anh" may be left from the template further down.
    if re.search(r"\banh\s*/\s*chị\b", body, re.I):
        lone = [line.strip() for line in body.splitlines()
                if re.search(r"(?<![/\w])(chị|anh)(?!\s*/)\b", re.sub(r"\banh\s*/\s*chị\b", "", line, flags=re.I),
                             re.I)]
        if lone:
            raise Refused("greeting is 'anh/chị' but these lines still say chị or anh alone — write Anh/Chị: "
                          + " | ".join(lone))


def check_operator_confirmation(body, ref="", group=""):
    """A tour operator's confirmation (tour-operators.md step 7): the group code and the operator's ref, the
    sign-off. No deposit or bank block: operators pay under their contract."""
    need = [("Reservations Team", "the sign-off 'Best regards, / Reservations Team / HAYA Hotel Phu Quoc…'")]
    if group:
        need.append((f"#{group.lstrip('#')}", f"the group code #{group.lstrip('#')}"))
    if ref:
        # Odeon's own number is enough: "4799222", not the sheet's "Odeon 4799222 (Coral Travel Poland; …)" (09/11)
        short = operators.voucher_ref(ref)
        full = ref.split("/")[0].strip()
        need.append((full if full in body else short, f"the operator's ref {short}"))
    missing = [what for needle, what in need if needle not in body]
    if missing:
        raise Refused("the confirmation text doesn't follow skills/email-templates.md section 6: missing "
                      f"{', '.join(missing)}. No draft made.")


# Cancellation terms (dev, 2026-11-27, EZFOLIO group 31347's PDF): HAYA's terms are free of charge 7 days before
# arrival, the TA template's line; EZFOLIO's PDF printed "free of charge 3 days prior" and is changed to 7 days. The
# email's cancellation line is the template's and is no longer compared with, rewritten from, or held on the PDF's
# (replaces audit 03/11's "the PDF's days" and the same morning's rewrite from the PDF): no question to Karen on it.


_SPLIT_DEPOSIT = re.compile(r"50\s*%.*(cọc|deposit)|(cọc|deposit).*50\s*%", re.I)
_SPLIT_BALANCE = re.compile(r"50\s*%.*(còn lại|remaining|balance)|(còn lại|remaining|balance).*50\s*%", re.I)
_AMOUNT = re.compile(r"\d{1,3}(?:[.,]\d{3})+|\d{5,}")
_RELEASE = (("if the deposit is not received", "if the full payment is not received"),
            ("không nhận được tiền cọc", "không nhận được đủ tiền thanh toán"))


def full_payment_fix(body, row, due):
    """dev, 2026-11-27 (Travel Concierge 2825005, 05/12, confirmed 27/11 14:05 with "50% by 14:05 on 29/11" and "the
    remaining 50% by 28/11"): when the 48-hour deposit deadline `due` is not before the balance date (check-in − 7
    days), the 50/50 split can't stand. The two payment lines become one: the full amount by `due`, or by 14:00 on
    the check-in day when `due` is that day or later. A travel agency's or a guest's confirmation only.
    Returns ([(old, new, kept)], [dropped lines]): `kept`: how many leading characters (bullet,
    "Label: ") the old and new lines share, which Outlook's HTML renders apart). ([], []) when nothing to change; Refused when the split is there but can't be read on two lines."""
    if row.get("channel_type") == "Tour operator" or is_ota_row(row):
        return [], []
    arrival = operators._date(row.get("arrival"))
    if (not arrival or due.date() < arrival - timedelta(days=payments.BALANCE_DAYS)
            or arrival <= (due - timedelta(hours=48)).date()):  # a guest in house or gone: not a booking's terms
        return [], []
    lines = body.splitlines()
    dep = [ln for ln in lines if _SPLIT_DEPOSIT.search(ln) and not _SPLIT_BALANCE.search(ln)]
    bal = [ln for ln in lines if _SPLIT_BALANCE.search(ln)]
    if not dep or not bal:  # no 50/50 split written: nothing to make one line of
        return [], []
    amounts = [_AMOUNT.search(ln) for ln in dep + bal]
    vi = "giờ Việt Nam" in body
    if len(dep) != 1 or len(bal) != 1 or not all(amounts) or (not vi and re.search(r"[а-яё]", dep[0], re.I)):
        raise Refused(f"the deposit deadline ({due:%H:%M %d/%m/%Y}) is not before the balance date "
                      f"({arrival - timedelta(days=payments.BALANCE_DAYS):%d/%m/%Y}): the payment terms must be one "
                      f"line, full payment by the deadline (skills/email-templates.md 1, Short notice), and the 50% "
                      f"lines couldn't be rewritten by themselves. Nothing changed.")
    sep = "." if "." in amounts[0].group(0) else ","
    total = sum(int(re.sub(r"\D", "", m.group(0))) for m in amounts)
    amount = f"{total:,}".replace(",", sep)
    old = dep[0]
    prefix = re.match(r"\s*(?:[-•*–]\s+)?", old).group(0)
    label = re.match(r"([^:\d]{2,40}:)\s", old[len(prefix):])
    kept = len(prefix) + (len(label.group(0)) if label else 0)
    on_time = due.date() < arrival
    if vi:
        when = (f"trước {due:%H:%M} ngày {due:%d/%m/%Y} (giờ Việt Nam, UTC+7), 48 giờ kể từ khi nhận xác nhận này"
                if on_time else f"trước 14:00 ngày {arrival:%d/%m/%Y} (giờ Việt Nam, UTC+7), trước khi nhận phòng")
        line = f"Thanh toán 100% = {amount} VND {when}."
    else:
        when = (f"by {due:%H:%M} on {due:%d/%m/%Y}, Vietnam time (UTC+7), 48 hours after receiving this confirmation"
                if on_time else f"by 14:00 on {arrival:%d/%m/%Y}, Vietnam time (UTC+7), before check-in")
        line = f"Full payment (VND {amount}) {when}."
    changes = [(old, old[:kept] + line, kept)]
    for was, now_ in _RELEASE:
        for ln in lines:
            if was in ln:
                changes.append((was, now_, 0))
                break
    b = bal[0]
    b_kept = len(re.match(r"\s*(?:[-•*–]\s+)?", b).group(0))
    return changes, [(b, b_kept)]


def _apply_full_payment(text, fix):
    changes, drops = fix
    for old, new, _ in changes:
        text = text.replace(old, new)
    for line, _ in drops:
        text = "\n".join(ln for ln in text.split("\n") if ln != line)
    return text


def _money_forms(value):
    """'3347324' → {'3,347,324', '3.347.324', '3347324'}: how an amount may be written in a draft."""
    s = str(value or "").strip()
    if re.fullmatch(r"\d+\.\d{1,2}", s):  # 1859625.0 / 1859625.00
        s = s.split(".")[0]
    digits = re.sub(r"\D", "", s)
    if len(digits) < 5:
        return set()
    n = int(digits)
    return {f"{n:,}", f"{n:,}".replace(",", "."), str(n)}


def check_ota_confirmation(body, row):
    """An OTA booking's confirmation (dev, 2026-11-13: every email gets its reply, the OTA's no-reply notice too;
    email-templates.md 1c). It reaches the guest or the OTA: the booking's number and the sign-off, never HAYA's bank
    block or a deposit (the OTA has the money), and never the net rate or total on the row, which is what the OTA pays
    the hotel, not what the guest paid."""
    numbers = [p for p in re.split(r"[\s/,;()]+", row.get("booking_ref", "")) if sum(c.isdigit() for c in p) >= 6]
    missing = []
    if numbers and not any(n in body for n in numbers):
        missing.append(f"the booking number ({' or '.join(numbers)})")
    if "Reservations Team" not in body:
        missing.append("the sign-off 'Best regards, / Reservations Team / HAYA Hotel Phu Quoc…'")
    if missing:
        raise Refused("the OTA confirmation doesn't follow skills/email-templates.md section 1c: missing "
                      f"{', '.join(missing)}. No draft made.")
    if "1020729617" in body or re.search(r"đặt cọc|deposit", body, re.I):
        raise Refused("an OTA booking's confirmation carries no bank details and no deposit: the OTA has the money "
                      "(email-templates.md 1c). No draft made.")
    net = [f for k in ("total_vnd", "rate_per_night_vnd", "Average rate per night after discount")
           for f in _money_forms(row.get(k)) if f in body]
    if net:
        raise Refused(f"the OTA confirmation shows {', '.join(sorted(set(net)))}: that is the row's net figure, what "
                      f"the OTA pays the hotel, not what the guest paid. No amount in an OTA confirmation "
                      f"(email-templates.md 1c). No draft made.")


def is_ota_row(row):
    """channel_type OTA, or an online site whatever channel_type says: the 05/11 backfill wrote Ohmyhotel, MG, Mytour
    and Dida as "TA" (dev 16/11, Ohmyhotel S26082711285H01: its name-change confirmation was refused for lacking
    the TA bank block and deposit, which an OTA confirmation never has)."""
    return (row.get("channel_type") or "").strip() == "OTA" or payments.ota_company(row.get("company"))


def confirmation_check(row):
    """The text check for this row's confirmation: tour operator, OTA, or agency/guest."""
    if row.get("channel_type") == "Tour operator":
        return lambda body: check_operator_confirmation(body, row.get("booking_ref", ""),
                                                        row.get("ezfolio_group_code", ""))
    if is_ota_row(row):
        return lambda body: check_ota_confirmation(body, row)
    return check_confirmation_text


def read_pdfs(paths):
    """[(name, bytes, 'application/pdf')] for --attach: our own invoice PDFs, never a confirmation Emi made."""
    files = []
    for p in paths or ():
        with open(p, "rb") as f:
            data = f.read()
        if not data.startswith(b"%PDF"):
            raise Refused(f"--attach {p} is not a PDF")
        files.append((os.path.basename(p), data, "application/pdf"))
    return files


def new_recipients(args):
    to, cc = _addresses(args.to), _addresses(args.cc)
    if not to:
        raise Refused("a new email needs --to (or the <to> argument)")
    ours = [a for a in to + cc if is_internal(a)]
    if ours:
        raise Refused(f"{', '.join(ours)} is our own address: a new email from Emi goes to the operator or agency")
    return to, cc


# A confirmation drafted before the build tool's PDF (dev, 2026-11-07, Pegas 11124455: "cứ cho Emi build draft, khi
# nào tool xuất PDF thì attach sau"). What only the build gives is written as one of these placeholders and filled by
# confirmation-attach from the built row; the deposit deadline counts its 48 hours from then.
GROUP_TOKEN, CONF_TOKEN, DEADLINE_TOKEN = "#[GROUP CODE]", "[CONF NO]", "[DEPOSIT DEADLINE]"
TOKENS = (GROUP_TOKEN, CONF_TOKEN, DEADLINE_TOKEN)
BRACKETS = re.compile(r"#?\[[^\]\n]{1,60}\]")


def _built(row):
    return payments.built_at([row]) is not None


def _strip_stop_line(text):
    """The text without a DO NOT SEND first line: the commands put the right one on themselves."""
    lines = text.strip().splitlines()
    if lines and lines[0].strip() in STOP_LINES:
        return "\n".join(lines[1:]).strip()
    return text.strip()


def check_before_pdf(row, body):
    """--before-pdf: the build-only facts as placeholders, nothing else left in [brackets]."""
    stray = [b for b in dict.fromkeys(BRACKETS.findall(body)) if b not in TOKENS and b != DO_NOT_SEND
             and not b.startswith("[CHECK BEFORE SENDING")]
    if stray:
        raise Refused(f"template blanks left in the text: {' | '.join(stray)}. Before the PDF only these stand in for "
                      f"what the build gives: {GROUP_TOKEN} (group code), {CONF_TOKEN} (confirmation number), "
                      f"{DEADLINE_TOKEN} (the deposit time and date: 48 hours from when the PDF is attached). "
                      f"Everything else comes from the row. No draft made.")
    if not (row.get("ezfolio_group_code") or "").strip() and GROUP_TOKEN not in body:
        raise Refused(f"the group code isn't known before the build: write it as {GROUP_TOKEN}. No draft made.")


def draft_confirmation(mail, sheet, st, args, tg=None, out=print):
    """Reply on the sender's thread with the build tool's own PDF attached. Never a PDF Emi made.
    --subject: a new email instead of a reply (Odeon, tour-operators.md); --attach: our proforma invoice too.
    --before-pdf (dev, 2026-11-07): the row isn't built yet, so no PDF: the draft opens with the red line
    DO NOT SEND UNTIL PDF IS ATTACHED, can't be Accepted, and confirmation-attach puts the PDF on it later."""
    r = _row(sheet, args.row)
    ref = r.get("booking_ref", "")
    before = getattr(args, "before_pdf", False)
    if (ref, int(args.row)) in st.confirmation_drafted():
        raise Refused(f"{ref} row {args.row} already has a confirmation draft")
    waiting = st.awaiting_pdf().get((ref, int(args.row)))
    if waiting:
        raise Refused(f"{ref} row {args.row} already has its confirmation drafted before the PDF "
                      f"(#{st.review_by_draft(waiting)}): confirmation-attach {st.review_by_draft(waiting)} puts the "
                      f"PDF on it. No second draft.")
    if before and _built(r):
        raise Refused(f"row {args.row} is built and has its PDF: draft-confirmation without --before-pdf")
    company = operators.operator_name(r.get("company"))
    subject, attach = getattr(args, "subject", ""), getattr(args, "attach", None) or []
    if company == "Odeon":
        odeon = operators.OPERATORS["Odeon"]
        missing = [a for a in odeon["confirm_to"] if a not in _addresses(args.to) + _addresses(args.cc)]
        if not subject or missing:
            raise Refused(f"Odeon's confirmation is a new email to {' and '.join(odeon['confirm_to'])} with both "
                          f"PDFs: --to {','.join(odeon['confirm_to'])} --subject "
                          f"\"{odeon['confirm_subject'].format(ref=operators.voucher_ref(ref))}\". Our proforma: "
                          f"made by Emi on the way (invoice-make), or --attach Invoice_<ref>.pdf made by a person")
    body = _strip_stop_line(read_text(args.body))
    check_no_gaps(body, args.message_id)
    if before:
        check_before_pdf(r, body)
    confirmation_check(r)(body)
    zalo = zalo_lines([r], out=out)
    if company == "Odeon" and not before and not attach:
        made = _auto_invoice(sheet, ref, out=out)  # dev, 2026-11-09: Emi makes the proforma itself
        attach = [made] if made else []
    # Odeon with the EZFOLIO PDF but no invoice could be made: drafted with the PDF, red line until it is on
    no_invoice = company == "Odeon" and not before and not attach
    if before:
        body = f"{DO_NOT_SEND}\n\n{body}"
    elif no_invoice:
        body = f"{NO_INVOICE}\n\n{body}"
    extra = read_pdfs(attach)
    if before:
        files = extra
    else:
        path, name, mime, data = pdf_fetch(sheet, args.row, out=out)
        if mime != "application/pdf":
            raise Refused(f"pdf_link on row {args.row} is {mime}, not a PDF: the confirmation must be the PDF "
                          f"exported from EZFOLIO. No draft made.")
        due =(datetime.now(VN) + timedelta(hours=48)).replace(second=0, microsecond=0)
        full = full_payment_fix(body, r, due)  # dev 27/11: deadline past the balance date → one line
        if full[0]:
            body = _apply_full_payment(body, full)
            out(f"the deposit deadline {due:%H:%M %d/%m/%Y} is not before the balance date: payment terms written as "
                f"one line, '{full[0][0][1].strip()}'; the 50% balance line taken out")
        files = [(name, data, "application/pdf")] + extra
    if subject:
        to, cc = new_recipients(args)
        how = "new"
    else:
        to, cc = reply_recipients(mail, args, "confirmation")
        args.all = reply_all_default(args, to)
        how = "reply"
    older = check_one_open_draft(mail, st, how, "confirmation", ref, to, args.message_id, _replaces(args))
    # kept on the review so a Rewrite is checked the same way
    meta = {"operator": company if r.get("channel_type") == "Tour operator" else "",
            "group": r.get("ezfolio_group_code", "")}
    if is_ota_row(r):  # a Rewrite is checked as an OTA confirmation too (no bank block, no net figure)
        meta["ota_row"] = {k: r.get(k, "") for k in ("channel_type", "booking_ref", "total_vnd", "rate_per_night_vnd",
                                                     "Average rate per night after discount")}
    if before:
        meta.update(awaiting_pdf=True, action=r.get("action", ""))
    elif no_invoice:
        meta.update(awaiting_invoice=True, action=r.get("action", ""))
    invoice = f"emi-work/out/Invoice_{operators.voucher_ref(ref)}.pdf"

    def later(n):
        if before:
            return f"; WITHOUT the EZFOLIO PDF, first line {DO_NOT_SEND}. Once the row is built: confirmation-attach {n}"
        if no_invoice:
            return (f"; WITHOUT our proforma invoice (NO INVOICE line above), first line {NO_INVOICE}. Once that is "
                    f"fixed: confirmation-attach {n} (it runs invoice-make), or --attach {invoice} made by a person")
        return ""
    if telegram_first(tg):
        n = review.propose(mail, st, tg, pending_store(), how=how, source=args.message_id, kind="confirmation",
                           ref=ref, row=int(args.row), text=body, reply_all=args.all, mailbox=config.MAILBOX,
                           to=to, cc=cc, files=files, new_subject=subject or "", zalo=zalo)
        st.data["reviews"][n].update(meta)
        st.record_draft(review.PENDING + n, ref, int(args.row), "confirmation", awaiting_pdf=before)
        out(f"confirmation draft #{n} sent to Telegram for review with {len(files)} PDF(s), not in Outlook until "
            f"Accept: {review.PENDING}{n}" + later(n))
        close_replaced(mail, st, tg, older, n, out=out)
        return {"id": review.PENDING + n}
    strays = [] if how == "new" else untracked_on_thread(mail, st, args.message_id)
    if how == "new":
        d = mail.create_new_draft(to, subject, body, cc=cc)
    else:
        d = mail.reply_draft_with_text(args.message_id, body, reply_all=args.all, to=to, cc=cc)
    st.record_draft(d["id"], ref, int(args.row), "confirmation", awaiting_pdf=before)  # before anything can fail
    for fname, fdata, ctype in files:
        mail.add_attachment(d["id"], fname, fdata, content_type=ctype)
    for x in strays:
        mail.delete_draft(x["id"])
        out(f"an earlier Emi draft on this thread with no record ('{x.get('subject', '')}', made "
            f"{x.get('createdDateTime', '')}) moved to Deleted Items: this confirmation replaces it")
    n = review.opened(mail, st, tg, d["id"], how=how, source=args.message_id, kind="confirmation", ref=ref,
                      row=int(args.row), text=body, reply_all=args.all, to=to, cc=cc, override=bool(to),
                      attachments=[f[0] for f in files], notice=False, zalo=zalo)
    st.data["reviews"][n].update(meta)
    review.notify(tg, n, st.data["reviews"][n])
    out(f"confirmation draft #{n} saved in Drafts with {len(files)} PDF(s) attached: {d['id']}" + _to_line(to, cc)
        + later(n))
    close_replaced(mail, st, tg, older, n, out=out)
    return d


def untracked_on_thread(mail, st, message_id):
    """Emi's drafts on the email's thread that no open review tracks (Happy Vivu, 14/11: the 11:16 confirmation had
    no record, so a second one was drafted at 14:44 and both sat in Drafts). The new confirmation replaces them."""
    try:
        conv = (mail.get_message_text(message_id) or {}).get("conversationId")
        drafts = mail.list_drafts(only_emi=True) if conv else []
    except Exception:
        return []
    tracked = {r.get("draft_id") for r in st.data["reviews"].values() if r.get("status") in (REVIEW_OPEN, "approved")}
    return [d for d in drafts if d.get("conversationId") == conv and d["id"] not in tracked]


def _booking_row(sheet, r):
    """The row draft #n was written on. The build tool inserts rows mid-sheet, so the number may have moved: the
    same booking_ref and action is the same row."""
    rows = [x for x in sheet.rows() if (x.get("booking_ref") or "").strip() == (r.get("ref") or "").strip()]
    same = next((x for x in rows if x["_row"] == int(r.get("row") or 0)), None)
    if same:
        return same
    moved = [x for x in rows if not r.get("action") or x.get("action") == r.get("action")]
    if not moved:
        raise Refused(f"{r.get('ref')}: no row on the sheet any more (was row {r.get('row')})")
    return moved[-1]


def _rebuilt_row(sheet, r, row):
    """Pegas 11162942 (26–27/11): the confirmation was drafted before the PDF on a row of the booking as it was first
    entered; Emi then declined it (CANCEL 2758), Karen took it back and it was booked again (NEW 2766, "Rebooked after
    cancellation row 2758"). The draft's own row is never built, so confirmation-attach said "isn't built yet" for
    ever. The rebuilt booking's built NEW row, when the draft's row is from before the rebook; else None."""
    mine = _parts(r.get("ref"))
    hits = [x for x in sheet.rows() if mine and _parts(x.get("booking_ref")) & mine]
    after = payments.since_rebook(hits)
    if not after or after[0]["_row"] <= row["_row"]:
        return None
    return next((x for x in after if x.get("action") == "NEW" and _built(x)), None)


def hold_refused_attach(st, tg, n, r, row, why, out=print):
    """dev 27/11: confirmation-attach refused on a built booking (Travel Concierge 2825005, We Go Asia): the draft sat
    with DO NOT SEND, the same ATTACH line woke job 2 only every 4 hours, and no hold put it in front of anyone. Now
    the booking is held at once (report_holds lists it every run and job 2 is woken until Karen is asked) and the
    reason goes to the ❓ tab once."""
    ref = r.get("ref", "")
    reason = f"confirmation-attach #{n} refused: {why}"[:500]
    holds = st.data["confirmation_holds"]
    old = holds.get(ref) or {}
    if old.get("reason") == reason and old.get("pdf_link") == row.get("pdf_link", ""):
        return
    holds[ref] = {"pdf_link": row.get("pdf_link", ""), "reason": reason, "processed": row.get("ez_processed_at", "")}
    out(f"HELD {ref}: {reason}. Off confirmations-due until a new PDF lands or confirmation-hold {ref} 0 --clear")
    if tg is None:
        return
    try:
        tg.send(f"⚠️ <b>#{n} {telegram.esc(ref)}</b>: the EZFOLIO PDF could not be put on the confirmation drafted "
                f"before it. {telegram.esc(why)}\nThe draft keeps its DO NOT SEND line; the booking is held until "
                f"this is settled.", topic="question")
    except Exception as e:
        out(f"GAP: Telegram notice for the hold not sent ({str(e).splitlines()[0][:120]})")


def _fills(row, text, now):
    """The placeholders of a before-PDF draft, from the built row."""
    fills = {}
    if GROUP_TOKEN in text:
        code = (row.get("ezfolio_group_code") or "").strip().lstrip("#")
        if not code:
            raise Refused(f"row {row['_row']} is built but has no group code (ezfolio_group_code): {GROUP_TOKEN} "
                          f"can't be filled. Nothing changed.")
        fills[GROUP_TOKEN] = f"#{code}"
    if CONF_TOKEN in text:
        conf = (row.get("confirmation_no") or "").strip()
        if not conf:
            raise Refused(f"row {row['_row']} has no confirmation_no: {CONF_TOKEN} can't be filled. Read it from the "
                          f"PDF (pdf-fetch {row['_row']}) and rewrite the draft with it. Nothing changed.")
        fills[CONF_TOKEN] = conf
    if DEADLINE_TOKEN in text:
        due = (now + timedelta(hours=48)).replace(second=0, microsecond=0)
        vi = "giờ Việt Nam" in text
        fills[DEADLINE_TOKEN] = f"{due:%H:%M} ngày {due:%d/%m/%Y}" if vi else f"{due:%H:%M} on {due:%d/%m/%Y}"
    return fills


def confirmation_attach(mail, sheet, st, args, tg=None, out=print, now=None):
    """Draft #n was written before its PDF (draft-confirmation --before-pdf). The row is built now: the build tool's
    own PDF goes on the same draft, the placeholders take the built row's group code, confirmation number and a
    deposit deadline 48 hours from now, and the red DO NOT SEND line comes off. A person's own edits in Outlook stay."""
    now = now or datetime.now(VN)
    n, r = st.review(_review_n(args.n))
    attach = getattr(args, "attach", None) or []
    if r.get("kind") != "confirmation" or not (r.get("awaiting_pdf") or r.get("awaiting_invoice")):
        raise Refused(f"#{n} is not a confirmation waiting for its PDF or its invoice")
    if r["status"] != REVIEW_OPEN:
        raise Refused(f"#{n} is {r['status']}: nothing to attach to")
    if review.in_outlook(r) and mail.get_draft(r["draft_id"]) is None:
        what = "PDF" if r.get("awaiting_pdf") else "invoice"
        st.close_review(n, "gone", f"left Drafts before its {what} was attached")
        st.drop_awaiting(r.get("ref", ""), int(r.get("row") or 0))
        raise Refused(f"#{n} left Drafts before its {what} was attached: a person sent or deleted it. If it went out, "
                      f"the agency has it without the {what}. "
                      + (f"{r.get('ref')} is back on confirmations-due for a confirmation with the PDF the usual way; "
                         if what == "PDF" else "") + "say so in the report")
    if not r.get("awaiting_pdf"):
        if not attach:
            made = _auto_invoice(sheet, r.get("ref", ""), out=out)
            attach = [made] if made else []
        return _attach_invoice(mail, st, n, r, attach, tg=tg, out=out)
    row = _booking_row(sheet, r)
    if not _built(row):
        rebuilt = _rebuilt_row(sheet, r, row)
        if rebuilt is None:
            raise Refused(f"{r.get('ref')} row {row['_row']} isn't built yet (ez_status "
                          f"{row.get('ez_status') or 'blank'}, pdf_link {'set' if row.get('pdf_link') else 'blank'}): "
                          f"#{n} keeps its DO NOT SEND line")
        st.move_confirmation(r.get("ref", ""), int(r.get("row") or 0), rebuilt["_row"])
        out(f"#{n} was written on row {row['_row']}, before the booking was cancelled and booked again: the rebuilt "
            f"booking's row {rebuilt['_row']} (group #{rebuilt.get('ezfolio_group_code', '')}) is the one confirmed")
        r["row"], row = rebuilt["_row"], rebuilt
    if operators.operator_name(row.get("company")) == "Odeon" and not attach:
        made = _auto_invoice(sheet, r.get("ref", ""), out=out)  # dev, 2026-11-09: Emi makes the proforma itself
        attach = [made] if made else []
    # no invoice could be made: the EZFOLIO PDF doesn't wait for it (dev, 2026-11-09, Odeon 4801957)
    no_invoice = operators.operator_name(row.get("company")) == "Odeon" and not attach
    extra = read_pdfs(attach)
    path, name, mime, data = pdf_fetch(sheet, row["_row"], out=out)
    try:
        if mime != "application/pdf":
            raise Refused(f"pdf_link on row {row['_row']} is {mime}, not a PDF. Nothing changed.")
        fills = _fills(row, r["text"], now)
        due = (now + timedelta(hours=48)).replace(second=0, microsecond=0)
        full = full_payment_fix(r["text"], row, due)  # dev 27/11: deadline past the balance date → one line
        text = _apply_full_payment(r["text"], full)
        for old, new in fills.items():
            text = text.replace(old, new)
        text = _strip_stop_line(text)
        confirmation_check(row)(text)
        if no_invoice:
            text = f"{NO_INVOICE}\n\n{text}"
        files = [(name, data, "application/pdf")] + extra
        if full[0]:
            out(f"#{n}: the deposit deadline {due:%H:%M %d/%m/%Y} is not before the balance date: payment terms "
                f"written as one line, '{full[0][0][1].strip()}'; the 50% balance line taken out")
        if review.in_outlook(r):
            changes, drops = full  # a person's edit of those lines in Outlook: not overwritten blind
            need = [old[kept:] for old, _, kept in changes] + [line[kept:] for line, kept in drops]
            # the payment lines first: the deposit line still holds [DEPOSIT DEADLINE] in Outlook
            outlook = {**{old[kept:]: new[kept:] for old, new, kept in changes}, **fills}
            gone = [line[kept:] for line, kept in drops]
            try:
                if no_invoice:  # the red line stays red, its words change
                    mail.fill_draft(r["draft_id"], {**outlook, DO_NOT_SEND: NO_INVOICE}, drop=gone or None,
                                    require=need)
                else:
                    mail.fill_draft(r["draft_id"], outlook, drop=[DO_NOT_SEND] + gone, require=need)
            except LookupError as e:
                raise Refused(f"#{n}: {e}. Nothing changed.") from None
    except Refused as e:
        hold_refused_attach(st, tg, n, r, row, str(e), out=out)
        raise
    if review.in_outlook(r):
        for fname, fdata, ctype in files:
            mail.add_attachment(r["draft_id"], fname, fdata, content_type=ctype)
    for fname, fdata, ctype in files:
        review.attached(st, r["draft_id"], fname, fdata, ctype, store=pending_store())
    r["history"].append({"at": now_iso(), "status": "pdf attached", "note": name, "old_text": r["text"]})
    r.update(text=text, awaiting_pdf=False, awaiting_invoice=no_invoice,
             group=(row.get("ezfolio_group_code") or "").strip(), version=r["version"] + 1)
    st.pdf_attached(r.get("ref", ""), int(r.get("row") or 0))
    filled = ", ".join(f"{k} → {v}" for k, v in fills.items()) or "no placeholders"
    if no_invoice:
        invoice = f"emi-work/out/Invoice_{operators.voucher_ref(r.get('ref') or '')}.pdf"
        review.notify(tg, n, r, note="đã đính kèm PDF xác nhận; còn chờ invoice proforma (DO NOT SEND UNTIL INVOICE "
                                     "IS ATTACHED)", in_place=True)
        out(f"#{n}: EZFOLIO PDF attached ({name}), {filled}; first line now {NO_INVOICE} (why: the NO INVOICE line "
            f"above). Once that is fixed: confirmation-attach {n} (it runs invoice-make), or --attach {invoice} made "
            f"by a person. Report: chờ invoice {r.get('ref')}")
        return
    review.notify(tg, n, r, note="đã đính kèm PDF xác nhận và bỏ dòng DO NOT SEND", in_place=True)
    out(f"#{n}: {len(files)} PDF(s) attached ({name}), {filled}, DO NOT SEND line removed. Ready for review.")


def _attach_invoice(mail, st, n, r, attach, tg=None, out=print):
    """Draft #n has the EZFOLIO PDF and waits only for our proforma invoice (Odeon): the invoice goes on, the red
    DO NOT SEND UNTIL INVOICE line comes off."""
    if not attach:
        raise Refused(f"#{n} already has its EZFOLIO PDF and the invoice couldn't be made (NO INVOICE line above): fix "
                      f"that and run confirmation-attach {n} again, or --attach Invoice_<ref>.pdf made by a person. "
                      f"Nothing changed.")
    files = read_pdfs(attach)
    if review.in_outlook(r):
        mail.fill_draft(r["draft_id"], {}, drop=NO_INVOICE)
        for fname, fdata, ctype in files:
            mail.add_attachment(r["draft_id"], fname, fdata, content_type=ctype)
    for fname, fdata, ctype in files:
        review.attached(st, r["draft_id"], fname, fdata, ctype, store=pending_store())
    r["history"].append({"at": now_iso(), "status": "invoice attached", "note": files[0][0], "old_text": r["text"]})
    r.update(text=_strip_stop_line(r["text"]), awaiting_invoice=False, version=r["version"] + 1)
    review.notify(tg, n, r, note="đã đính kèm invoice proforma và bỏ dòng DO NOT SEND", in_place=True)
    out(f"#{n}: invoice attached ({', '.join(f[0] for f in files)}), DO NOT SEND line removed. Ready for review.")


def draft_new(mail, st, args, tg=None, out=print):
    """A new email, not a reply: Odeon's on-request decline goes to both Odeon addresses (tour-operators.md)."""
    if args.kind == "confirmation":
        raise Refused("a confirmation goes through draft-confirmation (it checks the EZFOLIO PDF): "
                      "draft-confirmation <message_id> <row> <body> --to … --subject … --attach …")
    check_not_stop_sales(args.kind, args.subject)
    check_reminder(st, args)
    text = read_text(args.body)
    check_no_gaps(text, args.message_id)
    to, cc = new_recipients(args)
    files = read_pdfs(args.attach)
    older = check_one_open_draft(mail, st, "new", args.kind, args.ref, to, args.message_id, _replaces(args))
    auto = args.kind in REMINDERS and args.kind in auto_send_kinds()  # a reminder to a booking never mailed (26/12)
    if telegram_first(tg) and not auto:
        n = review.propose(mail, st, tg, pending_store(), how="new", source=args.message_id, kind=args.kind,
                           ref=args.ref, row=int(args.row or 0), text=text, to=to, cc=cc, files=files,
                           new_subject=args.subject)
        st.record_draft(review.PENDING + n, args.ref or "", int(args.row or 0), args.kind)
        out(f"new email draft #{n} sent to Telegram for review, not in Outlook until Accept: {review.PENDING}{n}"
            + _to_line(to, cc))
        close_replaced(mail, st, tg, older, n, out=out)
        return {"id": review.PENDING + n}
    d = mail.create_new_draft(to, args.subject, text, cc=cc)
    for fname, fdata, ctype in files:
        mail.add_attachment(d["id"], fname, fdata, content_type=ctype)
    _record(st, d, args)
    n = review.opened(mail, st, tg, d["id"], how="new", source=args.message_id, kind=args.kind, ref=args.ref,
                      row=int(args.row or 0), text=text, to=to, cc=cc, attachments=[f[0] for f in files],
                      notice=not auto)
    close_replaced(mail, st, tg, older, n, out=out)
    if auto:
        return auto_send(mail, st, tg, n, d, args, text, out=out)
    out(f"new email draft #{n} saved in Drafts: {d['id']}" + _to_line(to, cc))
    return d


# --- tour operators (skills/tour-operators.md) ---

def _ages(text):
    try:
        return [int(x) for x in re.split(r"[;,\s]+", text.strip()) if x] if text else []
    except ValueError:
        raise Refused(f"--children takes ages separated by ';', e.g. '7;1' — got {text!r}") from None


def _spo(text):
    """The voucher's SPO line as to-price's codes. A night set with no C[...] offer inside, "7 * (Contract Revise
    Rates)", is the plain contract rate: it adds no code (Odeon SGODOAMY4_11_1, 09/11, stopped as an unknown code).
    A line that is only such sets is "none"."""
    if text is None:
        return None
    parts = []
    for part in re.split(r"[,;]", text):
        if not re.search(r"C\[", part):
            part = re.sub(r"\d+\s*\*\s*\(\s*Contract\s+Revise\s+Rates\s*\)", "", part, flags=re.I)
            part = part.strip(" +")
        if part.strip():
            parts.append(part)
    return parts or ["none"]


def to_price(args, out=print):
    try:
        q = op_rates.price(args.operator, op_rates.parse_date(args.arrival), op_rates.parse_date(args.departure),
                           args.room, args.adults, _ages(args.children), rooms=args.rooms, meal=args.meal,
                           booked=op_rates.parse_date(args.booked), spo=_spo(args.spo))
    except op_rates.RateError as e:
        raise Refused(str(e)) from None
    out(op_rates.render(q))
    if not q["inside_release"]:
        out(f"\nAFTER RELEASE: treat it as on request — on-request --arrival {args.arrival} --departure "
            f"{args.departure} --alloc \"{args.room}:{args.rooms}\"")
    return q


def run_on_request(args, data, out=print):
    if not args.alloc:
        raise Refused("--alloc names the rooms asked for, e.g. 'DLX-SV:1'")
    result = run_availability(args, data, out=out)
    alloc = {k.strip(): int(v) for k, v in (part.split(":") for part in args.alloc.split(","))}
    problems = avail.fits(result, alloc)
    verdict, why = operators.on_request(result, problems, quoting.parse_date(args.arrival), _today_vn())
    age = _stale(data)
    if age:  # a suggestion on old figures is no suggestion
        verdict, why = "ASK KAREN", [f"availability sheet {age}"] + why
    hint = {"REJECT": "Emi suggests DECLINE", "ACCEPT": "Emi suggests ACCEPT"}.get(verdict, "Emi has no suggestion")
    # Karen, 20/11 (Pegas 11149632): the advice is read off the Future Availability file, and shows it: which file,
    # the tight nights of the asked type, and what is free every night instead.
    facts = avail.advice(data, result, alloc)
    if facts:
        why = why + [facts]
    if verdict == "REJECT" and problems:
        # Karen, 2026-11-20 (Pegas 11149632, E-635): "Nếu no availability thì tất nhiên phải decline luôn nhé. Không
        # cần phải xin ý kiến chị." No room on a night of the stay -> declined at once, no question to her. A stale
        # sheet never gets here (verdict ASK KAREN above); the 60% occupancy rule is still her call.
        out(f"\nON REQUEST: DECLINE — {'; '.join(why)}")
        out(f"Next: decline now, no question to Karen (Karen 20/11: no availability = decline). No NEW row, no "
            f"received note. CANCEL rows (status Cancelled, what_changed \"{operators.DECLINE_REASON}\", "
            f"internal_notes \"On request, no availability on the Future Availability file: declined (Karen 20/11)\"), "
            f"then the decline draft (email-templates.md section 6): Odeon -> draft-new to "
            f"{','.join(operators.OPERATORS['Odeon']['confirm_to'])} --kind decline; others -> draft-reply "
            f"<message_id> <body> --kind decline --ref <ref> on the operator's email (a received note still in "
            f"Drafts: review-deny it); then done <message_id> \"on request, no availability, declined: CANCEL "
            f"rows …, decline #n\".")
        return "DECLINE"
    out(f"\nON REQUEST: suggest {verdict} — {'; '.join(why)}")
    # dev, 2026-11-10, Pegas 11131133: Karen decides every on-request booking; the rule is only the suggestion.
    out(f"Next: Karen decides (dev 10/11). No row now. ask-karen <message_id> \"<operator> <ref> on "
        f"request, <dates, rooms, pax>: accept? {hint}: {'; '.join(why)}\" --ref <ref>; the received note "
        f"(email-templates.md 6c, dev 15/11): draft-reply <message_id> <body> --kind reply --ref <ref>; then done "
        f"<message_id> \"on request, waiting on Karen E-…, received note #n\".\n"
        f"  Her yes -> NEW rows as for an allotment booking (tour-operators.md step 4), internal_notes \"On request, "
        f"accepted by Karen E-…\", and the confirmation --before-pdf.\n"
        f"  Her no -> CANCEL rows (status Cancelled, what_changed \"{operators.DECLINE_REASON}\"), then the decline "
        f"draft (email-templates.md section 6): Odeon -> draft-new to "
        f"{','.join(operators.OPERATORS['Odeon']['confirm_to'])} --kind decline; others -> draft-reply "
        f"--kind decline on the operator's email.")
    return verdict


def _monday_last_week(today):
    return today - timedelta(days=today.weekday() + 7)


CONFIRMATIONS_FOUND = "confirmations-found.json"


def run_payments_due(mail, sheet, st, out=print, now=None, work_dir=None):
    """The confirmations found are kept in emi-work (CONFIRMATIONS_FOUND) and saved as each one is found: a run cut at
    the shell call's 30 s still leaves them for the next (dev, 2026-11-21: 36 s on the host)."""
    now = now or datetime.now(VN)
    path = os.path.join(work_dir or WORK_DIR, CONFIRMATIONS_FOUND)
    try:
        with open(path, encoding="utf-8") as f:
            known = json.load(f)
    except (OSError, ValueError):
        known = {}

    class Saving(dict):
        def __setitem__(self, key, value):
            super().__setitem__(key, value)
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                json.dump(self, f, ensure_ascii=False, indent=1)
            os.replace(path + ".tmp", path)

    result = payments.due(sheet.rows(), booking_state, _parts, mail, st, config.MAILBOX, now, cache=Saving(known))
    out(payments.render(result, now))
    return result


def _vn_time(text, default_hour=17):
    text = text.strip()
    for fmt in ("%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            when = datetime.strptime(text, fmt)
        except ValueError:
            continue
        if fmt == "%d/%m/%Y":
            when = when.replace(hour=default_hour)
        return when.replace(tzinfo=VN)
    raise Refused(f"'{text}': write DD/MM/YYYY HH:MM, Vietnam time")


WEEKDAYS_VI = ("thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật")


def run_deposit_extension(args, out=print):
    """Agency asks to move its deposit deadline (dev, 2026-11-07): granted at once, no question to Karen."""
    asked = _vn_time(args.asked)
    wanted = _vn_time(args.wanted) if args.wanted else None
    current = _vn_time(args.current) if args.current else None
    deadline, why = payments.extension_deadline(asked, wanted, current)
    out(f"NEW DEPOSIT DEADLINE: {deadline:%H:%M} on {deadline:%d/%m/%Y} ({deadline:%A}), Vietnam time (UTC+7)")
    out(f"  why: {why}")
    if current is not None and deadline == current:
        out("Next: no change to the row; reply with their current deadline (email-templates.md 4e).")
        return deadline
    cod = f"Deposit extended to {deadline:%d/%m/%Y %H:%M} (asked {asked:%d/%m})"
    if args.balance_by:
        cod += f"; balance by {args.balance_by.strip()}"
    out(f"  COD: {cod}")
    out(f"  English: by {deadline:%H:%M} on {deadline:%d/%m/%Y}, Vietnam time (UTC+7)")
    out(f"  Tiếng Việt: trước {deadline:%H:%M} {WEEKDAYS_VI[deadline.weekday()]} ngày {deadline:%d/%m/%Y} "
        f"(giờ Việt Nam, UTC+7)")
    out("Next: COD on the booking's row (sheet-update --ref on an unbuilt NEW row, else a CHANGE row), then the "
        "reply (email-templates.md 4e). payments-due reads the new deadline from COD. Balance deadlines: still Karen.")
    return deadline


def run_build_stuck(sheet, st, out=print):
    """The build tool's stops, with whether Karen has been asked (E-nnn) and answered."""
    items = build_watch.stuck(sheet.rows(), booking_state, datetime.now(VN))
    out(build_watch.render(items))
    alerts = st.data.get("build_alerts", {})
    for i in items:
        if i["kind"] == "full":  # dev 21/11: no room in EZFOLIO = declined at once, no question to Karen
            out(f"  {i['ref']}: {build_watch.decline_steps(i)}")
            continue
        qid = (alerts.get(i["key"]) or {}).get("question")
        if qid:
            q = st.data["questions"].get(qid, {})
            out(f"  {i['ref']}: Karen asked {qid}, " + (f"answered: {q['answer']}" if q.get("answer") is not None
                                                          else "no answer yet"))
        elif i["key"] not in alerts:
            out(f"  {i['ref']}: not sent to Karen yet (the hourly check sends it)")
    return items


def tidy_awaiting(mail, sheet, st, out=print):
    """Confirmations drafted before the PDF: one denied, replaced or gone from Drafts is dropped (job 2 then drafts the
    confirmation the usual way, and a gone one is reported: it may have gone out without the PDF); one whose booking
    was cancelled meanwhile is named for a Deny."""
    rows = None
    for (ref, row), draft_id in st.awaiting_pdf().items():
        n = st.review_by_draft(draft_id)
        r = st.data["reviews"].get(n) if n else None
        gone = r is not None and (r["status"] == "gone" or (r["status"] == REVIEW_OPEN and review.in_outlook(r)
                                                             and mail.get_draft(draft_id) is None))
        if r is None or r["status"] != REVIEW_OPEN or gone:
            if gone and r["status"] == REVIEW_OPEN:
                st.close_review(n, "gone", "left Drafts before its PDF was attached")
            st.drop_awaiting(ref, row)
            if gone:
                out(f"WARNING #{n} {ref}: left Drafts before its PDF was attached (sent or deleted by a person). "
                    f"Back on confirmations-due for a confirmation with the PDF")
            continue
        if r.get("ota_row") and r.get("action") == "NEW":
            out(f"DENY #{n} {ref}: an OTA booking's confirmation drafted before the PDF (13–14/11). OTA bookings get "
                f"no confirmation now, only the intake note on the SynXis notice (Karen, 14/11): review-deny {n} "
                f"\"OTA: intake note instead\"")
            continue
        rows = sheet.rows() if rows is None else rows
        if operators.cancelled(booking_state(rows, ref) or []):
            out(f"DENY #{n} {ref}: confirmation drafted before the PDF, and the booking is cancelled now: "
                f"review-deny {n} \"booking cancelled\"")


def run_confirmations_due(mail, sheet, st, out=print):
    tidy_awaiting(mail, sheet, st, out=out)
    items = payments.needs_confirmation(sheet.rows(), booking_state, _parts, mail, st, config.MAILBOX, _today_vn())
    out(payments.render_confirmations(items))
    for n, r in st.data["reviews"].items():
        # has its EZFOLIO PDF, waits for the proforma a person makes: in the report, never a reason to wake job 2
        if r.get("awaiting_invoice") and r["status"] == REVIEW_OPEN:
            ref = operators.voucher_ref(r.get("ref") or "")
            out(f"INVOICE #{n} {r.get('ref')}: EZFOLIO PDF on, waiting for our proforma invoice. confirmation-attach "
                f"{n} makes it (invoice-make) and puts it on; or --attach emi-work/out/Invoice_{ref}.pdf made by a "
                f"person. Report: chờ invoice {r.get('ref')}")
    report_holds(st, out=out)
    report_orphans(mail, st, out=out)
    return items


def report_orphans(mail, st, out=print, now=None):
    """Emi's drafts in Outlook that no open review tracks (Karen 15/11, Happy Vivu HV 327MPQ1151126: the confirmation
    written before the PDF stayed in Drafts with DO NOT SEND after the full confirmation #975 had gone out on 14/11;
    nothing tracked it, so it was never attached, denied or reported). Listed here; since 18/12 one still opening with
    DO NOT SEND is moved to Deleted Items by the 15-minute check (precheck.drop_stuck_orphans)."""
    try:
        drafts = mail.list_drafts(only_emi=True)
    except Exception as e:
        out(f"GAP: Drafts not readable for the orphan check ({str(e).splitlines()[0][:120]})")
        return []
    tracked = {r.get("draft_id") for r in st.data["reviews"].values() if r.get("status") in (REVIEW_OPEN, "approved")}
    cutoff = (now or datetime.now(timezone.utc)) - timedelta(hours=1)
    orphans = [d for d in drafts if d["id"] not in tracked
               and datetime.fromisoformat(d.get("createdDateTime", "").replace("Z", "+00:00") or cutoff.isoformat())
               < cutoff]
    for d in orphans:
        made = datetime.fromisoformat(d["createdDateTime"].replace("Z", "+00:00")).astimezone(VN)
        out(f"ORPHAN DRAFT '{d.get('subject', '')}' made {made:%d/%m %H:%M}: an Emi draft no review tracks (replaced, "
            f"or its booking was answered by another draft). Report line: \"xoá draft này trong Outlook, đừng gửi\" "
            f"after mail-find shows the booking already has its reply; else say what it still lacks")
    return orphans


def report_holds(st, out=print):
    """Every held confirmation, every run (Karen 15/11, Greentours 0349-IN 1211: held on 12/11 for its cancellation
    terms, reported once, then nobody saw it for three days while the draft sat with DO NOT SEND)."""
    questions = st.data["questions"]
    for ref, h in st.data["confirmation_holds"].items():
        asked = [(q, v) for q, v in questions.items() if v.get("booking_ref") == ref]
        open_ = [q for q, v in asked if v.get("answer") is None and not v.get("closed")]
        answered = [(q, v) for q, v in asked if v.get("answer") is not None]
        if open_:
            state = f"waiting on Karen {', '.join(open_)}"
        elif answered:
            q, v = answered[-1]
            state = (f"Karen answered {q}: {v['answer']}. Act on it: confirmation-hold {ref} 0 --clear, then the "
                     f"confirmation (ATTACH or draft-confirmation)")
        else:
            state = (f"NOT ASKED: ask-karen <the booking email id> \"{ref}: {h.get('reason', '')}\" --ref \"{ref}\" "
                     f"now")
        out(f"HELD {ref}: {h.get('reason', '')} | {state}")


def run_confirmation_hold(sheet, st, args, out=print):
    if args.clear:
        st.data["confirmation_holds"].pop(args.ref, None)
        out(f"{args.ref}: back on confirmations-due")
        return
    if not args.reason:
        raise Refused("say why: confirmation-hold <ref> <row> <reason>")
    row = _row(sheet, args.row)
    st.data["confirmation_holds"][args.ref] = {"pdf_link": row.get("pdf_link", ""), "reason": " ".join(args.reason),
                                               "processed": row.get("ez_processed_at", "")}
    out(f"{args.ref}: held, off confirmations-due until a new PDF lands or --clear")


def run_checkouts(sheet, args, out=print):
    if args.last_week:
        first = _monday_last_week(_today_vn())
        last = first + timedelta(days=6)
    elif args.from_:
        first = quoting.parse_date(args.from_)
        last = quoting.parse_date(args.to) if args.to else first
    else:
        raise Refused("--from DD/MM/YYYY [--to DD/MM/YYYY], or --last-week (Monday to Sunday)")
    hits = operators.checkouts(sheet.rows(), booking_state, args.company, first, last)
    out(operators.render_checkouts(hits, args.company, first, last))
    return hits


# --- Anex weekly reconciliation (dev, 2026-11-21; tools/anex_recon.py) ---

ANEX_SCAN_MAX = 150  # inbox emails with files whose files are read in one run (their text stays in emi-work)


def anex_vat_files(mail, first, work_dir=None, out=print):
    """Every VAT invoice to Anex attached to an inbox email received since `first` (the period's Monday, Vietnam
    time): the invoice is issued at check-out, never before. [{message_id, received, name, subject, text, vat}]."""
    work_dir = work_dir or WORK_DIR
    since = (datetime(first.year, first.month, first.day, tzinfo=VN).astimezone(timezone.utc)
             .strftime("%Y-%m-%dT%H:%M:%SZ"))
    found, read = [], 0
    for m in mail.list_inbox_since(since, with_files=True):
        idx = _read_index(work_dir, m["id"])
        if idx is None:
            if read >= ANEX_SCAN_MAX:
                out(f"GAP: files of {m['id']} ({vn(m.get('receivedDateTime'))}) not read this run")
                continue
            read += 1
            try:
                idx = _index_message(mail, m, work_dir)
            except Exception as e:
                out(f"GAP: files of {m['id']} ({vn(m.get('receivedDateTime'))}, {addr(m.get('from'))}) not read: "
                    f"{str(e).splitlines()[0][:120]}")
                continue
        for f in (idx or {}).get("files", []):
            if not (f.get("name") or "").lower().endswith(".pdf"):
                continue
            vat = anex_recon.parse_vat(f.get("text"))
            if vat:
                found.append({"message_id": m["id"], "received": m.get("receivedDateTime") or "",
                              "from": addr(m.get("from")), "name": f["name"], "subject": m.get("subject", ""),
                              "text": f.get("text") or "", "vat": vat})
    return found


def anex_reports(call, first, last):
    """(departure rows, {folio: Công nợ}) from EZFOLIO's folder for the week (config.ANEX_REPORTS_FOLDER_ID).
    Refused, naming what isn't there, when the folder or a report is missing. A week with no Anex departure has
    an empty Departure sheet and no CAR007C1 (02–08/11)."""
    name = anex_recon.week_folder(first, last)
    folder = next((f for f in drive.children(call, config.ANEX_REPORTS_FOLDER_ID)
                   if f["name"] == name and f.get("mimeType", "").endswith("folder")), None)
    if folder is None:
        raise Refused(f"no folder {name} in the EZFOLIO reports folder")
    files = drive.children(call, folder["id"])
    dep = next((f for f in files if anex_recon.is_departure(f["name"])), None)
    if dep is None:
        raise Refused(f"{name}: no '{anex_recon.DEPARTURE}' sheet")
    departure = anex_recon.parse_departure(drive.export_csv(call, dep["id"]))
    if not departure:
        return [], {}
    debts = next((f for f in files if anex_recon.is_debts(f["name"])), None)
    if debts is None:
        raise Refused(f"{name}: no '{anex_recon.DEBTS}' sheet")
    return departure, anex_recon.parse_debts(drive.export_csv(call, debts["id"]))


def anex_confirmation(call, b):
    """(file name, bytes) of the group's Hợp đồng PDF (EZFOLIO's group confirmation), None when it has none."""
    fid = drive.file_id(b.get("contract"))
    if not fid:
        return None
    name, mime, data = drive.download(call, fid)
    if not data.startswith(b"%PDF"):
        return None
    return name, data


def _anex_ref_on_sheet(rows, group):
    """The Anex number of the intake row carrying this EZFOLIO group code, '' when none."""
    for r in rows:
        if (r.get("ezfolio_group_code") or "").strip().lstrip("#") == group:
            ref = anex_recon.ref_in("ANEX " + (r.get("booking_ref") or ""))
            if ref:
                return ref
    return ""


def _anex_vat_bytes(mail, f):
    for a in mail.list_attachments(f["message_id"]):
        if a.get("name") == f["name"] and "data" in a:
            return a["data"]
    raise Refused(f"VAT file {f['name']} is no longer on email {f['message_id']}")


def draft_anex_recon(mail, st, tg, key, subject, text, files, out=print):
    """A new email to Anex accounting with every file; a person presses Send (not on the auto-send list)."""
    to, cc = list(anex_recon.TO), list(anex_recon.CC)
    if telegram_first(tg):
        n = review.propose(mail, st, tg, pending_store(), how="new", source="", kind=anex_recon.KIND, ref=key,
                           text=text, to=to, cc=cc, files=files, new_subject=subject)
        st.record_draft(review.PENDING + n, key, 0, anex_recon.KIND)
        out(f"Anex reconciliation draft #{n} sent to Telegram for review: {review.PENDING}{n}")
        return n
    d = mail.create_new_draft(to, subject, text, cc=cc)
    try:
        for fname, fdata, ctype in files:
            mail.add_attachment(d["id"], fname, fdata, content_type=ctype)
    except Exception:  # an email without its files must not sit in Drafts; the next run writes it again
        mail.delete_draft(d["id"])
        raise
    st.record_draft(d["id"], key, 0, anex_recon.KIND)
    st.checkpoint()
    n = review.opened(mail, st, tg, d["id"], how="new", source="", kind=anex_recon.KIND, ref=key, text=text,
                      to=to, cc=cc, attachments=[f[0] for f in files])
    out(f"Anex reconciliation draft #{n} saved in Drafts: {d['id']}" + _to_line(to, cc))
    return n


def _anex_tell(tg, text, out):
    if tg is None:
        return
    try:
        tg.send(text, topic="report")
    except Exception as e:  # the line is in the job's output anyway
        out(f"Telegram: {type(e).__name__}")


def run_anex_recon(mail, sheet, st, tg, today=None, preview=False, work_dir=None, out=print, call=None, redo=False):
    """Monday 15:30 only (schedule.md job 7). Last week's reconciliation, and any earlier week still waiting:
    everything there → the draft, once; the week's EZFOLIO reports, a VAT invoice, a confirmation PDF or an Anex
    number missing → a Telegram line, no draft. Bookings, folios and amounts: EZFOLIO's reports (tools/anex_recon.py).
    redo: last week's email made again although it was drafted (anex-recon --week D --redo, dev 21/11: #1571 went out
    with a sheet drawn from scratch); the old draft, still in Drafts, goes to Deleted Items."""
    today = today or _today_vn()
    call = call or sheet.call
    done = st.data.setdefault("anex_recon", {})
    first, last = anex_recon.period(today)
    weeks = {first.isoformat()} | {k for k, v in done.items() if v.get("status") == "waiting"}
    sheet_rows = None
    results = {}
    older = []
    redo_key = anex_recon.period(today)[0].isoformat() if redo else None
    if redo_key and done.get(redo_key, {}).get("status") == "drafted":
        n_old = str(done[redo_key].get("n") or "")
        r_old = st.data["reviews"].get(n_old)
        if r_old and r_old.get("status") in (REVIEW_OPEN, "approved") and still_in_drafts(mail, st, n_old, r_old):
            older = [n_old]
        else:
            out(f"NOTE: #{n_old} is no longer in Drafts (sent or deleted): the new draft is a second email")
        done[redo_key]["status"] = "redo"
    for key in sorted(weeks):
        first = datetime.strptime(key, "%Y-%m-%d").date()
        last = first + timedelta(days=6)
        span = f"{first:%d/%m} – {last:%d/%m/%Y}"
        stamp = datetime.now(VN).strftime("%d/%m/%Y %H:%M")
        if done.get(key, {}).get("status") == "drafted":
            out(f"ANEX RECON {span}: already drafted as #{done[key].get('n')}, nothing to do")
            results[key] = "drafted"
            continue
        try:
            departure, debts = anex_reports(call, first, last)
        except Exception as e:  # not made yet, not shared, layout changed: a line for the team, the week waits
            why = str(e).splitlines()[0][:200] if str(e) else type(e).__name__
            out(f"ANEX RECON {span}: REPORTS NOT READ — {why}")
            if not preview:
                _anex_tell(tg, anex_recon.report_missing(first, last, telegram.esc(why)), out)
                done[key] = {"status": "waiting", "at": stamp, "missing": [f"reports: {why}"]}
            results[key] = "missing" if preview else "waiting"
            continue
        bookings, left = anex_recon.bookings_from_reports(departure, debts, ROOM_NAMES_VI)
        for g in left:
            out(f"  not billed to Anex (no Công nợ on any folio), left out: group {g['group']} {g['name']}")
        confirmations = {}
        for b in bookings:
            try:
                c = anex_confirmation(call, b)
            except Exception as e:
                out(f"GAP: group {b['group']} Hợp đồng PDF not downloaded: {str(e).splitlines()[0][:120]}")
                c = None
            if c:
                confirmations[b["group"]] = c
                anex_recon.apply_contract(b, anex_recon.contract_info(attachments.search_text(c[0], c[1])))
            if not b["ref"]:
                if sheet_rows is None:
                    try:
                        sheet_rows = sheet.rows()
                    except Exception as e:
                        out(f"GAP: intake sheet not read: {str(e).splitlines()[0][:120]}")
                        sheet_rows = []
                b["ref"] = _anex_ref_on_sheet(sheet_rows, b["group"])
        # "Palma chuyển qua": an Anex booking of Palma's moved to HAYA. HAYA reconciles it like any other (dev, 21/11:
        # "haya"; the 26/10 email had left 8 such groups out). Named in the output only.
        moved = [b for b in bookings if b.get("palma")]
        for b in moved:
            out(f"  PALMA MOVE, included (HAYA reconciles it): group {b['group']} ANEX {b['ref'] or '?'}")
        files = anex_vat_files(mail, first, work_dir=work_dir, out=out) if bookings else []
        vats = anex_recon.match_vats(bookings, files)
        out(f"ANEX RECON {span}: {len(bookings)} booking(s) billed to Anex, {sum(b['total'] for b in bookings):,} VND")
        for b in bookings:
            v = vats.get(b["group"])
            out(f"- group {b['group']} | ANEX {b['ref'] or '?'} | folio {', '.join(x['folio'] for x in b['lines'])} | "
                f"{b['guests'] or 'TBA'} | {b['arrival']:%d/%m} – {b['departure']:%d/%m/%Y} | {b['rooms_text']} | "
                f"{b['total']:,} VND | VAT "
                + (f"{anex_recon.invoice_label(v['vat'])} ({v['name']}, {vn(v['received'])})" if v else "MISSING")
                + f" | Hợp đồng {'OK' if b['group'] in confirmations else 'MISSING'}")
            if v and v["vat"]["total"] and v["vat"]["total"] != b["total"]:
                out(f"  CHECK: VAT total {v['vat']['total']:,} ≠ Công nợ {b['total']:,}")
        gaps = anex_recon.missing(bookings, vats, confirmations)
        if preview:
            results[key] = "missing" if gaps else "ready"
            continue
        if gaps:
            out(f"ANEX RECON {span}: WAITING — " + "; ".join(f"group {b['group']} {', '.join(w)}" for b, w in gaps))
            _anex_tell(tg, anex_recon.reminder(first, last, gaps, esc=telegram.esc), out)
            done[key] = {"status": "waiting", "at": stamp,
                         "missing": [f"{b['group']}: {', '.join(w)}" for b, w in gaps]}
            results[key] = "waiting"
            continue
        attached = [(anex_recon.file_name(first, last),
                     anex_recon.build_xlsx(first, last, bookings, vats, today), anex_recon.XLSX)]
        for b in bookings:
            attached.append((vats[b["group"]]["name"], _anex_vat_bytes(mail, vats[b["group"]]), "application/pdf"))
            attached.append((f"Confirm_Reservation_HAYA_{b['ref']}_{b['group']}.pdf", confirmations[b["group"]][1],
                             "application/pdf"))
        text = anex_recon.body(first, last, bookings, vats)
        check_no_gaps(text)
        n = draft_anex_recon(mail, st, tg, key, anex_recon.subject(first, last), text, attached, out=out)
        if key == redo_key and older:
            close_replaced(mail, st, tg, older, n, out=out)
        done[key] = {"status": "drafted", "n": n, "at": stamp, "groups": [b["group"] for b in bookings],
                     "palma_moves": [b["group"] for b in moved]}
        results[key] = "drafted"
    return results


def run_invoice_data(sheet, ref, out=print):
    state = booking_state(sheet.rows(), ref)
    if not state:
        raise Refused(f"no rows for booking_ref {ref!r} on the sheet")
    if operators.cancelled(state):
        raise Refused(f"{ref} is cancelled on the sheet: no invoice")
    try:
        d = operators.invoice_data(state)
    except KeyError as e:
        raise Refused(str(e).strip("'\"")) from None
    out(operators.render_invoice(d))
    return d


def _invoice_state(sheet, ref):
    state = booking_state(sheet.rows(), ref)
    if not state:
        raise Refused(f"no rows for booking_ref {ref!r} on the sheet")
    if operators.cancelled(state):
        raise Refused(f"{ref} is cancelled on the sheet: no invoice")
    if operators.operator_name(state[0].get("company")) != "Odeon":
        raise Refused(f"{ref} is {state[0].get('company')!r}: invoice-make is Odeon's proforma only")
    try:
        return operators.invoice_data(state)
    except KeyError as e:
        raise Refused(str(e).strip("'\"")) from None


def run_invoice_make(sheet, ref, check=False, book=None, out=print):
    """Odeon's proforma (dev's Odeon step 5): a copy of the workbook's latest invoice tab, the booking's cells
    written in, exported as emi-work/out/Invoice_<ref>.pdf. --check prints the cells and writes nothing."""
    d = _invoice_state(sheet, ref)
    try:
        if check:
            out(invoices.render_check(d, invoices.today_vn()))
            return None
        book = book or config.invoice_book()
        if book is None:
            raise Refused("EMI_ODEON_INVOICE_BOOK is not set in .env: no invoice workbook to write to")
        return invoices.make(book, d, invoices.today_vn(), os.path.join(WORK_DIR, "out"), out=out)
    except invoices.InvoiceError as e:
        raise Refused(str(e)) from None


def _auto_invoice(sheet, ref, out=print):
    """Odeon's proforma made on the way, for a confirmation: its path, or None with the reason printed (the draft
    then waits with DO NOT SEND UNTIL INVOICE IS ATTACHED)."""
    if config.invoice_book() is None:
        out(f"NO INVOICE {ref}: EMI_ODEON_INVOICE_BOOK is not set, the invoice isn't made by Emi")
        return None
    try:
        return run_invoice_make(sheet, ref, out=out)
    except (Refused, httpjson.HttpError) as e:
        out(f"NO INVOICE {ref}: {e}")
        return None


def run_review(mail, st, tg, args, out=print):
    """review-list / -info / -accept / -deny / -rewrite / -notify. State is saved even when one refuses,
    so a draft found gone from Outlook stays marked gone."""
    try:
        if args.cmd == "review-list":
            review.listing(mail, st, everything=args.all, out=out)
            return
        if args.cmd == "review-awaiting":
            review.awaiting(st, out=out)
            return
        n = _review_n(args.n)
        if args.cmd == "review-info":
            review.info(mail, st, n, out=out)
        elif args.cmd == "review-ask":
            review.ask(mail, st, tg, n, out=out)
        elif args.cmd == "review-accept":
            review.accept(mail, st, tg, n, by=args.by, out=out)
        elif args.cmd == "review-deny":
            review.deny(mail, st, tg, n, reason=args.reason, by=args.by, out=out)
        elif args.cmd == "review-rewrite":
            _, r = st.review(n)
            text = read_text(args.body)
            check_no_gaps(text, r.get("source") or "<message_id>")
            check = None
            if r["kind"] == "confirmation" and r.get("ota_row"):
                check = lambda body: check_ota_confirmation(body, r["ota_row"])  # noqa: E731
            elif r["kind"] == "confirmation":
                check = (check_confirmation_text if not r.get("operator") else
                         lambda body: check_operator_confirmation(body, r.get("ref", ""), r.get("group", "")))
            review.rewrite(mail, st, tg, n, text, feedback=args.feedback, check=check, out=out)
        elif args.cmd == "review-notify":  # put the notice and its buttons back (Telegram down, buttons gone)
            n, r = st.review(n)
            if tg is None:
                raise Refused("Telegram is not set up: EMI_TELEGRAM_CHAT_ID and the bot token")
            if r["status"] != "pending":
                raise Refused(f"#{n} is already {r['status']}: no buttons to put back")
            out(f"notice for #{n} sent, buttons on" if review.notify(tg, n, r, in_place=True)
                else f"not sent: {r.get('tg_error', '?')}")
    except (review.ReviewError, KeyError, PermissionError) as e:
        raise Refused(str(e).strip("'\"")) from None
    finally:
        st.save()


# --- questions to Karen: a fact Emi doesn't have, so the email waits instead of getting a draft with a gap ---

# Dev, 2026-11-13: on 10/11 the three SynXis notices of Trip.com 1653718335673330 (JAMIL HUSSAIN, 13–15/11) went to
# Karen as E-377/378/379 "không nêu quốc tịch; cần xác nhận quốc tịch trước khi ghi row", were marked done with no row,
# nobody answered, and the booking reached the sheet only on 12/11 when Karen saw it. A missing nationality is never a
# question: the booking's, else the passport's; neither → blank, and 'THIẾU: Country' in transfer (column AJ). Not
# guessed from the name (dev, 13/11).
MISSING_NATIONALITY = re.compile(
    r"(?:không\s+(?:nêu|ghi|có)|thiếu|chưa\s+(?:có|rõ|biết)|absent|missing|not\s+(?:given|stated|shown)|unknown|no)"
    r"\W+(?:\w+\W+){0,3}?(?:quốc\s+tịch|nationality)"
    r"|(?:quốc\s+tịch|nationality)\W+(?:\w+\W+){0,3}?(?:absent|missing|not\s+(?:given|stated|shown)|unknown|"
    r"không\s+(?:nêu|ghi|có|rõ)|thiếu|chưa\s+(?:có|rõ))", re.I)
NATIONALITY_NOT_A_QUESTION = (
    "a missing nationality is never a question for Karen and never holds a row back (dev, 13/11): the booking's "
    "nationality, else the passport; neither → leave nationality blank and write 'THIẾU: Country' as the last line of "
    "transfer (column AJ), nothing in missing_info, no guess from the name (booking-intake.md, Nationality). Write the "
    "row now with sheet-append. Not asked.")

# Dev, 2026-11-18 (the ❓ Hỏi đáp tab, E-580…E-583 written in Vietnamese): "Mấy cái hỏi đáp này - cho Emi viết bằng
# tiếng Anh nhé". The question is written in English; names, quoted email text and booking refs stay as they are.
# Vietnamese = Vietnamese grammar words, not accents: a Vietnamese name (Trần Văn Minh) or company in an English
# question is fine; "Chị xác nhận giúp … là khoản gì" is not.
VI_WORDS = re.compile(
    r"(?<!\w)(?:không|được|của|và|là|này|chị|giúp|xác|nhận|đã|chưa|với|thì|để|trả|lời|hỏi|nào|bao|nhiêu|đề|xuất|"
    r"có|cho|hay|gì|những|các|một|nếu|khi|sau|trước|vào|theo|đến|phải|cần|em|ạ|nhé)(?!\w)", re.I)


def is_english(question):
    return len(VI_WORDS.findall(question or "")) < 3


def question_text(qid, ref, question, note=""):
    """The ❓ Hỏi đáp notice for one question (dev 18/11: in English)."""
    return (f"❓ <b>{qid} — question for Karen</b>" + (f" · {review.esc(ref)}" if ref else "")
            + (f" <i>({review.esc(note)})</i>" if note else "")
            + f"\n{review.esc(question)}\n\nReply: <code>{qid} &lt;your answer&gt;</code>. "
            f"The draft carries a CHECK BEFORE SENDING line; Emi updates it once you answer.")


def check_english_question(question):
    vi = VI_WORDS.findall(question)
    if len(vi) >= 3:
        raise Refused("write the question to Karen in English (dev, 18/11). Guest and company names and refs stay "
                      "as they are; what the sender wrote is told in English, not quoted; plain and short. "
                      f"Vietnamese words seen: {' '.join(vi[:8])}. Not asked.")


# Dev, 2026-11-27 (EZFOLIO group 31347's PDF): "phần term sẽ đổi thành free trong 7 ngày thay vì 3 ngày như trước,
# thế nên các câu hỏi về phí hủy sẽ ko cần hỏi lại". The PDF's 3 days against the template's 7 (Greentours 0349-IN
# 1211, E-460), or exactly 7 days on the TA table, is no question: HAYA's terms are free 7 days or more before arrival,
# the email keeps the template's line, cancel-fee gives the charge.
CANCEL_TERMS = re.compile(r"cancel|hủy|huỷ", re.I)
TERMS_WORDS = re.compile(r"\bterms?\b|polic(?:y|ies)|\bfee\b|charge|điều\s+khoản|chính\s+sách|\bphí\b|"
                         r"(?:cancel\w*|hủy|huỷ)\W+(?:\w+\W+){0,3}?\d+\s*(?:days?|ngày)", re.I)
# What makes it HAYA's terms question rather than one booking's fee: the PDF or template set against HAYA's TA terms
# (7 days). Not: a direct guest's or an operator's fee, an OTA's own terms (Agoda 724017135, E-517: Agoda 1 day vs
# the PDF's 3), a refund on a cancelled booking (365 Travel, E-678: "cancelled without charge, EZFOLIO needs_review").
TERMS_SOURCE = re.compile(r"\bPDF\b|template|which\s+line|exactly\s+7", re.I)
TERMS_SEVEN = re.compile(r"\b0?7\s*-?\s*(?:days?|ngày)\b|\bTA\s+terms\b|template|which\s+line|exactly\s+7", re.I)
TERMS_SETTLED = ("cancellation terms settled (dev, 27/11): free of charge 7 days or more before arrival, the "
                 "template's line; the PDF's 3 days no longer counts")


def is_cancel_terms_question(text):
    text = text or ""
    return all(p.search(text) for p in (CANCEL_TERMS, TERMS_WORDS, TERMS_SOURCE, TERMS_SEVEN))


NO_ROOM = re.compile(r"\bno\s+availability\b|\bnone\s+left\b|\bno\s+rooms?\s+(?:left|free|available)\b", re.I)


def ask_karen(st, tg, message_id, question, ref="", out=print, also=False, again=""):
    question = " ".join(question.split())
    if not question:
        raise Refused("the question is empty")
    if GAP.search(question):
        raise Refused("write the question in words, not as a '[...: hotel to confirm]' gap")
    if MISSING_NATIONALITY.search(question):
        raise Refused(NATIONALITY_NOT_A_QUESTION)
    check_english_question(question)
    if is_cancel_terms_question(question):
        raise Refused("CANCELLATION TERMS ARE NOT A QUESTION (dev, 27/11: \"các câu hỏi về phí hủy sẽ ko cần hỏi lại\"): "
                      "HAYA's terms are free of charge 7 days or more before arrival. The confirmation keeps the "
                      "template's cancellation line whatever the EZFOLIO PDF prints; a TA cancellation's charge is "
                      "cancel-fee's. Not asked.")
    if operators._ON_REQUEST.search(question) and NO_ROOM.search(question):
        raise Refused("NO AVAILABILITY IS A DECLINE, NOT A QUESTION (Karen, 20/11: \"Nếu no availability thì tất nhiên "
                      "phải decline luôn nhé. Không cần phải xin ý kiến chị\"): CANCEL rows + the decline draft now, "
                      "as on-request prints. Not asked.")
    # dev 17/11: Karen's answers are kept (karen-answers.md); one she already gave is used, not asked for again
    seen = karen_memory.similar(st, question, ref)
    same = [x for x in seen if x[0] >= karen_memory.SAME]
    if same and not again.strip():
        raise Refused("KAREN ALREADY ANSWERED this: " + " | ".join(karen_memory.line(qid, q) for _, qid, q in same[:3])
                      + ". Use her answer (a rule for every later case also goes to MEMORY.md) and don't ask again. "
                      "Only if this case is really different: ask-karen … --again \"<what is different>\"")
    for _, qid, q in seen[:3]:
        out(f"KAREN ANSWERED A SIMILAR ONE: {karen_memory.line(qid, q)}")
    if again.strip():
        question += f" (Asked again, differs from {', '.join(q for _, q, _ in same[:3])}: {' '.join(again.split())})"
    for qid, q in st.open_questions().items():
        if q.get("message_id") == message_id and q["ask"] == question:
            out(f"{qid} already asked for this email, still open: {question}")
            return qid
    # 14/11, Happy Vivu HV 327MPQ1151126: the payment-deadline question went to Karen six times in three hours
    # (E-513 … E-530), each run wording it anew. One open question per email or booking unless it is another fact.
    same = [(k, q) for k, q in st.open_questions().items()
            if (message_id and q.get("message_id") == message_id) or (ref and q.get("booking_ref") == ref)]
    if same and not also:
        qid, q = same[0]
        out(f"{qid} is already open for this {'email' if q.get('message_id') == message_id else 'booking'}, not "
            f"asked again: {q['ask']}. Wait for her answer (questions). Only a different fact → ask-karen … --also")
        return qid
    qid = st.ask(ref, question, message_id)
    sent = tg.send(question_text(qid, ref, question), topic="question") if tg is not None else None
    if sent:
        st.data["questions"][qid]["tg_message_id"] = sent  # so a later reword edits this message in place
    out(f"{qid} asked" + (" on Telegram" if sent else " (Telegram off: put it in the scan report)")
        + f"; the draft for this email carries '[CHECK BEFORE SENDING: …]' until karen-answer {qid}")
    return qid


def reword_question(st, tg, qid, question, out=print):
    """Dev, 2026-11-18: "để Emi rewrite lại các câu cũ đi, hiện tại vẫn là tiếng việt". An open question asked in
    Vietnamese gets its English wording: the state's 'ask' is replaced (the old one kept in 'ask_vi'), and the
    Telegram notice is edited in place when its id is known, else posted again in the ❓ Hỏi đáp tab under the same
    E-number. Same fact, same booking: no new question, no new E-number."""
    qid = qid.strip().upper()
    question = " ".join(question.split())
    q = st.data["questions"].get(qid)
    if q is None:
        raise Refused(f"no question {qid}")
    if q["answer"] is not None or q.get("closed"):
        raise Refused(f"{qid} is already {'answered' if q['answer'] is not None else 'closed'}: nothing to reword")
    if not question:
        raise Refused("the question is empty")
    if GAP.search(question):
        raise Refused("write the question in words, not as a '[...: hotel to confirm]' gap")
    check_english_question(question)
    if question == q["ask"]:
        out(f"{qid} already reads that way")
        return qid
    q.setdefault("ask_vi", q["ask"])
    q["ask"] = question
    q["reworded_at"] = now_iso()
    st.checkpoint()
    if tg is None:
        out(f"{qid} reworded in the state; Telegram off, notice not changed")
        return qid
    ref = q.get("booking_ref") or ""
    if q.get("tg_message_id"):
        try:
            tg.edit(q["tg_message_id"], question_text(qid, ref, question))
            out(f"{qid} reworded, Telegram notice edited in place")
            return qid
        except httpjson.HttpError as e:
            out(f"{qid}: old notice not editable ({e.body[:120]}), posting it again")
    sent = tg.send(question_text(qid, ref, question, note="in English, replaces the earlier message"),
                   topic="question")
    if sent:
        q["tg_message_id"] = sent
    st.checkpoint()
    out(f"{qid} reworded" + (", posted again in the question tab" if sent else "; Telegram didn't take it"))
    return qid


# --- the group's tabs (dev, 2026-11-17: "chia nhóm tele ra làm theo các tab, tab email tới, tab draft, tab hỏi đáp") ---

def tg_topics(tg, create=False, assign="", out=print, save_env=None):
    """Show which tab each kind of notice goes to; --set records tabs made by hand, --create makes the missing ones
    (each gets a first message saying what goes there). Ids are written to .env as EMI_TELEGRAM_TOPICS."""
    if save_env is None:
        from .setenv import set_keys
        save_env = lambda line: set_keys([(telegram.TOPICS_ENV, line)])  # noqa: E731
    if tg is None:
        raise Refused("Telegram is not set up: EMI_TELEGRAM_CHAT_ID and the bot token")
    changed = False
    for part in (assign or "").split(","):
        if not part.strip():
            continue
        k, _, v = part.partition("=")
        k, v = k.strip().lower(), v.strip()
        if k not in telegram.TOPICS or not v.isdigit():
            raise Refused(f"--set {part.strip()}: use <kind>=<number>, kind one of {', '.join(telegram.TOPICS)}")
        tg.topics[k] = int(v)
        changed = True
    try:
        chat = tg.chat_info() or {}
        out(f"group: {chat.get('title', '?')} (id {tg.chat_id}, {chat.get('type', '?')}, "
            f"Topics {'on' if chat.get('is_forum') else 'OFF'})")
    except httpjson.HttpError as e:
        chat = {}
        out(f"group: id {tg.chat_id} not readable: {e.body[:200]}")
    if create and chat and not chat.get("is_forum") and any(k not in tg.topics for k in telegram.TOPICS):
        raise Refused(f"'{chat.get('title', tg.chat_id)}' (id {tg.chat_id}) has Topics off for Telegram: turn on "
                      f"Topics in this group's settings, then run tg-topics --create again")
    for kind, (name, about) in telegram.TOPICS.items():
        if kind in tg.topics or not create:
            continue
        try:
            tid = tg.create_topic(name)
        except httpjson.HttpError as e:
            if changed:
                save_env(telegram.topics_line(tg.topics))
            raise Refused(f"Telegram refused to make the tab '{name}': {e.body[:200]}. The group needs Topics turned "
                          f"on (group settings › Topics) and the bot needs admin rights with 'Manage topics'.") from None
        if not tid:
            raise Refused(f"Telegram gave no id for the tab '{name}'")
        tg.topics[kind] = int(tid)
        changed = True
        try:
            tg.send(f"<b>{telegram.esc(name)}</b>\n{telegram.esc(about)}", topic=kind)
        except Exception:
            pass  # the tab is there either way
    if changed:
        save_env(telegram.topics_line(tg.topics))
        out(f"saved in .env: {telegram.TOPICS_ENV}={telegram.topics_line(tg.topics)}")
    for kind, (name, about) in telegram.TOPICS.items():
        where = f"tab {tg.topics[kind]}" if kind in tg.topics else "no tab: goes to General"
        out(f"{kind:8} {name} — {where}. {about}")
    if not create and len(tg.topics) < len(telegram.TOPICS):
        out("tabs missing: tg-topics --create makes them (bot must be admin with 'Manage topics')")


def karen_answer(st, qid, answer, out=print):
    qid = qid.strip().upper()
    if not answer.strip():
        raise Refused("the answer is empty")
    if qid not in st.data["questions"]:
        raise Refused(f"no question {qid}; open ones: {', '.join(st.open_questions()) or 'none'}")
    st.answer(f"{qid} {answer.strip()}")
    q = st.data["questions"][qid]
    try:
        kept = karen_memory.write(st)
        out(f"kept for next time: {kept} (ask-karen reads it before asking). If her answer is a rule for every later "
            f"case, not only this booking, write it to MEMORY.md now and say '📝 remembered: …'")
    except OSError as e:
        out(f"KAREN ANSWERS FILE NOT WRITTEN ({e}): the answer is still in the state")
    waiting = [k for k, v in st.open_questions().items() if q.get("message_id") and v.get("message_id") == q["message_id"]]
    out(f"{qid} answered: {answer.strip()}")
    out(f"question was: {q['ask']}")
    if waiting:
        out(f"the same email still waits on {', '.join(waiting)}: keep the CHECK line")
    elif q.get("message_id"):
        out(f"every question for email {q['message_id']} is answered: rewrite its draft without the CHECK line "
            f"(review-rewrite <n>, or a new draft if none was made yet: show it, then "
            f"draft-reply / draft-forward). A lasting hotel fact also goes to MEMORY.md and the scan report.")
    return qid


def karen_answers(st, text="", out=print):
    """Karen's past answers (dev 17/11): every one, or those like TEXT; karen-answers.md is rewritten from the state."""
    p = karen_memory.write(st)
    rows = ([(s, k, q) for s, k, q in karen_memory.similar(st, text, least=0.2)] if text.strip() else
            [(1, k, q) for k, q in sorted(karen_memory.answered(st).items(),
                                          key=lambda kv: kv[1].get("answered_at") or "", reverse=True)])
    out(f"KAREN ANSWERS: {len(rows)}" + (f" like '{text}'" if text.strip() else "") + f" (file {p})")
    for _, qid, q in rows:
        out("- " + karen_memory.line(qid, q))


# --- old questions that no longer wait on Karen (dev, 2026-11-18: "cho Emi rà và đóng mấy câu cũ đi"; 442 were open,
# asked 30/10–18/11, most of them settled another way and never closed) ---

SWEEP_MIN_DAYS = 2  # a question younger than this is still live, whatever the signs say
BUILD_STOP = re.compile(r"Hệ thống nhập EZFOLIO dừng|EZFOLIO build tool stopped|EZFOLIO intake stopped", re.I)


def _qnum(qid):
    return int(re.sub(r"\D", "", qid) or 0)


def _held_on(st, ref):
    mine = _parts(ref)
    return next((h for h in st.data["confirmation_holds"] if mine and _parts(h) & mine), None)


def _why_settled(qid, q, rows, st, today):
    """The reason this open question no longer waits on Karen, or None. Signs only from the sheet and Emi's state."""
    ref, mid = q.get("booking_ref") or "", q.get("message_id") or ""
    state = booking_state(rows, ref) if ref and _parts(ref) else []
    if state:
        if all((r.get("action") or "").upper() == "CANCEL" for r in state) and _cancel_done(state, rows):
            return f"booking cancelled (row {state[0].get('_row', '?')}, done in EZFOLIO)"
        deps = [d for d in (schema._date(r.get("departure"), "%d/%m/%Y") for r in state) if d]
        if deps and max(deps).date() < today:
            return f"stay over (departure {max(deps):%d/%m/%Y})"
        if BUILD_STOP.search(q["ask"]) and all(r.get("ez_status") in payments.BUILT_STATUSES
                                               and (r.get("pdf_link") or "").strip() for r in state):
            return "built in EZFOLIO since the stop"
    later = [(k, v) for k, v in st.data["questions"].items() if _qnum(k) > _qnum(qid)
             and ((mid and v.get("message_id") == mid) or (ref and _parts(ref) & _parts(v.get("booking_ref"))))]
    for k, v in later:
        if v.get("answer") is not None:
            return f"Karen answered {k} on the same {'email' if mid and v.get('message_id') == mid else 'booking'}"
    if later:
        return f"asked again later as {later[-1][0]}"
    revs = [(n, r) for n, r in st.data["reviews"].items() if mid and r.get("source") == mid]
    if revs and all(r["status"] != REVIEW_OPEN for _, r in revs):
        if _price_waits_on_build(q, state):
            return None
        n, r = revs[-1]
        return f"its email's draft #{n} is {r['status']} (a person dealt with it)"
    return None


CANCEL_DONE = payments.BUILT_STATUSES + ("no_change",)
PRICE_QUESTION = re.compile(r"\b(?:rates?|prices?|totals?|amounts?|giá|tổng)\b", re.I)


def _cancel_done(state, rows):
    """A cancellation the build tool has carried out, or another CANCEL row of the booking it did (`covered`). Not:
    a CANCEL still waiting or stopped (365 Travel, row 2622 needs_review: E-676/E-678 would have closed on the very
    row they ask about; SynXis 92777EE002243 row 1082, run with no result: E-627/E-646), and never Emi's own
    "no room" CANCEL on an OTA booking (dev 25/11: only the OTA's cancellation email cancels it)."""
    if any(build_watch.is_ota(r) and OWN_DECLINE.search(" ".join(str(r.get(k) or "") for k in (
            "what_changed", "Cancellation Reason", "internal_notes"))) for r in state):
        return False
    done = all((r.get("ez_status") or "").strip() in CANCEL_DONE for r in state)
    return done or build_watch.covered(state, rows) is not None


def _price_waits_on_build(q, state):
    """A price question on a booking not built yet: the draft being gone settles nothing (Turtle Adventure
    TA-08Jan2027-GGT06, E-645: 2,000,000 or 2,400,000 with the Indian +20%, row 2521 waiting to be built)."""
    live = [r for r in state if (r.get("action") or "").upper() != "CANCEL"]
    unbuilt = any(not ((r.get("ez_status") or "").strip() in payments.BUILT_STATUSES and (r.get("pdf_link") or "").strip())
                  for r in live)
    return bool(live) and unbuilt and bool(PRICE_QUESTION.search(q.get("ask") or ""))


def sweep_questions(sheet, st, apply=False, out=print, today=None, now=None):
    """Every open question at least SWEEP_MIN_DAYS old: CLOSE with the reason, or KEEP. --apply closes them.
    A booking with a held confirmation is always kept (its hold waits on the answer)."""
    today = today or _today_vn()
    rows = sheet.rows()
    cutoff = (now or datetime.now(timezone.utc)) - timedelta(days=SWEEP_MIN_DAYS)
    close, keep, young = [], [], 0
    # dev 27/11: a confirmation held on the cancellation terms (PDF's 3 days against the template's 7) goes back on
    # confirmations-due; confirmation-attach no longer compares them
    terms_holds = [ref for ref, h in st.data["confirmation_holds"].items()
                   if is_cancel_terms_question(h.get("reason"))]
    for ref in terms_holds:
        if apply:
            st.data["confirmation_holds"].pop(ref, None)
        out(f"CLEAR HOLD {ref}: {TERMS_SETTLED}" + ("" if apply else " (--apply clears it)"))
    for qid, q in sorted(st.open_questions().items(), key=lambda kv: _qnum(kv[0])):
        asked = datetime.fromisoformat((q.get("asked_at") or now_iso()).replace("Z", "+00:00"))
        held = _held_on(st, q.get("booking_ref") or "")
        if held in terms_holds:
            held = None
        if is_cancel_terms_question(q.get("ask")):  # settled whatever its age
            close.append((qid, q, TERMS_SETTLED))
            continue
        if asked > cutoff:
            young += 1
            continue
        why = None if held else _why_settled(qid, q, rows, st, today)
        (close if why else keep).append((qid, q, why or (f"confirmation held on {held}" if held else "")))
    out(f"QUESTIONS SWEEP: {len(close)} to close, {len(keep)} kept, {young} younger than {SWEEP_MIN_DAYS} days left "
        f"alone" + ("" if apply else " (nothing changed: --apply closes them)"))
    for qid, q, why in close:
        if apply:
            st.close_question(qid, why)
        out(f"CLOSE {qid} {vn(q['asked_at'])} · {q.get('booking_ref') or '-'}: {why}")
    for qid, q, why in keep:
        out(f"KEEP {qid} {vn(q['asked_at'])} · {q.get('booking_ref') or '-'}" + (f" ({why})" if why else "")
            + f": {q['ask'][:160]}")
    if keep:
        out("Each KEEP: look (show / mail-find / sheet-find). Settled → question-close <E-nnn> \"<what settled it>\"; "
            "still needs Karen → leave it open.")
    return close, keep


def question_close(st, qid, reason, out=print):
    qid = qid.strip().upper()
    q = st.data["questions"].get(qid)
    if q is None:
        raise Refused(f"no question {qid}")
    if q["answer"] is not None or q.get("closed"):
        raise Refused(f"{qid} is already {'answered' if q['answer'] is not None else 'closed'}")
    if not reason.strip():
        raise Refused("say what settled it")
    held = _held_on(st, q.get("booking_ref") or "")
    # dev 18/11 "gom mấy câu trùng lại": a duplicate on a held booking may go as long as another question on the
    # same booking stays open for the hold to wait on
    mine = _parts(q.get("booking_ref") or "")
    others = [k for k, v in st.open_questions().items() if k != qid and mine & _parts(v.get("booking_ref"))]
    if held and not others:
        raise Refused(f"{qid}: the confirmation of {held} is held on it; settle the hold (confirmation-hold "
                      f"{held} 0 --clear) or record Karen's answer with karen-answer")
    st.close_question(qid, " ".join(reason.split()))
    out(f"{qid} closed: {' '.join(reason.split())}")


def questions(st, everything=False, out=print, not_english=False):
    qs = st.data["questions"] if everything else st.open_questions()
    if not_english:  # dev 18/11: the open ones still in Vietnamese, for ask-karen-reword
        qs = {k: v for k, v in st.open_questions().items() if not is_english(v["ask"])}
        out(f"OPEN QUESTIONS NOT IN ENGLISH: {len(qs)}" + (". Each: ask-karen-reword <E-nnn> \"<the same question in "
            "English>\" (same fact, names and refs as they are; nothing added, nothing dropped)" if qs else ""))
    if not qs:
        out("no questions to Karen" + ("" if everything else " open"))
    for qid, q in qs.items():
        tag = "answered" if q["answer"] is not None else "closed" if q.get("closed") else "open"
        line = f"{qid} [{tag}] {vn(q['asked_at'])}"
        line += f" · {q['booking_ref']}" if q.get("booking_ref") else ""
        line += f" · email {q['message_id']}" if q.get("message_id") else ""
        out(line)
        out(f"  Q: {q['ask']}")
        if q["answer"] is not None:
            out(f"  A: {q['answer']} ({vn(q['answered_at'])})")
        elif q.get("closed"):
            out(f"  closed: {q['closed']['reason']} ({vn(q['closed']['at'])})")


def status(st, out=print):
    d = st.data
    out(f"last_scan: {d['last_scan']} ({vn(d['last_scan'])} Vietnam time)" if d["last_scan"] else "last_scan: never")
    out(f"processed emails remembered: {len(d['processed'])}")
    if os.environ.get("EMI_TEST_ONLY_FROM"):
        out(f"TEST MODE: inbox-new only reads mail from {os.environ['EMI_TEST_ONLY_FROM']}")
    out(f"drafts recorded: {len(d['drafts'])}, confirmations: {len(d['confirmations'])}, reminders: {len(d['reminders'])}")
    out(f"open questions to Karen: {len(st.open_questions())}")
    waiting = [n for n, r in d["reviews"].items() if r["status"] == "pending"]
    out(f"drafts waiting for review: {len(waiting)}" + (f" (#{', #'.join(waiting)})" if waiting else ""))
    out("telegram notices: " + ("on" if os.environ.get("EMI_TELEGRAM_CHAT_ID") else "off (EMI_TELEGRAM_CHAT_ID not set)"))
    out("draft mode: " + ("telegram (Outlook only on Accept)" if os.environ.get("EMI_DRAFT_MODE", "").lower() == "telegram"
                          else "outlook (saved in Drafts at once)"))
    out("payment slips: " + (f"SENT to {ACCOUNTING} (needs Karen's Mail.Send sign-in)" if send_slips()
                             else "drafts, a person sends"))
    out("pegas extranet: " + ("Emi presses Confirm after the confirmation is sent" if os.environ.get("EMI_PEGAS_CONFIRM") == "1"
                              else "a person presses Confirm (EMI_PEGAS_CONFIRM not 1)"))
    auto = sorted(auto_send_kinds())
    out("auto-send: " + (f"{', '.join(auto)} SENT by Emi (needs Karen's Mail.Send sign-in)" if auto
                         else "off (EMI_AUTO_SEND not set), every draft but the slips waits for a person"))


def run_pegas_booking(mail, st, booking_id, client=None, out=print):
    """Dev, 2026-11-20: the booking page read for intake when Pegas's robot mail is only a link (tools/pegasys.py)."""
    from . import pegasys
    bid = re.sub(r"\D", "", booking_id)
    hit = pegasys.find_link(mail, st, bid)
    if not hit:
        raise Refused(f"no Pegasys link for booking {bid} in the mailbox (robot mails from {pegasys.ROBOT})")
    for line in pegasys.render_details(bid, (client or pegasys.from_env()).details(*hit)):
        out(line)
    out("END pegas-booking")


def run_pegas_confirm(mail, sheet, st, args, tg=None, out=print):
    """Dev, 2026-11-20: Emi presses Confirm on provider.pegasys.pegast.com once HAYA's confirmation has gone to Pegas
    (tools/pegasys.py). Without EMI_PEGAS_CONFIRM=1 it only lists, as with --dry-run."""
    from . import pegasys
    items, lines = pegasys.due(mail, sheet.rows(), booking_state, st, config.MAILBOX, datetime.now(VN), days=args.days)
    for line in lines:
        out(line)
    dry = args.dry_run or not pegasys.enabled()
    if not items:
        out("PEGAS: nothing to confirm on Pegasys")
    else:
        if not pegasys.enabled():
            out("PEGAS: EMI_PEGAS_CONFIRM is not 1, nothing is pressed")
        try:
            client = pegasys.from_env()
        except pegasys.PegasysError as e:
            out(f"PEGAS: {e}; nothing read on Pegasys")
            client = None
        if client:
            pegasys.run(items, client, st, field=pegasys.conf_field(), dry_run=dry,
                        tg=None if dry else (tg or config.telegram()), out=out)
    if getattr(args, "site", False):
        _pegas_site_status(mail, st, args.days, {i["booking_id"] for i in items}, out)
    out("END pegas-confirm")


def _pegas_site_status(mail, st, days, pressed, out):
    """--site (dev, 2026-11-26): what Pegasys itself says for every booking left alone, so a New one waiting on
    something Emi can't see is named. Read only."""
    from . import pegasys
    try:
        client = pegasys.from_env()
    except pegasys.PegasysError as e:
        out(f"PEGAS SITE: {e}")
        return
    for bid, n in sorted(pegasys.notices(mail, st, datetime.now(VN), days).items()):
        if bid in pressed:
            continue
        try:
            b = client.booking(bid, n["guid"])
            flag = "  <-- NOT CONFIRMED ON PEGASYS" if b["status"] in pegasys.CONFIRMABLE else ""
            out(f"PEGAS SITE {bid}: {b['status']}, Confirmation # '{b['confirmation_number']}'{flag}")
        except (pegasys.PegasysError, OSError) as e:
            out(f"PEGAS SITE {bid}: not read ({e})")


def _recipient_args(s):
    s.add_argument("--to", default="", help="comma-separated: reply to these instead of the email's sender, e.g. "
                                            "the real sender of a mail our staff forwarded in (quoted From: line)")
    s.add_argument("--cc", default="", help="comma-separated, with --to; e.g. the colleague who forwarded it")


def parser():
    p = argparse.ArgumentParser(prog="python -m tools.emi", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("inbox-new")
    sub.add_parser("job1-start", help="job 1's first step: precheck + auto-replies closed by code + inbox-new; "
                                      "first line quiet or work (dev 26/11)")
    s = sub.add_parser("show"); s.add_argument("message_id")
    s = sub.add_parser("mail-find"); s.add_argument("text")
    s.add_argument("--days", type=int, default=ATTACHMENT_LOOKBACK_DAYS,
                   help="how far back the inbox's attached files are searched (0 = subject/body/sender only)")
    s = sub.add_parser("ota-note", help="the reply to an OTA or SynXis notice: a note on its thread naming its rows")
    s.add_argument("message_id"); s.add_argument("--ref", required=True, help="the booking_ref written on the rows")
    s.add_argument("--replaces", default="")
    s = sub.add_parser("day-check", help="every email of the day against Emi's record and the sheet (read only)")
    s.add_argument("--hours", type=int, default=25)
    s = sub.add_parser("ota-drafts", help="13/11-rule drafts on OTA notices; --fix denies them and writes the notes")
    s.add_argument("--fix", action="store_true")
    s = sub.add_parser("ota-audit", help="OTA notices of the last N days against the intake sheet (read only)")
    s.add_argument("--days", type=int, default=7)
    s = sub.add_parser("reply-audit", help="every inbox email since a day: sent, drafted, deleted or NO REPLY (read only)")
    s.add_argument("--since", default="13/11/2026", help="DD/MM/YYYY, Vietnam time, from 00:00")
    s = sub.add_parser("sent-dump", help="HAYA's sent mail of the last N days to a text file (read-only)")
    s.add_argument("--days", type=int, default=14)
    s.add_argument("--out", default=os.path.join(WORK_DIR, "sent-dump.txt"))
    s = sub.add_parser("done"); s.add_argument("message_id"); s.add_argument("outcome", nargs="+")
    s = sub.add_parser("mark-scanned"); s.add_argument("scan_started")
    sub.add_parser("sheet-schema")
    sub.add_parser("sheet-access", help="which sheet Emi writes to and whether it may")
    s = sub.add_parser("sheet-template"); s.add_argument("action"); s.add_argument("file")
    s = sub.add_parser("sheet-check"); s.add_argument("file")
    s = sub.add_parser("sheet-find"); s.add_argument("text")
    s = sub.add_parser("zalo-notes", help="what Sunny already told this agency/guest on Zalo (sold out, quotes)")
    s.add_argument("--agency", default=""); s.add_argument("--guest", default="")
    s.add_argument("--arrival", default="", help="DD/MM/YYYY"); s.add_argument("--departure", default="", help="DD/MM/YYYY")
    s.add_argument("--text", default="", help="any words instead (agency, guest, Zalo group)")
    sub.add_parser("direct-ref", help="next booking_ref for a direct guest: HAYA-D + number")
    s = sub.add_parser("sheet-rows", help="rows FIRST..LAST as they are on the sheet (read-only)")
    s.add_argument("first", type=int); s.add_argument("last", type=int, nargs="?")
    s = sub.add_parser("sheet-audit", help="check rows already on the sheet with the sheet-check rules")
    s.add_argument("--from-row", type=int, default=3)
    sub.add_parser("change-replay", help="every CHANGE on the live sheet through today's CHANGE checks (read-only)")
    s = sub.add_parser("sheet-append"); s.add_argument("file")
    s = sub.add_parser("forward-slip", help="a payment slip to accounting: sent at once with EMI_SEND_SLIPS=1")
    s.add_argument("message_id")
    s.add_argument("body", help="UTF-8 text file with the note (email-templates.md 4c)")
    s.add_argument("--ref", default="")
    s.add_argument("--row", default="")
    s.set_defaults(kind="forward")
    s = sub.add_parser("sheet-update"); s.add_argument("row", type=int); s.add_argument("file")
    s.add_argument("--ref", required=True, help="the booking_ref of the row: refused if the row now holds another booking")
    for name in ("draft-reply", "draft-forward"):
        s = sub.add_parser(name)
        s.add_argument("message_id")
        if name == "draft-forward":
            s.add_argument("to", help="comma-separated addresses")
        s.add_argument("body", help="UTF-8 text file with the message")
        if name == "draft-reply":
            s.add_argument("--all", action="store_true", help="reply all (the default now; kept for old calls)")
            s.add_argument("--sender-only", action="store_true", help="reply to the sender alone, not reply all")
            _recipient_args(s)
            s.add_argument("--internal", action="store_true",
                           help="the reply really is for our own colleague (haya@, palmahotel.vn); kind reply only")
            s.add_argument("--subject-suffix", default="", help="added to the end of the subject, e.g. a reminder's "
                                                                "'- PAYMENT REMINDER #30742'")
            s.add_argument("--attach", action="append", default=[],
                           help="--kind invoice: another PDF beside our proforma, e.g. the EZFOLIO confirmation")
            s.add_argument("--repeat", action="store_true",
                           help="payments-due's REPEAT line: the next reminder for a deadline already reminded")
        s.add_argument("--kind", default="reply" if name == "draft-reply" else "forward",
                       help="reply, forward, confirmation, cancellation, deposit_reminder, balance_reminder, "
                            "inquiry, request, pickup (airport pick-up answer, after 'pickup <ref>'), booking_status (a guest "
                            "asking whether HAYA has their booking, when it is on the sheet), thanks (a plain "
                            "thank-you / receipt / acknowledgement to an email that needs nothing else, auto-sent), invoice (a tour operator asking for our "
                            "proforma: Emi makes it with invoice-make and attaches it, --ref); draft-forward: cancel_notice (a "
                            "travel company's or direct guest's cancellation after a deposit, to accounting, --ref, "
                            "email-templates.md 4f)")
        s.add_argument("--ref", default="")
        s.add_argument("--row", default="")
        s.add_argument("--replaces", default="", help="older open draft(s) this one replaces, e.g. 12 or 12,14: moved to Deleted Items once this one is made")
    s = sub.add_parser("draft-attach"); s.add_argument("draft_id"); s.add_argument("file")
    s = sub.add_parser("draft-link", help="the Outlook link of open draft #n (read only)"); s.add_argument("n")
    sub.add_parser("payments-due", help="every booking that owes money: reminders to draft now, overdue, unsent, never confirmed")
    s = sub.add_parser("deposit-extension", help="agency asks to move its deposit deadline: the new deadline and COD")
    s.add_argument("--asked", required=True, help="when the request email came, DD/MM/YYYY HH:MM Vietnam time")
    s.add_argument("--wanted", help="the time they asked for, if they named one (date only = 17:00)")
    s.add_argument("--current", help="their current deposit deadline, DD/MM/YYYY HH:MM")
    s.add_argument("--balance-by", help="the balance date already in COD, DD/MM/YYYY")
    sub.add_parser("confirmations-due", help="bookings built since 30/10 with no confirmation from sales@")
    s = sub.add_parser("pegas-booking", help="a Pegas booking as its page on the provider site shows it (read only)")
    s.add_argument("booking_id")
    s = sub.add_parser("pegas-confirm", help="press Confirm on the Pegas provider site for bookings whose "
                                             "confirmation has gone to Pegas (EMI_PEGAS_CONFIRM=1)")
    s.add_argument("--dry-run", action="store_true", help="read the site and list, press nothing")
    s.add_argument("--days", type=int, default=30, help="robot notices this many days back")
    s.add_argument("--site", action="store_true", help="also read Pegasys's status of every booking left alone")
    sub.add_parser("build-stuck", help="bookings the build tool stopped on (needs_review / error) or hasn't picked "
                                       "up after 4 h, with its reason; Karen gets them from the hourly check")
    s = sub.add_parser("confirmation-hold", help="leave a booking out of confirmations-due: its PDF doesn't match, or "
                                                 "it waits on an invoice. A new PDF on the row brings it back")
    s.add_argument("ref"); s.add_argument("row", type=int); s.add_argument("reason", nargs="*")
    s.add_argument("--clear", action="store_true", help="bring it back now, e.g. the invoice is ready")
    s = sub.add_parser("quote", help="price a stay and suggest rooms from the TA or direct-guest table")
    s.add_argument("--arrival", required=True, help="DD/MM/YYYY")
    s.add_argument("--departure", required=True, help="DD/MM/YYYY")
    s.add_argument("--adults", type=int, required=True)
    s.add_argument("--children", default="", help="ages separated by ';', e.g. '13;5;2'")
    s.add_argument("--rooms", type=int, help="number of rooms the sender asked for")
    s.add_argument("--room-type", help="room code the sender named, e.g. DLX-SV")
    s.add_argument("--alloc", help="price exactly this allocation, e.g. 'STD:3,TPL:1'")
    s.add_argument("--twin", action="store_true", help="two separate beds wanted")
    s.add_argument("--indian", action="store_true", help="Indian guests: +20%% on room rate")
    s.add_argument("--channel", default="TA", choices=["TA", "Tour operator", "OTA", "Direct"])
    s = sub.add_parser("availability", help="rooms free per room type for a stay (Future Availability sheet)")
    s.add_argument("--arrival", required=True, help="DD/MM/YYYY")
    s.add_argument("--departure", required=True, help="DD/MM/YYYY")
    s.add_argument("--alloc", help="check this allocation fits, e.g. 'STD:3,TPL:1'")
    s = sub.add_parser("pickup", help="airport pick-up: free (whole booking above USD 250) or paid")
    s.add_argument("booking_ref")
    s.add_argument("--ota-rooms", type=int, help="rooms the OTA's own message or voucher says the booking has")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--paid-vnd", type=int, help="what the guest paid, VND, from the booking email or voucher")
    g.add_argument("--paid-usd", type=float, help="what the guest paid in USD, as the guest or the voucher states it")
    s = sub.add_parser("upgrade", help="sea-view upgrade: free rooms on the availability sheet and the surcharge")
    s.add_argument("--arrival", required=True, help="DD/MM/YYYY")
    s.add_argument("--departure", required=True, help="DD/MM/YYYY")
    s.add_argument("--booked", required=True, help="the booked room code, e.g. STD")
    s.add_argument("--adults", type=int, required=True)
    s.add_argument("--rooms", type=int, default=1)
    s.add_argument("--children", help="ages separated by ';'")
    s.add_argument("--indian", action="store_true", help="Indian guests on the TA table: +20%% on room rate")
    s.add_argument("--channel", default="TA", choices=["TA", "Tour operator", "OTA", "Direct"])
    s = sub.add_parser("stop-sales-history", help="what the partners were told was stopped, from the charts in Sent "
                                                  "Items (job 5 keeps it up to date)")
    s.add_argument("--rebuild", action="store_true", help="read every chart sent since 20/11 again")
    s.add_argument("--check", default="", help='"MG|QPL|02/01/2027|04/01/2027|25/11/2026 23:49": would this booking '
                                                "be a leak")
    s = sub.add_parser("stop-sales", help="Long's stop-sale chart to the partners, only when the closed nights changed")
    s.add_argument("--preview", action="store_true", help="read Long's chart and print the changes: no email, nothing "
                                                         "remembered")
    s = sub.add_parser("cancel-fee", help="TA cancellation charge for a booking on the sheet")
    s.add_argument("booking_ref")
    s.add_argument("--cancelled-at", help="'DD/MM/YYYY HH:MM' Vietnam time the cancellation email arrived (default now)")
    s.add_argument("--no-show", action="store_true")
    s = sub.add_parser("pdf-fetch"); s.add_argument("row", type=int)
    s = sub.add_parser("forget-confirmation"); s.add_argument("ref"); s.add_argument("row", type=int)
    s = sub.add_parser("confirmation-attach", help="the PDF has landed: onto confirmation draft #n written before it")
    s.add_argument("n"); s.add_argument("--attach", action="append", default=[], help="another PDF, e.g. our invoice")
    s = sub.add_parser("draft-confirmation")
    s.add_argument("message_id"); s.add_argument("row", type=int); s.add_argument("body")
    s.add_argument("--all", action="store_true", help="reply all (the default now; kept for old calls)")
    s.add_argument("--sender-only", action="store_true", help="reply to the sender alone, not reply all")
    _recipient_args(s)
    s.add_argument("--subject", default="", help="a new email with this subject instead of a reply (Odeon)")
    s.add_argument("--before-pdf", action="store_true", help="the row isn't built yet: draft now without the PDF, "
                   "first line DO NOT SEND UNTIL PDF IS ATTACHED; confirmation-attach adds it")
    s.add_argument("--attach", action="append", default=[], help="another PDF to attach, e.g. our proforma invoice")
    s.add_argument("--replaces", default="", help="older open draft(s) this one replaces, e.g. 12 or 12,14: moved to Deleted Items once this one is made")
    s = sub.add_parser("draft-new", help="a new email, not a reply (Odeon decline)")
    s.add_argument("message_id", help="the email this is about")
    s.add_argument("to", help="comma-separated addresses")
    s.add_argument("subject"); s.add_argument("body", help="UTF-8 text file with the message")
    s.add_argument("--cc", default="")
    s.add_argument("--kind", default="reply", help="decline, reply, forward …")
    s.add_argument("--ref", default=""); s.add_argument("--row", default="")
    s.add_argument("--attach", action="append", default=[], help="a PDF to attach")
    s.add_argument("--replaces", default="", help="older open draft(s) this one replaces, e.g. 12 or 12,14: moved to Deleted Items once this one is made")
    s.add_argument("--repeat", action="store_true", help="payments-due's REPEAT line: the next reminder for a deadline already reminded")
    s = sub.add_parser("to-info", help="a tour operator's steps and what differs for it")
    s.add_argument("operator")
    s = sub.add_parser("to-price", help="price a tour operator booking from its own contract")
    s.add_argument("--operator", required=True, choices=sorted(op_rates.FILES) + sorted(op_rates.NO_CONTRACT))
    s.add_argument("--arrival", required=True, help="DD/MM/YYYY")
    s.add_argument("--departure", required=True, help="DD/MM/YYYY")
    s.add_argument("--room", required=True, help="room code, e.g. DLX-SV")
    s.add_argument("--rooms", type=int, default=1)
    s.add_argument("--adults", type=int, required=True, help="per room")
    s.add_argument("--children", default="", help="ages per room separated by ';', e.g. '7;1'")
    s.add_argument("--meal", default="BB", help="BB, HB or FB")
    s.add_argument("--booked", required=True, help="DD/MM/YYYY the operator made the booking (voucher date)")
    s.add_argument("--spo", help="Odeon: the voucher's SPO code(s), e.g. 'EB,FS001', 'SCO', or 'none'")
    s = sub.add_parser("on-request", help="tour operator on-request booking: reject or ask Karen")
    s.add_argument("--arrival", required=True, help="DD/MM/YYYY")
    s.add_argument("--departure", required=True, help="DD/MM/YYYY")
    s.add_argument("--alloc", required=True, help="rooms asked for, e.g. 'DLX-SV:1,STD:2'")
    s = sub.add_parser("checkouts", help="an operator's bookings checking out in a date range (not cancelled)")
    s.add_argument("--company", required=True, help="as in the sheet's company column, e.g. Anex")
    s.add_argument("--from", dest="from_", help="DD/MM/YYYY")
    s.add_argument("--to", help="DD/MM/YYYY, default = --from")
    s.add_argument("--last-week", action="store_true", help="last Monday to Sunday")
    s = sub.add_parser("anex-recon", help="job 7, Monday 15:30: last week's Anex reconciliation email (xlsx + VAT + "
                                          "confirmations), or a Telegram line for what is missing")
    s.add_argument("--preview", action="store_true", help="print the week and what is missing: no draft, no "
                                                         "Telegram, nothing remembered")
    s.add_argument("--week", help="a date DD/MM/YYYY inside the week to reconcile (default: last week)")
    s.add_argument("--redo", action="store_true", help="make that week's email again although it was drafted; the "
                                                      "old draft, if still in Drafts, goes to Deleted Items")
    s = sub.add_parser("invoice-data", help="proforma invoice figures for a tour operator booking")
    s.add_argument("booking_ref")
    s = sub.add_parser("invoice-make", help="Odeon proforma: a new tab in the invoice workbook, saved as a PDF")
    s.add_argument("booking_ref")
    s.add_argument("--check", action="store_true", help="print the cells it would write; nothing written")
    s = sub.add_parser("ask-karen", help="a fact for the reply is uncertain: ask Karen; the draft has a CHECK line")
    s.add_argument("message_id"); s.add_argument("question", nargs="+"); s.add_argument("--ref", default="")
    s.add_argument("--also", action="store_true", help="a different fact on an email or booking already waiting on Karen")
    s.add_argument("--again", default="", help="Karen answered a question like this before, but this case differs: say how")
    s = sub.add_parser("karen-answers", help="Karen's past answers: all, or those like TEXT (also rewrites karen-answers.md)")
    s.add_argument("text", nargs="*")
    s = sub.add_parser("tg-topics", help="the Telegram group's tabs (email, draft, question, report): show, make, set")
    s.add_argument("--create", action="store_true", help="make the missing tabs in the group and save their ids in .env")
    s.add_argument("--set", default="", help="ids of tabs made by hand, e.g. email=12,draft=34 (saved in .env)")
    s = sub.add_parser("karen-answer", help="record Karen's answer to E-001; then write the waiting draft")
    s.add_argument("qid"); s.add_argument("answer", nargs="+")
    s = sub.add_parser("questions", help="questions to Karen still open")
    s.add_argument("--all", action="store_true", help="also the answered ones")
    s.add_argument("--not-english", action="store_true", help="only the open ones still in Vietnamese (dev 18/11)")
    s = sub.add_parser("questions-sweep", help="open questions 2+ days old: which no longer wait on Karen (dev 18/11)")
    s.add_argument("--apply", action="store_true", help="close the CLOSE ones; without it nothing changes")
    s = sub.add_parser("question-close", help="an open question settled without Karen's answer: close it, say why")
    s.add_argument("qid"); s.add_argument("reason", nargs="+")
    s = sub.add_parser("ask-karen-reword", help="an open question asked in Vietnamese: its English wording, same E-number")
    s.add_argument("qid"); s.add_argument("question", nargs="+")
    sub.add_parser("status")
    s = sub.add_parser("review-list", help="drafts waiting for a person's accept / deny / rewrite")
    s.add_argument("--all", action="store_true", help="also the ones already decided")
    sub.add_parser("review-awaiting", help="which draft the reviewer's next message is feedback for")
    for name in ("review-info", "review-ask", "review-accept", "review-deny", "review-rewrite", "review-notify"):
        s = sub.add_parser(name); s.add_argument("n", help="draft number, e.g. 12 or #12")
        if name == "review-deny":
            s.add_argument("--reason", default="")
        if name == "review-rewrite":
            s.add_argument("body", help="UTF-8 text file with the whole new text")
            s.add_argument("--feedback", default="", help="the reviewer's words, as given")
        if name in ("review-accept", "review-deny"):
            s.add_argument("--by", default="", help="who decided, e.g. the Telegram name")
    s = sub.add_parser("sim-reset", help="fresh copy of a test scenario + remove its old TEST rows")
    s.add_argument("scenario")
    s = sub.add_parser("sim-check", help="grade the sheet and drafts after a simulated run")
    s.add_argument("scenario")
    return p


# These only read, and some take half a minute: they don't wait for the state lock or hold it up.
READ_ONLY = ("show", "draft-link", "mail-find", "inbox-new", "status", "ota-audit", "day-check", "sheet-find", "zalo-notes", "change-replay", "quote", "availability", "payments-due",
             "confirmations-due", "build-stuck", "deposit-extension", "pegas-booking")  # pickup keeps its outcome (19/11): not read-only


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.cmd not in READ_ONLY:
            hold_lock(config.state_path())
        st = config.state()
        st.live = args.cmd not in READ_ONLY  # checkpoint() saves mid-command, under the lock held above
        c = args.cmd
        if c == "inbox-new":
            inbox_new(config.mail(), st, tg=config.telegram())
        elif c == "job1-start":
            job1_start(config.mail(), st, tg=config.telegram())
        elif c == "show":
            show(config.mail(), args.message_id)
        elif c == "mail-find":
            mail_find(config.mail(), args.text, days=args.days)
        elif c == "sent-dump":
            sent_dump(config.mail(), args.days, args.out)
        elif c == "done":
            check_vouchers_handled(args.message_id, " ".join(args.outcome), _rows_for_done)
            check_slip_rows(st, args.message_id, " ".join(args.outcome),
                            lambda: config.mail().get_message_text(args.message_id), _rows_for_done)
            check_email_answered(st, args.message_id, " ".join(args.outcome),
                                 lambda: config.mail().get_message_text(args.message_id),
                                 load_headers=lambda: config.mail().message_headers(args.message_id),
                                 load_bodies=lambda: _message_bodies(config.mail(), args.message_id))
            st.mark_processed(args.message_id, " ".join(args.outcome))
            st.save()
            print("marked handled")
            inbox_notices.settle(config.telegram(), args.message_id, " ".join(args.outcome),
                                 config.SIM_DIR or WORK_DIR)
        elif c == "mark-scanned":
            datetime.strptime(args.scan_started, "%Y-%m-%dT%H:%M:%SZ")  # the scan_started= value, nothing else
            st.mark_scanned(args.scan_started)
            st.save()
            print(f"last_scan = {args.scan_started}")
        elif c == "sheet-schema":
            sheet_schema(config.sheet())
        elif c == "sheet-access":
            s = config.sheet()
            name, ok = s.can_edit()
            print(f"Emi writes to: {name} ({config.SHEET_ID}, tab {config.SHEET_TAB}), {len(s.header)} columns, "
                  + ("edit access OK" if ok else "NO edit access: share it with the service account as Editor"))
        elif c == "sheet-template":
            sheet_template(config.sheet(), args.action, args.file)
        elif c == "sheet-check":
            sheet_check(config.sheet(), read_json(args.file))
        elif c == "sheet-find":
            sheet_find(config.sheet(), args.text, live=config.live_sheet())
        elif c == "zalo-notes":
            run_zalo_notes(args)
        elif c == "direct-ref":
            direct_ref(config.sheet(), live=config.live_sheet())
        elif c == "sheet-rows":
            sheet_rows(config.sheet(), args.first, args.last)
        elif c == "sheet-audit":
            sheet_audit(config.sheet(), args.from_row)
        elif c == "change-replay":
            change_replay((config.live_sheet() or config.sheet()).rows())
        elif c == "sheet-append":
            sheet_append(config.sheet(), read_json(args.file), live=config.live_sheet(), st=st, mail=config.mail())
        elif c == "sheet-update":
            sheet_update(config.sheet(), args.row, read_json(args.file), work_dir=WORK_DIR, ref=args.ref)
        elif c == "draft-reply":
            draft_reply(config.mail(), st, args, tg=config.telegram(),
                        rows=lambda: config.sheet().rows() + live_rows(config.live_sheet()),
                        make_invoice=lambda ref: _auto_invoice(config.sheet(), ref))
            st.save()
        elif c == "ota-note":
            ota_note(config.mail(), config.sheet(), st, args, tg=config.telegram(), live=config.live_sheet())
            st.save()
        elif c == "day-check":
            from . import day_check
            day_check.run(config.mail(), st, config.sheet().rows() + live_rows(config.live_sheet()), hours=args.hours)
        elif c == "ota-drafts":
            ota_drafts(config.mail(), config.sheet(), st, tg=config.telegram(), fix=args.fix, live=config.live_sheet())
            st.save()
        elif c == "reply-audit":
            day = datetime.strptime(args.since, "%d/%m/%Y").replace(tzinfo=VN).astimezone(timezone.utc)
            reply_audit(config.mail(), st, day.strftime("%Y-%m-%dT%H:%M:%SZ"))
        elif c == "ota-audit":
            ota_audit(config.mail(), st, config.sheet().rows() + live_rows(config.live_sheet()), days=args.days)
        elif c == "draft-forward":
            draft_forward(config.mail(), st, args, tg=config.telegram(),
                          rows=lambda: config.sheet().rows() + live_rows(config.live_sheet()))
            st.save()
        elif c == "forward-slip":
            forward_slip(config.mail(), st, args, tg=config.telegram())
            st.save()
        elif c.startswith("review-"):
            run_review(config.mail(), st, config.telegram(), args)
        elif c == "forget-confirmation":
            if not st.forget_confirmation(args.ref, args.row):
                raise Refused(f"no confirmation draft recorded for {args.ref} row {args.row}")
            st.save()
            print(f"forgot the confirmation draft for {args.ref} row {args.row}; delete the draft itself in Outlook")
        elif c == "payments-due":
            run_payments_due(config.mail(), config.sheet(), st)
        elif c == "deposit-extension":
            run_deposit_extension(args)
        elif c == "confirmations-due":
            run_confirmations_due(config.mail(), config.sheet(), st)
            st.save()
        elif c == "build-stuck":
            run_build_stuck(config.sheet(), st)
        elif c == "pegas-booking":
            run_pegas_booking(config.mail(), st, args.booking_id)
        elif c == "pegas-confirm":
            run_pegas_confirm(config.mail(), config.sheet(), st, args)
            st.save()
        elif c == "confirmation-hold":
            run_confirmation_hold(config.sheet(), st, args)
            st.save()
        elif c == "quote":
            run_quote(args, availability=load_availability())
        elif c == "availability":
            data = load_availability()
            if data is None:
                # audit 30/10 (F-02): an unreadable sheet is a gap, not a failed run — the row is still written
                print(AVAILABILITY_GAP_NEXT)
                return 0
            run_availability(args, data)
        elif c == "upgrade":
            run_upgrade(args, load_availability())
        elif c == "stop-sales":
            tg = None if args.preview else config.telegram()
            data, call = load_stop_sale()
            if data is None:
                stop_sales_gap(tg, call)
                return 0
            mail = None if args.preview else config.mail()
            run_stop_sales(mail, st, tg, data, call, preview=args.preview)
            if not args.preview:
                st.save()
                sync_stop_sale_history_safe(mail, st)
                st.save()
        elif c == "stop-sales-history":
            if args.check:
                print_stop_sale_check(st, args.check)
            else:
                sync_stop_sale_history(config.mail(), st, rebuild=args.rebuild)
                st.save()
        elif c == "pickup":
            run_pickup(config.sheet(), args, live=config.live_sheet(), st=st)
        elif c == "cancel-fee":
            run_cancel_fee(config.sheet(), args, live=config.live_sheet())
        elif c == "pdf-fetch":
            pdf_fetch(config.sheet(), args.row)
        elif c == "draft-confirmation":
            draft_confirmation(config.mail(), config.sheet(), st, args, tg=config.telegram())
            st.save()
        elif c == "confirmation-attach":
            try:
                confirmation_attach(config.mail(), config.sheet(), st, args, tg=config.telegram())
            finally:
                st.save()
        elif c == "draft-new":
            draft_new(config.mail(), st, args, tg=config.telegram())
            st.save()
        elif c == "to-info":
            try:
                print(operators.info(args.operator))
            except KeyError as e:
                raise Refused(str(e).strip("'\"")) from None
        elif c == "to-price":
            to_price(args)
        elif c == "on-request":
            data = load_availability()
            if data is None:
                print("ON REQUEST: can't decide without the availability sheet — ask Karen")
                return 2
            run_on_request(args, data)
        elif c == "checkouts":
            run_checkouts(config.sheet(), args)
        elif c == "anex-recon":
            today = quoting.parse_date(args.week) + timedelta(days=7) if args.week else None
            run_anex_recon(config.mail(), config.sheet(), st, None if args.preview else config.telegram(),
                           today=today, preview=args.preview, redo=args.redo)
            if not args.preview:
                st.save()
        elif c == "invoice-data":
            run_invoice_data(config.sheet(), args.booking_ref)
        elif c == "invoice-make":
            run_invoice_make(config.sheet(), args.booking_ref, check=args.check)
        elif c == "draft-link":
            draft_link(config.mail(), st, args.n)
        elif c == "draft-attach":
            draft_attach(config.mail(), st, args.draft_id, args.file)
            st.save()
        elif c == "sim-reset":
            sim.reset(config.sheet(), args.scenario, WORK_DIR)
        elif c == "sim-check":
            if not sim.check(config.sheet(), args.scenario, WORK_DIR):
                return 2
        elif c == "tg-topics":
            tg_topics(config.telegram(), create=args.create, assign=args.set)
        elif c == "ask-karen":
            ask_karen(st, config.telegram(), args.message_id, " ".join(args.question), ref=args.ref, also=args.also,
                      again=args.again)
            st.save()
        elif c == "karen-answers":
            karen_answers(st, " ".join(args.text))
        elif c == "karen-answer":
            karen_answer(st, args.qid, " ".join(args.answer))
            st.save()
        elif c == "questions":
            questions(st, everything=args.all, not_english=args.not_english)
        elif c == "questions-sweep":
            sweep_questions(config.sheet(), st, apply=args.apply)
            st.save()
        elif c == "question-close":
            question_close(st, args.qid, " ".join(args.reason))
            st.save()
        elif c == "ask-karen-reword":
            reword_question(st, config.telegram(), args.qid, " ".join(args.question))
            st.save()
        elif c == "status":
            status(st)
    except Exception as e:
        print(f"ERROR ({args.cmd}): {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    return 0


def run(argv=None):
    """main() plus a last line 'END <command> rc=<n>': output without it was cut off (30/10: ten `show`s in one
    shell call ran past the agent's 30 s wait, came back half, and the run stopped)."""
    argv = sys.argv[1:] if argv is None else argv
    rc = main(argv)
    sys.stderr.flush()
    print(f"END {argv[0] if argv else ''} rc={rc}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(run())
