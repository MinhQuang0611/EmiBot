"""Payment chasing and confirmations due (Karen, 2026-11-04), and the review of 04/11's four drafts:
a stale availability sheet, direct rates past their printed date, plain-text drafts."""
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

from tools import availability as avail
from tools import emi, payments, quote as quoting
from tools import intake_schema as schema
from tools import state as state_file
from tools.state import State

VN = timezone(timedelta(hours=7))
MAILBOX = "sales@haya-hotels.com"
AGENCY = "booking@agency.example"


def row(n, **kw):
    base = {"_row": n, "action": "NEW", "received_at": "02/11/2026 10:00", "channel_type": "TA", "company": "Threeland",
            "booking_ref": "31-130127", "ezfolio_group_code": "30742", "arrival": "13/01/2027", "departure": "16/01/2027",
            "total_vnd": "18000000", "status": "Definite", "pdf_link": "https://drive/x", "Remaining amount": "18000000",
            "COD": "48h after confirmation is received (deposit 50%); balance by 06/01/2027", "source_email": "Booking"}
    return {**base, **kw}


class FakeMail:
    def __init__(self, sent_at="2026-11-02T03:00:00Z", code="30742", attach=True, extra=()):
        self.sent_at, self.code, self.attach, self.extra = sent_at, code, attach, list(extra)
        self.searches = 0

    def search(self, text, top=10):
        self.searches += 1
        if self.sent_at is None or text != self.code:
            return list(self.extra)
        return [{"id": "conf", "from": {"emailAddress": {"address": MAILBOX}}, "sentDateTime": self.sent_at,
                 "hasAttachments": self.attach}] + list(self.extra)

    def get_message_bodies(self, message_id):
        return {"body": {"content": f"Group code: #{self.code}"},
                "toRecipients": [{"emailAddress": {"address": AGENCY}}, {"emailAddress": {"address": "haya@haya-hotels.com"}}],
                "ccRecipients": [{"emailAddress": {"address": "ops@agency.example"}}]}

    def get_draft(self, draft_id):
        return {"id": draft_id}


class SentMail(FakeMail):
    """Every reminder recorded has left Drafts (a person sent it, or it was auto-sent)."""
    def get_draft(self, draft_id):
        return None


def due(rows, mail, st=None, now=None):
    st = st or State(tempfile.mktemp(suffix="-state.json"))
    return payments.due(rows, emi.booking_state, emi._parts, mail, st, MAILBOX,
                        now or datetime(2026, 11, 3, 20, 0, tzinfo=VN))


class NotYetConfirmedTest(unittest.TestCase):
    """Greentours 0349-IN 1211, 15/11: confirmation held (PDF's cancellation terms), yet two payment reminders went."""

    def test_a_payment_reminder_is_not_the_confirmation(self):
        mail = FakeMail()
        mail.search = lambda text, top=10: [{"id": "rem", "from": {"emailAddress": {"address": MAILBOX}},
                                             "subject": "RE: 0349-IN 1211 – payment reminder #30742",
                                             "sentDateTime": "2026-11-02T03:00:00Z", "hasAttachments": False}]
        self.assertIsNone(payments.find_confirmation(mail, "30742", MAILBOX))

    def test_held_or_waiting_for_the_pdf_is_not_chased(self):
        for setup in (lambda st: st.data["confirmation_holds"].update({"31-130127": {"reason": "terms"}}),
                      lambda st: st.record_draft("d", "31-130127", 5, "confirmation", awaiting_pdf=True)):
            st = State(tempfile.mktemp(suffix="-state.json"))
            setup(st)
            r = due([row(5)], FakeMail(), st=st, now=datetime(2026, 11, 4, 3, 0, tzinfo=VN))
            self.assertEqual((r["remind"], len(r["no_confirmation"])), ([], 1))


class OrphanDraftTest(unittest.TestCase):  # Karen 15/11, Happy Vivu's DO NOT SEND draft left behind
    def test_untracked_emi_drafts_are_listed(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.data["reviews"]["975"] = {"draft_id": "sent-one", "status": "gone"}
        st.data["reviews"]["976"] = {"draft_id": "live", "status": "pending"}
        mail = SimpleNamespace(list_drafts=lambda only_emi=False: [
            {"id": "orphan", "subject": "RE: HV 327MPQ1151126", "createdDateTime": "2026-11-14T04:16:20Z"},
            {"id": "live", "subject": "RE: other", "createdDateTime": "2026-11-14T04:16:20Z"},
            {"id": "fresh", "subject": "RE: new", "createdDateTime": "2026-11-15T15:30:00Z"}])
        lines = []
        found = emi.report_orphans(mail, st, out=lines.append, now=datetime(2026, 11, 15, 16, 0, tzinfo=timezone.utc))
        self.assertEqual([d["id"] for d in found], ["orphan"])
        self.assertIn("ORPHAN DRAFT 'RE: HV 327MPQ1151126' made 14/11 11:16", lines[0])


class DepositTest(unittest.TestCase):
    def test_waits_until_hour_40(self):
        # sent 02/11 10:00 Vietnam time; 40 hours = 04/11 02:00; hour 34 at 20:00 on 03/11 is not there yet
        r = due([row(5)], FakeMail(), now=datetime(2026, 11, 3, 20, 0, tzinfo=VN))
        self.assertEqual(r["remind"], [])

    def test_mark_overnight_is_drafted_at_the_last_run(self):
        r = due([row(5)], FakeMail(), now=datetime(2026, 11, 3, 21, 0, tzinfo=VN))
        self.assertEqual(len(r["remind"]), 1)
        i = r["remind"][0]
        self.assertEqual((i["which"], i["amount"]), ("deposit", 9000000))
        self.assertEqual(i["deadline"], "10:00 on 04/11/2026, Vietnam time (UTC+7)")
        self.assertEqual(i["sent"]["to"], [AGENCY])  # our own front office is not who pays

    def test_after_hour_40(self):
        r = due([row(5)], FakeMail(), now=datetime(2026, 11, 4, 9, 0, tzinfo=VN))
        text = payments.render(r, datetime(2026, 11, 4, 9, 0, tzinfo=VN))
        self.assertIn("REMIND deposit", text)
        self.assertIn("--kind deposit_reminder", text)
        self.assertIn(f"--to {AGENCY} --cc ops@agency.example", text)
        self.assertIn("- NHẮC THANH TOÁN #30742", text)

    def test_never_confirmed_is_reported_not_chased(self):
        r = due([row(5)], FakeMail(sent_at=None), now=datetime(2026, 11, 9, 9, 0, tzinfo=VN))
        self.assertEqual(r["remind"], [])
        self.assertEqual(len(r["no_confirmation"]), 1)

    def test_a_paid_deposit_on_an_older_row_counts(self):
        # live row 1103: the latest CHANGE has Payment 1 blank, Remaining is halved
        rows = [row(5), row(6, action="CHANGE", received_at="03/11/2026 09:00", **{"Payment 1": "", "Remaining amount": "9000000"})]
        self.assertEqual(due(rows, FakeMail(), now=datetime(2026, 11, 6, 9, 0, tzinfo=VN))["remind"], [])
        rows = [row(5, **{"Payment 1": "9000000"}), row(6, action="CHANGE", received_at="03/11/2026 09:00", **{"Remaining amount": ""})]
        self.assertEqual(due(rows, FakeMail(), now=datetime(2026, 11, 6, 9, 0, tzinfo=VN))["remind"], [])

    def test_one_reminder_then_overdue(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 5, "deposit_reminder")
        st.data["reminders"]["31-130127|deposit"]["drafted_at"] = "2026-11-04T02:00:00Z"  # 09:00 04/11
        r = due([row(5)], SentMail(), st=st, now=datetime(2026, 11, 5, 9, 0, tzinfo=VN))
        self.assertEqual(r["remind"], [])
        self.assertEqual(len(r["overdue"]), 1)
        self.assertIn("next reminder from 06/11 09:00", payments.render(r, datetime(2026, 11, 5, 9, 0, tzinfo=VN)))

    def test_a_late_first_reminder_still_goes(self):
        r = due([row(5)], FakeMail(), now=datetime(2026, 11, 8, 9, 0, tzinfo=VN))
        self.assertTrue(r["remind"][0]["passed"])
        self.assertIn("LATE", payments.render(r, datetime(2026, 11, 8, 9, 0, tzinfo=VN)))

    def test_possible_slip_is_read_first(self):
        slip = {"id": "s1", "from": {"emailAddress": {"address": AGENCY}}, "sentDateTime": "2026-11-03T02:00:00Z",
                "hasAttachments": True}
        r = due([row(5)], FakeMail(extra=[slip]), now=datetime(2026, 11, 4, 9, 0, tzinfo=VN))
        self.assertEqual(r["remind"], [])
        self.assertEqual(r["slip"][0]["sent"]["slips"], ["s1"])

    def test_who_is_never_chased(self):
        now = datetime(2026, 11, 8, 9, 0, tzinfo=VN)
        for kw in ({"channel_type": "OTA"}, {"channel_type": "Tour operator"}, {"channel_type": "Direct"},
                   {"status": "Tentative"}, {"pdf_link": ""}, {"action": "CANCEL"}, {"COD": "Paid in full 01/11/2026"},
                   {"arrival": "01/11/2026"}):
            r = due([row(5, **kw)], FakeMail(), now=now)
            self.assertEqual(r["remind"] + r["no_confirmation"], [], kw)

    def test_short_notice_is_chased_at_its_full_payment_deadline(self):  # Karen 23/12, RATG 32039
        rows = [row(5, arrival="08/11/2026", COD="Full payment before arrival 08/11/2026 (arrival < 7 days)")]
        r = due(rows, FakeMail(), now=datetime(2026, 11, 3, 21, 30, tzinfo=VN))  # deadline 04/11 10:00, mark 02:00
        self.assertEqual((r["short_notice"], [i["amount"] for i in r["remind"]]), ([], [18000000]))


class BalanceTest(unittest.TestCase):
    PAID = {"Payment 1": "9000000", "Remaining amount": "9000000",
            "COD": "Balance 9,000,000 due 06/01/2027 (7 days before arrival)"}

    def test_the_day_before_from_0900(self):
        rows = [row(5, **self.PAID)]
        self.assertEqual(due(rows, FakeMail(), now=datetime(2027, 1, 5, 8, 59, tzinfo=VN))["remind"], [])
        i = due(rows, FakeMail(), now=datetime(2027, 1, 5, 9, 0, tzinfo=VN))["remind"][0]
        self.assertEqual((i["which"], i["amount"], i["deadline"]), ("balance", 9000000, "before 06/01/2027"))

    def test_nothing_paid_by_the_balance_date_chases_all_of_it(self):
        i = due([row(5)], FakeMail(), now=datetime(2027, 1, 5, 9, 0, tzinfo=VN))["remind"][0]
        self.assertEqual((i["which"], i["amount"]), ("balance", 18000000))

    def test_an_old_deposit_date_in_cod_is_not_the_balance_date(self):
        # live row 50: COD still says the deposit deadline, 10/10; the balance runs from the arrival
        rows = [row(5, arrival="02/12/2026", COD="10/10/2026 16:29", **{"Payment 1": "9000000", "Remaining amount": "9000000"})]
        self.assertEqual(due(rows, FakeMail(), now=datetime(2026, 11, 4, 15, 0, tzinfo=VN))["remind"], [])
        i = due(rows, FakeMail(), now=datetime(2026, 11, 24, 9, 0, tzinfo=VN))["remind"][0]
        self.assertEqual(i["deadline"], "before 25/11/2026")

    def test_no_search_when_nothing_is_near(self):
        mail = FakeMail()
        due([row(5, **self.PAID)], mail, now=datetime(2026, 11, 5, 9, 0, tzinfo=VN))
        self.assertEqual(mail.searches, 0)

    def test_paid_since_flags_the_unsent_reminder(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 5, "deposit_reminder")
        st.data["reviews"]["44"] = {"draft_id": "d1"}
        r = due([row(5, **self.PAID)], FakeMail(), st=st, now=datetime(2026, 11, 5, 9, 0, tzinfo=VN))
        self.assertEqual(r["paid_unsent"][0]["review"], "44")
        self.assertIn("deny #44", payments.render(r, datetime(2026, 11, 5, 9, 0, tzinfo=VN)))


class ConfirmationsDueTest(unittest.TestCase):
    def run_it(self, rows, mail, st=None):
        return payments.needs_confirmation(rows, emi.booking_state, emi._parts, mail,
                                           st or State(tempfile.mktemp(suffix="-state.json")), MAILBOX, date(2026, 11, 4))

    def test_built_and_never_confirmed(self):
        anex = row(1110, channel_type="Tour operator", company="Anex", booking_ref="112970549", ezfolio_group_code="30800")
        self.assertEqual([i["row"] for i in self.run_it([anex], FakeMail(code="other"))], [1110])

    def test_the_line_gives_every_room_row_and_the_booking_total(self):
        # Threeland 04/11: row 1057 alone against the whole PDF read as "a room type too many, total differs"
        rows = [row(1057, room_code="STD", total_vnd="9560000"), row(1058, room_code="SUP-DBL", total_vnd="9120000")]
        items = self.run_it(rows, FakeMail(code="other"))
        self.assertEqual((items[0]["rows"], items[0]["total"]), ([1057, 1058], 18680000))
        self.assertIn("booking rows 1057, 1058, total 18,680,000", payments.render_confirmations(items))

    def test_confirmed_from_outlook_by_a_person(self):
        self.assertEqual(self.run_it([row(5)], FakeMail()), [])

    def test_already_drafted(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 5, "confirmation")
        self.assertEqual(self.run_it([row(5)], FakeMail(code="other"), st), [])

    def test_skipped(self):
        for kw in ({"channel_type": "OTA"}, {"pdf_link": ""}, {"received_at": "20/10/2026 10:00"},
                   {"action": "CANCEL"}, {"arrival": "01/11/2026"}):
            self.assertEqual(self.run_it([row(5, **kw)], FakeMail(code="other")), [], kw)


class ChangeConfirmationTest(unittest.TestCase):
    """Dev 05/11, Amara #30124: a change gets no note of its own; the reply is the new confirmation once it is built."""
    BUILT = dict(action="CHANGE", received_at="05/11/2026 09:28", ez_status="done", what_changed="+1 STD",
                 ez_processed_at="2026-11-05T19:31:53+07:00")

    def rows(self, **kw):
        return [row(5, room_code="SUP-TWN", rooms="7", total_vnd="26600000"),
                row(9, room_code="SUP-TWN", rooms="7", total_vnd="26600000", **{**self.BUILT, **kw}),
                row(10, room_code="STD", rooms="1", total_vnd="3400000", **{**self.BUILT, **kw})]

    def run_it(self, rows, mail, st=None):
        return payments.needs_confirmation(rows, emi.booking_state, emi._parts, mail,
                                           st or State(tempfile.mktemp(suffix="-state.json")), MAILBOX, date(2026, 11, 5))

    def test_built_change_is_due_on_its_own_rows(self):
        items = self.run_it(self.rows(), FakeMail(sent_at="2026-11-02T03:00:00Z"))
        self.assertEqual((items[0]["row"], items[0]["rows"], items[0]["total"]), (9, [9, 10], 30000000))
        self.assertIn("CONFIRM CHANGE |", payments.render_confirmations(items))
        self.assertIn("what changed: +1 STD", payments.render_confirmations(items))

    def test_a_payment_is_not_a_change(self):
        rows = [row(5), row(9, **{**self.BUILT, "what_changed": "Payment 1 received"})]
        self.assertEqual(self.run_it(rows, FakeMail()), [])

    def test_waits_for_the_build(self):
        for status in ("", "needs_review", "out_of_scope"):
            self.assertEqual(self.run_it(self.rows(ez_status=status), FakeMail(code="other")), [], status)

    def test_the_pdf_link_alone_is_not_the_signal(self):
        # the build tool remakes the PDF under the same Drive link, and every CHANGE row has it from the start
        self.assertEqual(self.run_it(self.rows(ez_status=""), FakeMail(code="other")), [])

    def test_changes_built_before_the_start_date_stay_by_hand(self):
        rows = self.rows(ez_processed_at="2026-11-04T10:00:00+07:00")
        self.assertEqual(self.run_it(rows, FakeMail(code="other")), [])

    def test_a_pdf_sent_to_the_agency_after_the_build_closes_it(self):
        self.assertEqual(self.run_it(self.rows(), FakeMail(sent_at="2026-11-05T13:00:00Z")), [])

    def test_a_mail_without_a_file_or_only_to_accounting_does_not(self):
        self.assertEqual(len(self.run_it(self.rows(), FakeMail(sent_at="2026-11-05T13:00:00Z", attach=False))), 1)
        mail = FakeMail(sent_at="2026-11-05T13:00:00Z")
        mail.get_message_bodies = lambda _: {"toRecipients": [{"emailAddress": {"address": "accountant@palmahotel.vn"}}]}
        self.assertEqual(len(self.run_it(self.rows(), mail)), 1)

    def test_already_drafted_on_the_change_row(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 9, "confirmation")
        self.assertEqual(self.run_it(self.rows(), FakeMail(code="other"), st), [])

    def test_a_first_confirmation_draft_does_not_cover_the_change(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 5, "confirmation")
        self.assertEqual(len(self.run_it(self.rows(), FakeMail(code="other"), st)), 1)

    def test_cancelled_after_the_change(self):
        rows = self.rows() + [row(11, action="CANCEL", received_at="05/11/2026 20:00")]
        self.assertEqual(self.run_it(rows, FakeMail(code="other")), [])

    def test_held_until_the_pdf_is_remade_under_the_same_link(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        rows = self.rows()
        args = SimpleNamespace(ref="31-130127", row=9, reason=["PDF", "13", "rooms"], clear=False)
        with mock.patch.object(emi, "_row", return_value=rows[1]):
            emi.run_confirmation_hold(SimpleNamespace(), st, args, out=lambda *_: None)
        self.assertEqual(self.run_it(rows, FakeMail(code="other"), st), [])
        again = self.rows(ez_processed_at="2026-11-05T22:00:00+07:00")
        self.assertEqual(len(self.run_it(again, FakeMail(code="other"), st)), 1)


class ConfirmationInThePdfTest(unittest.TestCase):
    """Anex 112970549: a person's reply of 12:59 had the group code only in the PDF, so the booking kept coming up."""

    class Mail(FakeMail):
        def get_message_bodies(self, message_id):
            return {"body": {"content": "Dear Anex Reservation Team, thank you."}, "toRecipients": [], "ccRecipients": []}

        def search(self, text, top=10):
            return [{"id": "c", "subject": "RE: NEW RESERVATION No: 112970549;", "hasAttachments": self.attach,
                     "from": {"emailAddress": {"address": MAILBOX}}, "sentDateTime": "2026-11-04T05:59:00Z"}]

    def test_code_in_the_attachment_and_ref_in_the_subject(self):
        hit = payments.find_confirmation(self.Mail(), "30800", MAILBOX, frozenset({"112970549"}))
        self.assertEqual(hit["id"], "c")

    def test_a_number_that_matched_something_else(self):
        self.assertIsNone(payments.find_confirmation(self.Mail(), "30800", MAILBOX, frozenset({"999"})))
        self.assertIsNone(payments.find_confirmation(self.Mail(attach=False), "30800", MAILBOX, frozenset({"112970549"})))


class HoldTest(unittest.TestCase):
    def setUp(self):
        self.st = State(tempfile.mktemp(suffix="-state.json"))
        self.rows = [row(5)]
        self.sheet = SimpleNamespace(rows=lambda: self.rows)

    def due(self):
        return payments.needs_confirmation(self.rows, emi.booking_state, emi._parts, FakeMail(code="other"), self.st,
                                           MAILBOX, date(2026, 11, 4))

    def hold(self, **kw):
        args = dict(ref="31-130127", row=5, reason=["PDF", "total", "differs"], clear=False)
        with mock.patch.object(emi, "_row", return_value=self.rows[0]):
            emi.run_confirmation_hold(self.sheet, self.st, SimpleNamespace(**{**args, **kw}), out=lambda *_: None)

    def test_a_hold_is_listed_every_run_with_its_question(self):  # Karen 15/11, Greentours 0349-IN 1211
        self.hold()
        lines = []
        emi.report_holds(self.st, out=lines.append)
        self.assertIn("NOT ASKED: ask-karen", lines[0])
        qid = self.st.ask("31-130127", "PDF total differs")
        lines.clear(); emi.report_holds(self.st, out=lines.append)
        self.assertIn(f"waiting on Karen {qid}", lines[0])
        self.st.data["questions"][qid]["answer"] = "PDF đúng"
        lines.clear(); emi.report_holds(self.st, out=lines.append)
        self.assertIn("Karen answered", lines[0])
        self.assertIn("--clear", lines[0])

    def test_job_2_wakes_for_a_hold_nobody_asked_about(self):
        from tools import precheck
        self.assertFalse(precheck.holds_need_a_look(self.st))
        self.hold()
        self.assertTrue(precheck.holds_need_a_look(self.st))
        qid = self.st.ask("31-130127", "PDF total differs")
        self.assertFalse(precheck.holds_need_a_look(self.st))
        self.st.data["questions"][qid]["answer"] = "PDF đúng"
        self.assertTrue(precheck.holds_need_a_look(self.st))

    def test_held_until_a_new_pdf(self):
        self.assertEqual(len(self.due()), 1)
        self.hold()
        self.assertEqual(self.due(), [])
        self.rows[0] = dict(self.rows[0], pdf_link="https://drive/new")
        self.assertEqual(len(self.due()), 1)

    def test_clear_and_a_reason_is_needed(self):
        self.hold()
        self.hold(clear=True)
        self.assertEqual(len(self.due()), 1)
        with self.assertRaises(emi.Refused):
            self.hold(reason=[])


class SpeedTest(unittest.TestCase):
    def test_parts_is_cached_and_not_shared_mutable(self):
        emi._parts.cache_clear()
        a, b = emi._parts("Agoda 1783017402 / SynXis 92777EF002717"), emi._parts("Agoda 1783017402 / SynXis 92777EF002717")
        self.assertIs(a, b)
        self.assertIsInstance(a, frozenset)
        self.assertEqual(emi._parts(None), frozenset())

    def test_a_big_sheet_is_quick(self):
        import time
        rows = [row(i, booking_ref=f"REF{i}", ezfolio_group_code=str(30000 + i)) for i in range(2, 1200)]
        t = time.time()
        due(rows, FakeMail(), now=datetime(2026, 11, 3, 20, 0, tzinfo=VN))
        self.assertLess(time.time() - t, 10)


class ReminderDraftTest(unittest.TestCase):
    def args(self, path, **kw):
        base = dict(message_id="conf", body=path, kind="deposit_reminder", ref="31-130127", row="5", to=AGENCY, cc="",
                    all=False, sender_only=False, internal=False, replaces="", subject_suffix="- PAYMENT REMINDER #30742")
        return SimpleNamespace(**{**base, **kw})

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("Dear team,\n\nA reminder.")
        self.addCleanup(os.remove, self.path)
        self.mail = mock.Mock()
        self.mail.reply_draft_with_text.return_value = {"id": "d9"}
        self.mail.get_draft.return_value = {"id": "d9", "subject": "RE: x", "toRecipients": [], "ccRecipients": []}
        self.st = State(tempfile.mktemp(suffix="-state.json"))

    def test_suffix_reaches_the_mailbox_and_the_record(self):
        emi.draft_reply(self.mail, self.st, self.args(self.path), out=lambda *_: None)
        self.assertEqual(self.mail.reply_draft_with_text.call_args.kwargs["subject_suffix"], "- PAYMENT REMINDER #30742")
        self.assertTrue(self.st.reminder_drafted("31-130127", "deposit"))

    def test_one_reminder_per_deadline(self):
        self.st.record_draft("d1", "31-130127", 5, "deposit_reminder")
        with self.assertRaises(emi.Refused):
            emi.draft_reply(self.mail, self.st, self.args(self.path), out=lambda *_: None)

    def test_needs_ref_and_row(self):
        with self.assertRaises(emi.Refused):
            emi.draft_reply(self.mail, self.st, self.args(self.path, row=""), out=lambda *_: None)


TITLE = "Future Availability — HAYA — 2026-10-30_2027-02-26"
ROWS = [["Room Type", "Number Of Rooms", "30/10 Friday", "31/10 Saturday"],
        ["STD - STANDARD GARDEN", "10", "2", "2"],
        ["Occupancy %", "-11", "76.00%", "76.00%"]]


class StaleSheetTest(unittest.TestCase):
    """Karen 04/11, Aya Batyrova: the draft said Standard and Deluxe were free, read from a dead copy of the sheet."""

    def sheet(self, updated):
        return dict(avail.parse(TITLE, ROWS), as_of=updated.date())

    def test_age_comes_from_the_date_in_the_file_name(self):
        now = datetime(2026, 11, 4, 12, 0, tzinfo=VN)
        self.assertEqual(avail.stale(self.sheet(now), now), "")
        self.assertEqual(avail.stale(self.sheet(now - timedelta(days=1)), now), "")  # yesterday's export still counts
        self.assertIn("dated 30/10/2026, 5 day(s) ago", avail.stale(self.sheet(datetime(2026, 10, 30, tzinfo=VN)), now))
        self.assertEqual(avail.stale(avail.parse(TITLE, ROWS), now), "")  # parse() alone: age unknown

    def folder(self, files, seen=None):
        def call(method, url, **kw):
            if seen is not None:
                seen.append(url)
            if "files?q=" in url:
                return {"files": files}
            if "/values/" in url:
                return {"values": ROWS}
            return {"sheets": [{"properties": {"title": "t"}}]}
        return call

    def test_the_folder_gives_haya_never_palma(self):
        seen = []
        files = [{"id": "PDF", "name": "BẢNG GIÁ CHO TA HAYA HOTEL.pdf", "modifiedTime": "2026-11-04T07:00:00Z"},
                 {"id": "PALMA", "name": "Future Availability — Palma — 2026-10-30_2027-03-03", "modifiedTime": "2026-11-04T07:00:00Z"},
                 {"id": "HAYA", "name": TITLE, "modifiedTime": "2026-11-04T06:50:08.831Z"},
                 {"id": "OLD", "name": "Future Availability — HAYA — 2026-10-29_2027-02-26", "modifiedTime": "2026-10-29T06:50:08Z"}]
        data = avail.load(self.folder(files, seen), "FOLDER")
        read = " ".join(u for u in seen if "spreadsheets/" in u)
        self.assertIn("spreadsheets/HAYA", read)
        for other in ("PALMA", "PDF", "OLD"):
            self.assertNotIn(f"spreadsheets/{other}", read)
        self.assertEqual(data["as_of"], date(2026, 10, 30))  # the first date in the file's name
        self.assertIn("%27FOLDER%27%20in%20parents", seen[0])
        self.assertIn("trashed%3Dfalse", seen[0])

    def test_the_dates_in_the_name_pick_the_file_not_the_listing_order(self):
        seen = []
        files = [{"id": "OLDER", "name": "Future Availability — HAYA — 2026-10-29_2027-02-26"},
                 {"id": "NO-DATES", "name": "Future Availability — HAYA — copy"},
                 {"id": "LATEST", "name": TITLE}]
        self.assertEqual(avail.load(self.folder(files, seen), "FOLDER")["start"], date(2026, 10, 30))
        self.assertTrue(any("spreadsheets/LATEST" in u for u in seen))
        self.assertFalse(any("spreadsheets/OLDER" in u or "spreadsheets/NO-DATES" in u for u in seen))

    def test_same_name_twice_takes_the_newer_file(self):
        # Exports come hourly under the same name for the day; Drive lists them newest first (orderBy createdTime desc)
        seen = []
        files = [{"id": "NEWER", "name": TITLE}, {"id": "EARLIER", "name": TITLE}]
        avail.load(self.folder(files, seen), "FOLDER")
        self.assertIn("orderBy=createdTime%20desc", seen[0])
        self.assertTrue(any("spreadsheets/NEWER" in u for u in seen))
        self.assertFalse(any("spreadsheets/EARLIER" in u for u in seen))

    def test_no_haya_file_is_refused_not_guessed(self):
        palma = [{"id": "PALMA", "name": "Future Availability — Palma — 2026-11-04_2027-03-03", "modifiedTime": "2026-11-04T07:00:00Z"}]
        with self.assertRaises(avail.AvailabilityError):
            avail.load(self.folder(palma), "FOLDER")

    def test_availability_never_says_it_fits(self):
        args = SimpleNamespace(arrival="30/10/2026", departure="31/10/2026", alloc="STD:1")
        lines = []
        with mock.patch.object(emi, "_today_vn", return_value=date(2026, 10, 25)):
            emi.run_availability(args, self.sheet(datetime(2026, 10, 1, tzinfo=VN)), out=lines.append)
        text = "\n".join(lines)
        self.assertIn("AVAILABILITY STALE", text)
        self.assertIn("NOT VERIFIED (stale sheet): STD:1", text)
        self.assertNotIn("FITS:", text)

    def quote_args(self, channel):
        return SimpleNamespace(arrival="30/10/2026", departure="31/10/2026", adults=2, children="", rooms=None,
                               room_type="STD", alloc=None, twin=False, indian=False, channel=channel)

    def test_quote_marks_the_option_not_verified(self):
        lines = []
        with mock.patch.object(emi, "_today_vn", return_value=date(2026, 10, 1)):
            emi.run_quote(self.quote_args("Direct"), out=lines.append,
                          availability=self.sheet(datetime(2026, 9, 1, tzinfo=VN)))
        text = "\n".join(lines)
        self.assertIn("NOT VERIFIED (stale sheet)", text)
        self.assertNotIn("NOT AVAILABLE", text)

    def test_stop_sale_is_for_travel_agencies_only(self):
        fresh = datetime(2026, 10, 1, tzinfo=VN)
        with mock.patch.object(emi, "_today_vn", return_value=date(2026, 10, 1)), \
                mock.patch.object(emi, "_stale", return_value=""):
            direct, ta = [], []
            emi.run_quote(self.quote_args("Direct"), out=direct.append, availability=self.sheet(fresh))
            emi.run_quote(self.quote_args("TA"), out=ta.append, availability=self.sheet(fresh))
        self.assertNotIn("stop-sale", "\n".join(direct).lower())
        self.assertIn("NOT AVAILABLE — stop-sale", "\n".join(ta))


class NoBlankRateTest(unittest.TestCase):
    """Dev 04/11: rows 1059, 1152 and 1153 were left without a price because the email had none."""

    def errors(self, **kw):
        rec = {"action": "NEW", "company": "MG", "channel_type": "OTA", "arrival": "14/11/2026", "departure": "22/11/2026",
               "room_code": "DLX-SV", "rooms": "3", "total_vnd": "", "Average rate per night after discount": "",
               "rate_per_night_vnd": "", "missing_info": ""}
        return [e for e in schema.check_row({**rec, **kw})[0] if e.startswith("rate_per_night_vnd: the email")]

    def test_refused_even_with_a_reason_about_the_voucher(self):
        self.assertTrue(self.errors(missing_info="REQUIRED blank: rate_per_night_vnd – MG BedBank voucher not received"))

    def test_a_filled_rate_passes(self):
        self.assertEqual(self.errors(rate_per_night_vnd="2000000"), [])

    def test_no_table_for_the_room_and_fun_and_sun_stay_blank(self):
        self.assertEqual(self.errors(missing_info="REQUIRED blank: rate_per_night_vnd – no rate table for TW-DLX"), [])
        self.assertEqual(self.errors(company="Fun and Sun"), [])

    def test_a_row_with_no_room_or_dates_cannot_be_priced_yet(self):
        self.assertEqual(self.errors(room_code=""), [])
        self.assertEqual(self.errors(arrival=""), [])

    def test_a_row_already_built_is_not_blocked(self):
        self.assertEqual(self.errors(pdf_link="https://drive/x"), [])


class StateLockTest(unittest.TestCase):
    """04/11: draft-reply and draft-new run side by side both took #415, and one draft's record was lost."""

    def test_a_writing_command_takes_the_lock_and_a_reading_one_does_not(self):
        for cmd, argv, taken in (("draft-attach", ["draft-attach", "d", "f"], True), ("show", ["show", "m"], False),
                                 ("payments-due", ["payments-due"], False)):
            with mock.patch.object(emi, "hold_lock") as lock, mock.patch.object(emi.config, "state", side_effect=KeyError("stop")):
                emi.main(argv)
            self.assertEqual(lock.called, taken, cmd)

    @unittest.skipIf(state_file.fcntl is None, "flock needs Linux, where Emi runs")
    def test_the_same_process_never_waits_on_its_own_lock(self):
        path = os.path.join(tempfile.mkdtemp(), "state.json")
        state_file.hold_lock(path, wait=0.1)
        state_file.hold_lock(path, wait=0.1)  # 05/11: emi.main twice in the test run hung the deploy on the host

    @unittest.skipIf(state_file.fcntl is None, "flock needs Linux, where Emi runs")
    def test_a_second_process_waits_and_gives_up(self):
        path = os.path.join(tempfile.mkdtemp(), "state.json")
        code = ("import sys,time;from tools.state import hold_lock;hold_lock(sys.argv[1]);print('held',flush=True);"
                "time.sleep(5)")
        p = subprocess.Popen([sys.executable, "-c", code, path], stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.kill)
        self.assertEqual(p.stdout.readline().strip(), "held")
        with self.assertRaises(TimeoutError):
            state_file.hold_lock(path, wait=0.3)


class PlainTextDraftTest(unittest.TestCase):
    def test_html_in_the_text_is_refused(self):
        with self.assertRaises(emi.Refused):
            emi.check_no_gaps("<p>Dear Michał Midzio,</p>\n<p>Best,<br>Reservations Team</p>")


if __name__ == "__main__":
    unittest.main()


class RepeatTest(unittest.TestCase):
    """Karen 26/12, "Emi vẫn chưa hoàn thành việc chase payment": Footprint 30821 (deadline 06/11), Victoria DMC
    30906 / 30907 (12/11) got one reminder each and then only "report to Karen" every day for six weeks."""
    NOW = datetime(2026, 11, 8, 9, 0, tzinfo=VN)  # deposit deadline 04/11 10:00 passed

    def st(self, drafted_at, count=1, draft="d1"):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.data["reminders"]["31-130127|deposit"] = {"draft_id": draft, "drafted_at": drafted_at, "count": count}
        return st

    def test_another_reminder_48_hours_after_the_last(self):
        r = due([row(5)], SentMail(), st=self.st("2026-11-05T02:00:00Z"), now=self.NOW)
        i = r["remind"][0]
        self.assertEqual((i["repeat"], i["amount"]), (2, 9000000))
        text = payments.render(r, self.NOW)
        self.assertIn("REPEAT 2 of 3", text)
        self.assertIn("--repeat", text)

    def test_not_before_48_hours(self):
        r = due([row(5)], SentMail(), st=self.st("2026-11-07T02:00:00Z"), now=self.NOW)
        self.assertEqual((r["remind"], len(r["overdue"])), ([], 1))

    def test_after_three_karen_decides(self):
        r = due([row(5)], SentMail(), st=self.st("2026-11-05T02:00:00Z", count=3), now=self.NOW)
        self.assertEqual((r["remind"], len(r["overdue"])), ([], 1))
        self.assertIn("all 3 reminders went: Karen decides", payments.render(r, self.NOW))

    def test_a_reminder_still_in_drafts_is_listed_not_doubled(self):
        r = due([row(5)], FakeMail(), st=self.st("2026-11-05T02:00:00Z"), now=self.NOW)
        self.assertEqual((r["remind"], r["overdue"], len(r["unsent"])), ([], [], 1))
        self.assertIn("REMINDER NOT SENT", payments.render(r, self.NOW))

    def test_a_denied_reminder_does_not_block_the_next(self):
        st = self.st("2026-11-05T02:00:00Z", draft="pending-7")
        st.data["reviews"]["7"] = {"draft_id": "pending-7", "status": "denied"}
        self.assertEqual(len(due([row(5)], FakeMail(), st=st, now=self.NOW)["remind"]), 1)

    def test_record_draft_counts(self):
        st = State(tempfile.mktemp(suffix="-state.json"))
        st.record_draft("d1", "31-130127", 5, "deposit_reminder")
        st.record_draft("d2", "31-130127", 5, "deposit_reminder")
        self.assertEqual(st.data["reminders"]["31-130127|deposit"]["count"], 2)

    def test_draft_reply_needs_repeat_and_48_hours(self):
        from types import SimpleNamespace
        st = self.st("2020-01-01T00:00:00Z")
        args = SimpleNamespace(kind="deposit_reminder", ref="31-130127", row="5", replaces="", repeat=False)
        with self.assertRaises(emi.Refused):
            emi.check_reminder(st, args)
        args.repeat = True
        emi.check_reminder(st, args)  # 48 h passed
        st.data["reminders"]["31-130127|deposit"]["count"] = 3
        with self.assertRaises(emi.Refused):
            emi.check_reminder(st, args)
        st = self.st(datetime.now(VN).isoformat())
        with self.assertRaises(emi.Refused):
            emi.check_reminder(st, args)


class EveryoneOwingTest(unittest.TestCase):
    """Karen 26/12 (via the dev, "cho cả các case khác đi"): Azart Technologies #32275 / #32371 (Direct, 132,200,000
    owed), Odeon #28600 and Pegas #27570 (backfill only) arrived 27–31/12 with nothing chased and no line at all."""

    def azart(self, **kw):
        base = dict(channel_type="Direct", company="Azart Technologies", booking_ref="AERA Rotation 14 (27/12–30/12)",
                    ezfolio_group_code="32275", arrival="27/12/2026", departure="30/12/2026", total_vnd="45000000",
                    COD="", company_email="crew@azart.example", **{"Remaining amount": "45000000"})
        return [row(3735, **{**base, **kw})]

    def test_direct_company_chased_three_days_before_arrival_by_new_email(self):
        mail = SentMail(sent_at=None, code="32275")
        self.assertEqual(due(self.azart(), mail, now=datetime(2026, 12, 23, 8, 0, tzinfo=VN))["remind"], [])
        r = due(self.azart(), mail, now=datetime(2026, 12, 24, 9, 0, tzinfo=VN))
        i = r["remind"][0]
        self.assertEqual((i["which"], i["amount"], i["deadline"]), ("balance", 45000000, "before check-in on 27/12/2026"))
        text = payments.render(r, datetime(2026, 12, 24, 9, 0, tzinfo=VN))
        self.assertIn("draft-new none crew@azart.example", text)
        self.assertIn("--kind balance_reminder", text)
        self.assertIn("DIRECT", text)

    def test_no_address_is_a_line_not_silence(self):
        r = due(self.azart(company_email=""), SentMail(sent_at=None, code="32275"),
                now=datetime(2026, 12, 24, 9, 0, tzinfo=VN))
        self.assertEqual(len(r["no_address"]), 1)
        self.assertIn("NOT CHASED, NO ADDRESS", payments.render(r, datetime(2026, 12, 24, 9, 0, tzinfo=VN)))

    def test_odeon_backfill_is_read_first_to_its_desk(self):
        rows = [row(1546, action="EXISTING BOOKING", received_at="05/11/2026 19:46", channel_type="Tour operator",
                    company="Công ty du lịch ODEON", booking_ref="1414479", ezfolio_group_code="28600",
                    arrival="29/12/2026", departure="04/01/2027", total_vnd="13455000", COD="",
                    **{"Remaining amount": ""})]
        now = datetime(2026, 12, 26, 9, 0, tzinfo=VN)
        r = due(rows, SentMail(sent_at=None, code="28600"), now=now)
        i = r["slip"][0]
        self.assertEqual((i["amount"], i["deadline"], i["passed"]), (13455000, "before 19/12/2026", True))
        text = payments.render(r, now)
        self.assertIn("BACKFILL", text)
        self.assertIn("draft-new none vietnamreservations@odeontours.com", text)
        self.assertIn("--cc vietnamaccounts@odeontours.com", text)

    def test_pegas_backfill_seven_days_before(self):
        rows = [row(1562, action="EXISTING BOOKING", received_at="05/11/2026 19:46", channel_type="Tour operator",
                    company="PEGAS TOURISTIK", booking_ref="27570", ezfolio_group_code="27570",
                    arrival="31/12/2026", departure="12/01/2027", total_vnd="26400000", COD="",
                    **{"Remaining amount": ""})]
        r = due(rows, SentMail(sent_at=None, code="27570"), now=datetime(2026, 12, 26, 9, 0, tzinfo=VN))
        i = r["slip"][0]
        self.assertEqual((i["party"], i["deadline"]), ("Pegas", "before 24/12/2026"))
        self.assertEqual(i["sent"]["to"], ["reservation.vtm@pegast.com"])

    def test_never_chased(self):
        now = datetime(2026, 12, 26, 9, 0, tzinfo=VN)
        for kw in (dict(channel_type="Tour operator", company="Anex", COD="Per ANEX contract"),
                   dict(channel_type="OTA", company="Booking.com"),
                   dict(channel_type="TA", company="Mytour"),
                   dict(channel_type="Direct", company="WALK-IN"),
                   dict(channel_type="Direct", company="Guest", COD="Paid in full at booking")):
            r = due([row(9, arrival="29/12/2026", departure="31/12/2026", company_email="x@y.example", **kw)],
                    SentMail(), now=now)
            self.assertEqual(sum(len(b) for b in r.values()), 0, kw)


class FreshTextTest(unittest.TestCase):
    """26/12: job 3's follow-ups to Victoria DMC / Asian Classic reused the first reminder's text files of 09/11."""

    def test_old_reminder_text_is_refused(self):
        import os
        import time
        from types import SimpleNamespace
        path = tempfile.mktemp(suffix=".txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("Dear Sir,")
        args = SimpleNamespace(kind="deposit_reminder", ref="31-130127", row="5", replaces="", repeat=False, body=path)
        emi.check_fresh_reminder_text(args)  # just written
        os.utime(path, (time.time() - 7 * 3600,) * 2)
        with self.assertRaises(emi.Refused):
            emi.check_fresh_reminder_text(args)

    def test_each_reminder_has_its_own_file(self):
        r = due([row(5)], FakeMail(), now=datetime(2026, 11, 4, 9, 0, tzinfo=VN))
        self.assertIn("emi-work/out/31-130127-deposit-20261104-r1.txt",
                      payments.render(r, datetime(2026, 11, 4, 9, 0, tzinfo=VN)))
