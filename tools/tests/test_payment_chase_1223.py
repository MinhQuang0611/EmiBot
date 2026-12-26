"""Karen 23/12, "Rất nhiều booking Emi không chase payment":
- RATG Asia DMC 32039 (22-25/12, 6,000,000): COD "Full payment before arrival …" put it under SHORT NOTICE ("Karen
  sets the date"), though the 11/12 confirmation said "full payment of VND 6,000,000 by 16:01 on 13/12/2026". Nobody
  chased it; a person sent a reminder on 22/12 16:11, the agency cancelled at 16:17.
- Odeon 30971 / 29981: never chased, though confirmation-replies.md says Odeon is (Karen 12/11, 100% before check-in);
  and their rows carry "due 15/12/2026" in Payment 1, whose digits read as 15,122,026 paid."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from tools import emi, payments
from tools.state import State
from tools.tests.test_payments import AGENCY, FakeMail, MAILBOX, SentMail, row

VN = timezone(timedelta(hours=7))


class TextMail(FakeMail):
    def __init__(self, body, **kw):
        super().__init__(**kw)
        self.body = body

    def get_message_bodies(self, message_id):
        full = super().get_message_bodies(message_id)
        full["body"] = {"content": f"Group code: #{self.code}<br>{self.body}"}
        return full


def due(rows, mail, now, st=None):
    return payments.due(rows, emi.booking_state, emi._parts, mail, st or State(tempfile.mktemp(suffix="-st.json")),
                        MAILBOX, now)


class FullPaymentTest(unittest.TestCase):
    ROWS = [row(3435, company="RATG Asia DMC", booking_ref="No ref – Palash Asarsa – 22/12/2026",
                ezfolio_group_code="32039", arrival="22/12/2026", departure="25/12/2026", total_vnd="6000000",
                **{"Remaining amount": ""}, COD="Full payment before arrival 22/12/2026 (arrival < 7 days)")]
    MAIL = dict(body="As check-in is within 7 days, please arrange full payment of VND 6,000,000 by 16:01 on "
                     "13/12/2026, Vietnam time (UTC+7).", sent_at="2026-12-11T15:32:00Z", code="32039")

    def test_the_deadline_the_confirmation_gave_is_chased(self):
        self.assertEqual(due(self.ROWS, TextMail(**self.MAIL), datetime(2026, 12, 13, 7, 0, tzinfo=VN))["remind"], [])
        r = due(self.ROWS, TextMail(**self.MAIL), datetime(2026, 12, 13, 8, 1, tzinfo=VN))
        i = r["remind"][0]
        self.assertEqual((i["which"], i["amount"], i["passed"]), ("deposit", 6000000, False))
        self.assertEqual(i["deadline"], "16:01 on 13/12/2026, Vietnam time (UTC+7)")
        self.assertEqual(r["short_notice"], [])
        self.assertIn("--kind deposit_reminder", payments.render(r, datetime(2026, 12, 13, 8, 1, tzinfo=VN)))

    def test_late_still_goes_once_then_overdue(self):
        st = State(tempfile.mktemp(suffix="-st.json"))
        r = due(self.ROWS, TextMail(**self.MAIL), datetime(2026, 12, 20, 9, 0, tzinfo=VN), st=st)
        self.assertTrue(r["remind"][0]["passed"])
        st.record_draft("d1", self.ROWS[0]["booking_ref"], 3435, "deposit_reminder")
        st.data["reminders"][f"{self.ROWS[0]['booking_ref']}|deposit"]["drafted_at"] = "2026-12-20T02:00:00Z"
        mail = TextMail(**self.MAIL)
        mail.get_draft = lambda _id: None  # it went
        r = due(self.ROWS, mail, datetime(2026, 12, 20, 10, 0, tzinfo=VN), st=st)
        self.assertEqual((r["remind"], len(r["overdue"])), ([], 1))

    def test_vietnamese_line(self):
        mail = TextMail("– Thanh toán 100% = 6.000.000 VND trước 16:01 ngày 13/12/2026 (giờ Việt Nam, UTC+7)",
                        sent_at="2026-12-11T15:32:00Z", code="32039")
        i = due(self.ROWS, mail, datetime(2026, 12, 13, 9, 0, tzinfo=VN))["remind"][0]
        self.assertEqual(i["deadline"], "16:01 on 13/12/2026, Vietnam time (UTC+7)")

    def test_no_line_in_the_mail_takes_48_hours_or_check_in_14h(self):
        rows = [dict(self.ROWS[0], arrival="14/12/2026")]
        mail = TextMail("Please find the confirmation attached.", sent_at="2026-12-12T13:00:00Z", code="32039")
        i = due(rows, mail, datetime(2026, 12, 13, 23, 0, tzinfo=VN))["remind"][0]  # 48 h = 14/12 20:00
        self.assertEqual(i["deadline"], "14:00 on 14/12/2026, Vietnam time (UTC+7)")

    def test_paid_in_full_is_not_chased(self):
        rows = [dict(self.ROWS[0], **{"Payment 1": "6000000", "Remaining amount": "0"})]
        self.assertEqual(due(rows, TextMail(**self.MAIL), datetime(2026, 12, 13, 9, 0, tzinfo=VN))["remind"], [])


class OdeonTest(unittest.TestCase):
    def rows(self, **kw):
        base = dict(channel_type="Tour operator", company="Odeon", booking_ref="OV613LLPX_11_1",
                    ezfolio_group_code="30971", arrival="25/12/2026", departure="07/01/2027", total_vnd="31815000",
                    COD="100% 10 days before check-in", **{"Payment 1": "due 15/12/2026", "Remaining amount": ""})
        return [row(1861, **{**base, **kw})]

    def mail(self):
        m = FakeMail(sent_at="2026-11-11T04:05:00Z", code="30971")
        m.get_message_bodies = lambda _id: {
            "body": {"content": "Group code: #30971"},
            "toRecipients": [{"emailAddress": {"address": "vietnamreservations@odeontours.com"}}],
            "ccRecipients": [{"emailAddress": {"address": "vietnamaccounts@odeontours.com"}}]}
        return m

    def test_a_date_in_payment_1_is_no_payment(self):
        self.assertEqual(payments.paid_cell("due 15/12/2026"), 0)
        self.assertEqual(payments.paid_cell("9,500,000"), 9500000)
        self.assertEqual(payments.paid_cell("9.500.000 VND"), 9500000)

    def test_odeon_chased_the_day_before_its_due_date(self):
        self.assertEqual(due(self.rows(), self.mail(), datetime(2026, 12, 14, 8, 0, tzinfo=VN))["remind"], [])
        r = due(self.rows(), self.mail(), datetime(2026, 12, 14, 9, 0, tzinfo=VN))
        i = r["remind"][0]
        self.assertEqual((i["which"], i["amount"], i["deadline"]), ("balance", 31815000, "before 15/12/2026"))
        text = payments.render(r, datetime(2026, 12, 14, 9, 0, tzinfo=VN))
        self.assertIn("ODEON", text)
        self.assertIn("--to vietnamreservations@odeontours.com --cc vietnamaccounts@odeontours.com", text)

    def test_odeon_paid_is_not_chased(self):
        rows = self.rows(**{"Payment 1": "31815000", "Remaining amount": "0"})
        self.assertEqual(due(rows, self.mail(), datetime(2026, 12, 20, 9, 0, tzinfo=VN))["remind"], [])

    def test_odeon_payment_advice_without_file_is_read_first(self):
        m = self.mail()
        m.extra = [{"id": "pay", "from": {"emailAddress": {"address": "vietnampayment@odeontours.com"}},
                    "sentDateTime": "2026-12-18T12:08:00Z", "hasAttachments": False}]
        r = due(self.rows(), m, datetime(2026, 12, 20, 9, 0, tzinfo=VN))
        self.assertEqual((r["remind"], [i["ref"] for i in r["slip"]]), ([], ["OV613LLPX_11_1"]))

    def test_other_tour_operators_chased_by_their_contract(self):
        # Karen 26/12 via the dev: every case, not only the one named. Pegas pays 100% 7 days before check-in
        rows = self.rows(company="Pegas", booking_ref="11143917")
        self.assertEqual(due(rows, self.mail(), datetime(2026, 12, 16, 8, 0, tzinfo=VN))["remind"], [])
        i = due(rows, self.mail(), datetime(2026, 12, 17, 9, 0, tzinfo=VN))["remind"][0]
        self.assertEqual((i["party"], i["deadline"], i["odeon"]), ("Pegas", "before 18/12/2026", False))


class ShortNoticeCodTest(unittest.TestCase):
    """RATG 32039's NEW row: received 11/12, arrival 22/12, COD 'Full payment … (arrival < 7 days)'."""

    def cod_errors(self, received, arrival):
        from tools import intake_schema as schema
        rec = {"action": "NEW", "channel_type": "TA", "received_at": received, "arrival": arrival,
               "COD": f"Full payment before arrival {arrival} (arrival < 7 days)"}
        return [e for e in schema.check_row(rec)[0] if e.startswith("COD:")]

    def test_more_than_7_days_away_is_refused(self):
        self.assertTrue(self.cod_errors("11/12/2026 14:56", "22/12/2026"))

    def test_inside_7_days_passes(self):
        self.assertEqual(self.cod_errors("18/12/2026 14:56", "22/12/2026"), [])


class SlipRowsTest(unittest.TestCase):
    """Odeon 18/12 19:08: forward-slip #3584 sent, email done, no CHANGE row for any of its groups."""
    TEXT = ("Invoice date | Hotel invoice | voucher | amount\n01/12 | 1389689 / group 27813 | 25,320,000\n"
            "01/12 | HAYA-29981 | 716532 | 18,810,000\n01/12 | HAYA-30971 | 31,815,000")

    def st(self):
        st = State(tempfile.mktemp(suffix="-st.json"))
        st.open_review("d", how="forward", source="m1", reply_all=False, kind="forward", ref="Odeon payment",
                       row=0, to=["accountant@palmahotel.vn"], cc=[], bcc=[], to_override=False, subject="FW",
                       text="x", attachments=[], files=[])
        return st

    def check(self, st, rows, outcome="Odeon payment detail forwarded #3584"):
        emi.check_slip_rows(st, "m1", outcome, lambda: self.TEXT, lambda: rows, out=lambda *_: None)

    def test_no_payment_rows_is_refused(self):
        with self.assertRaisesRegex(emi.Refused, "SLIP NOT ON THE SHEET: group\\(s\\) #27813, #29981, #30971"):
            self.check(self.st(), [{"ezfolio_group_code": "30971", "Payment 1": "due 15/12/2026"}])

    def test_payment_rows_or_named_codes_pass(self):
        rows = [{"ezfolio_group_code": c, "Payment 1": "18810000"} for c in ("29981", "30971")]
        self.check(self.st(), rows, outcome="forwarded #3584; 27813 backfill booking, paid 25,320,000 of 27,590,000 "
                                            "noted, CHANGE refused")
        self.check(self.st(), rows + [{"Group code": "#27813", "Payment 1": "25,320,000"}])

    def test_not_a_slip_forward_is_not_checked(self):
        self.check(State(tempfile.mktemp(suffix="-st.json")), [])


if __name__ == "__main__":
    unittest.main()


class PaidInOurMailTest(unittest.TestCase):
    """INTERLUX 32162: card charged 17/12 22:10, sales@ said so at 23:16, no row got Payment 1 → listed OVERDUE."""
    ROWS = [row(3602, company="INTERLUX Travel", booking_ref="INTERLUX-02-06MAR2027", ezfolio_group_code="32162",
                arrival="02/03/2027", departure="06/03/2027", total_vnd="65400000", **{"Remaining amount": ""})]

    class Mail(FakeMail):
        def __init__(self, said):
            super().__init__(sent_at="2026-12-15T09:00:00Z", code="32162")
            self.said = said

        def search(self, text, top=10):
            hits = super().search(text, top)
            if text == self.code:
                hits.append({"id": "ours", "from": {"emailAddress": {"address": MAILBOX}},
                             "sentDateTime": "2026-12-17T16:16:00Z", "hasAttachments": True})
            return hits

        def get_message_bodies(self, message_id):
            full = super().get_message_bodies(message_id)
            if message_id == "ours":
                full["body"] = {"content": f"Group code: #32162<br>{self.said}<br>From: Inna<br>please charge"}
            return full

    NOW = datetime(2026, 12, 23, 9, 0, tzinfo=VN)

    def test_our_charge_mail_is_paid_not_overdue(self):
        st = State(tempfile.mktemp(suffix="-st.json"))
        st.record_draft("d1", "INTERLUX-02-06MAR2027", 3602, "deposit_reminder")
        mail = self.Mail("We have received the card authorization and successfully completed the charge.")
        r = due(self.ROWS, mail, self.NOW, st=st)
        self.assertEqual((r["overdue"], r["remind"], len(r["paid_no_row"])), ([], [], 1))
        self.assertIn("PAID IN OUR OWN MAIL, NO ROW", payments.render(r, self.NOW))

    def test_vietnamese_and_no_reminder_either(self):
        r = due(self.ROWS, self.Mail("Khách sạn đã nhận được thanh toán cọc của quý công ty."), self.NOW)
        self.assertEqual((r["remind"], len(r["paid_no_row"])), ([], 1))

    def test_the_agency_asking_us_to_charge_is_not_paid(self):
        st = State(tempfile.mktemp(suffix="-st.json"))
        st.record_draft("d1", "INTERLUX-02-06MAR2027", 3602, "deposit_reminder")
        st.data["reminders"]["INTERLUX-02-06MAR2027|deposit"]["drafted_at"] = "2026-12-22T09:00:00Z"
        mail = self.Mail("Thank you for resending the card authorisation.")
        mail.get_draft = lambda _id: None
        r = due(self.ROWS, mail, self.NOW, st=st)
        self.assertEqual((len(r["overdue"]), r["paid_no_row"]), (1, []))
