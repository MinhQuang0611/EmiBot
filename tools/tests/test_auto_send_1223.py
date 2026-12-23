"""Auto-send widened, dev 2026-12-23, Google Doc "HAYA PALMA - Emails to send automatically" (approved, added to the
list): the guest's arrival time noted (arrival_note), a guest name change noted (name_change), a booking re-confirmed
with its group code (reconfirm), and the VAT invoice asked of the company accountant (vat_request, a forward). Each
says only what the intake sheet holds; anything more is refused or held for a person."""
import os
import unittest
from types import SimpleNamespace

from tools import emi
from tools.graph_mail import auto_send_refusal
from tools.tests.test_auto_send_1119 import ALL, AutoSendTest as Base

ENV = ALL + ",arrival_note,name_change,reconfirm,vat_request"
REF = "TEST-1512"


def r(n, action="NEW", at="20/12/2026 10:00", **kw):
    row = {"_row": n, "action": action, "booking_ref": REF, "channel_type": "TA", "received_at": at,
           "guest_names": "Ivan Petrov; Anna Petrova", "arrival": "05/01/2027", "departure": "09/01/2027"}
    row.update(kw)
    return row


ARRIVAL = ("Dear Mr. Petrov,\n\nThank you for your message.\n\nWe have noted your arrival at around 16:30 on "
           "05/01/2027. Check-in time is from 14:00, so your room will be ready for you on arrival.\n\n"
           "Best regards,\nReservations Team")
NAMES = ("Dear Travel Concierge team,\n\nThank you for your email. We have noted the guest name change for booking "
         "TEST-1512. The guests are now: Ivan Petrov, Anna Petrova.\n\nBest regards,\nReservations Team")
RECONFIRM = ("Dear Travel Concierge team,\n\nThank you for your email. We confirm that the following reservation is "
             "held in our system as Definite:\n\nHotel group code: #31579\nYour reference: TEST-1512\n"
             "Guest(s): Ivan Petrov, Anna Petrova\nStay: 05/01/2027 – 09/01/2027 (4 nights)\n\n"
             "We look forward to welcoming the guests.\n\nBest regards,\nReservations Team")
VAT = ("Mã đoàn: #31579\nĐại lý: Travel Concierge\nYêu cầu: xuất hoá đơn VAT cho khách\nCông ty: CÔNG TY TNHH ABC\n"
       "MST: 0312345678\nĐịa chỉ: 12 Lê Lợi, Q1, TP HCM\nEmail nhận hoá đơn: ketoan@abc.vn")


class AutoSend1223Test(Base):
    def setUp(self):
        super().setUp()
        self.env(ENV)
        self.rows = []

    def reply(self, kind, text, ref=REF, row_="52"):
        orig = emi.draft_reply

        def with_rows(mail, st, args, tg=None, out=print):
            return orig(mail, st, args, tg=tg, out=out, rows=lambda: list(self.rows))
        emi.draft_reply = with_rows
        try:
            return super().reply(kind, text, ref=ref, row_=row_)
        finally:
            emi.draft_reply = orig

    def forward(self, text, to="accountant@palmahotel.vn", ref=REF):
        path = os.path.join(self.dir, "fw.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        args = SimpleNamespace(message_id="sim-01-new-1512", to=to, body=path, kind="vat_request", ref=ref, row="")
        return emi.draft_forward(self.mail, self.st, args, tg=self.tg, out=self.lines.append,
                                 rows=lambda: list(self.rows))

    def sent(self, d):
        return bool(self.mail._meta(d["id"]).get("sent"))

    # arrival_note
    def test_arrival_time_on_the_row_is_sent(self):
        self.rows = [r(1), r(2, "CHANGE", "21/12/2026 09:00", arrival_time="16:30 VN123")]
        self.assertTrue(self.sent(self.reply("arrival_note", ARRIVAL)))
        self.assertIn("Đã gửi ghi nhận giờ đến", self.tg.sent[-1][0])

    def test_arrival_note_without_the_row_or_with_another_time_or_extras_is_refused(self):
        self.rows = [r(1)]
        with self.assertRaises(emi.Refused):  # no arrival_time on the row yet
            self.reply("arrival_note", ARRIVAL)
        self.rows = [r(1, arrival_time="18:00")]
        with self.assertRaises(emi.Refused):  # 16:30 in the text, 18:00 on the row
            self.reply("arrival_note", ARRIVAL)
        self.rows = [r(1, arrival_time="16:30")]
        for extra in ("The front office has been informed.", "Airport pick-up is 200,000 VND.", "Is that right?"):
            with self.assertRaises(emi.Refused, msg=extra):
                self.reply("arrival_note", ARRIVAL.replace("Best regards", extra + "\n\nBest regards"))

    def test_a_check_line_holds_it(self):
        self.rows = [r(1, arrival_time="16:30")]
        d = self.reply("arrival_note", "[CHECK BEFORE SENDING: date]\n\n" + ARRIVAL)
        self.assertFalse(self.sent(d))

    # name_change
    def test_name_change_with_its_change_row_is_sent(self):
        self.rows = [r(1, guest_names="TBA"), r(2, "CHANGE", "21/12/2026 09:00", what_changed="Guest names TBA → "
                                                                                              "Ivan Petrov; Anna Petrova")]
        self.assertTrue(self.sent(self.reply("name_change", NAMES)))

    def test_name_change_refused_without_change_row_missing_name_or_confirm(self):
        self.rows = [r(1)]
        with self.assertRaises(emi.Refused):
            self.reply("name_change", NAMES)
        self.rows = [r(1), r(2, "CHANGE", "21/12/2026 09:00", what_changed="Guest names changed")]
        with self.assertRaises(emi.Refused):
            self.reply("name_change", NAMES.replace(", Anna Petrova", ""))
        with self.assertRaises(emi.Refused):
            self.reply("name_change", NAMES.replace("We have noted", "We confirm"))

    # reconfirm
    def test_reconfirm_with_group_code_and_dates_is_sent(self):
        self.rows = [r(1, ezfolio_group_code="31579", pdf_link="https://x")]
        self.assertTrue(self.sent(self.reply("reconfirm", RECONFIRM)))

    def test_reconfirm_refused_unbuilt_wrong_dates_or_amount(self):
        self.rows = [r(1)]
        with self.assertRaises(emi.Refused):  # no group code yet
            self.reply("reconfirm", RECONFIRM)
        self.rows = [r(1, ezfolio_group_code="31579")]
        with self.assertRaises(emi.Refused):
            self.reply("reconfirm", RECONFIRM.replace("09/01/2027", "10/01/2027"))
        with self.assertRaises(emi.Refused):
            self.reply("reconfirm", RECONFIRM.replace("#31579", "#31580"))
        with self.assertRaises(emi.Refused):
            self.reply("reconfirm", RECONFIRM.replace("(4 nights)", "(4 nights), total 12,400,000 VND"))
        self.rows = [r(1, ezfolio_group_code="31579"), r(2, "CANCEL", "22/12/2026 08:00")]
        with self.assertRaises(emi.Refused):
            self.reply("reconfirm", RECONFIRM)

    # vat_request
    def test_vat_request_to_the_accountant_is_sent(self):
        self.rows = [r(1, ezfolio_group_code="31579")]
        d = self.forward(VAT)
        self.assertTrue(self.sent(d))
        self.assertIn("Đã nhờ kế toán xuất VAT", self.tg.sent[-1][0])

    def test_vat_request_refused_ota_no_tax_code_wrong_address_or_group(self):
        self.rows = [r(1, ezfolio_group_code="31579", channel_type="OTA")]
        with self.assertRaises(emi.Refused):
            self.forward(VAT)
        self.rows = [r(1, ezfolio_group_code="31579")]
        with self.assertRaises(emi.Refused):
            self.forward(VAT.replace("0312345678", "chưa có"))
        with self.assertRaises(emi.Refused):
            self.forward(VAT, to="someone@abc.vn")
        with self.assertRaises(emi.Refused):
            self.forward(VAT.replace("#31579", "#31000"))

    def test_kinds_off_the_flag_stay_drafts(self):
        self.env(ALL)
        self.rows = [r(1, ezfolio_group_code="31579")]
        self.assertFalse(self.sent(self.reply("reconfirm", RECONFIRM)))


class VatRefusalTest(unittest.TestCase):
    def test_vat_request_goes_to_one_accounting_address_alone(self):
        self.assertEqual(auto_send_refusal("vat_request", ["accountant@palmahotel.vn"], [], [], "MST"), "")
        self.assertEqual(auto_send_refusal("vat_request", ["ctyphuongnguyenpq.kt@gmail.com"], [], [], "MST"), "")
        self.assertIn("alone", auto_send_refusal("vat_request", ["accountant@palmahotel.vn"], ["a@b.c"], [], "MST"))
        self.assertIn("alone", auto_send_refusal("vat_request", ["haya@haya-hotels.com"], [], [], "MST"))
        # the other new kinds never go to our own staff
        self.assertIn("own", auto_send_refusal("reconfirm", ["haya@haya-hotels.com"], [], [], "Dear"))


if __name__ == "__main__":
    unittest.main()
