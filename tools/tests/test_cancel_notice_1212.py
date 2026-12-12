"""dev, 2026-12-12: a travel company cancels after paying part of the booking. The charge comes from the TA table
(cancel-fee → Cancellation Amount on the CANCEL rows) and accounting (chị Hải, accountant@palmahotel.vn) is told
in a cancel_notice (email-templates.md 4f) before the agency's cancellation reply."""
import os
import shutil
import tempfile
import unittest
from types import SimpleNamespace

from tools import emi, sim
from tools.graph_mail import ACCOUNTING
from tools.sim_mail import SimMail
from tools.state import State

SOURCE = "sim-01-new-1512"
REF = "TC-2840"


def row(action, received, amount="", paid="", code="DLX-SV", channel="TA", company="Travel Concierge", n=1):
    return {"_row": n, "action": action, "received_at": received, "booking_ref": REF, "channel_type": channel,
            "company": company, "room_code": code, "Payment 1": paid,
            "Payment 1 date + time": "10/12/2026 09:00" if paid else "", "Cancellation Amount": amount}


PAID = [row("NEW", "08/12/2026 10:00", n=1),
        row("CHANGE", "10/12/2026 09:00", paid="3000000", n=2),
        row("CANCEL", "12/12/2026 08:00", amount="1800000", n=3)]

NOTICE = ("Mã đoàn: #31900\n\nDear chị, Travel Concierge đã huỷ booking TC-2840.\n\n"
          "Đã thanh toán: 3,000,000 VNĐ\nPhí huỷ theo bảng giá TA: 1,800,000 VNĐ\n"
          "Chênh lệch (đã thu dư so với phí huỷ): 1,200,000 VNĐ\n\nTrân trọng,\nReservations team / HAYA Hotel Phu Quoc")
REPLY = ("Dear Ms. Lan,\n\nThank you for your email. We confirm that reservation No. TC-2840 has been cancelled in "
         "our system with a cancellation charge of VND 1,800,000.\n\nBest regards,\nReservations Team")


class FakeTelegram:
    def send(self, text, buttons=None, topic=None):
        return 1


class CancelNoticeTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        shutil.copytree(os.path.join(sim.scenario_dir("new-change-cancel"), "inbox"), os.path.join(self.dir, "inbox"))
        self.mail = SimMail(self.dir)
        self.st = State(os.path.join(self.dir, "state.json"))
        self.lines = []
        old = os.environ.pop("EMI_AUTO_SEND", None)
        self.addCleanup(lambda: old is not None and os.environ.__setitem__("EMI_AUTO_SEND", old))
        old_mode = os.environ.pop("EMI_DRAFT_MODE", None)
        self.addCleanup(lambda: old_mode is not None and os.environ.__setitem__("EMI_DRAFT_MODE", old_mode))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def body(self, text):
        path = os.path.join(self.dir, "body.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def notice(self, text=NOTICE, rows=PAID, to=ACCOUNTING, ref=REF):
        args = SimpleNamespace(message_id=SOURCE, to=to, body=self.body(text), kind=emi.CANCEL_NOTICE, ref=ref,
                               row="")
        return emi.draft_forward(self.mail, self.st, args, tg=FakeTelegram(), out=self.lines.append,
                                 rows=lambda: rows)

    def reply(self, rows=PAID):
        args = SimpleNamespace(message_id=SOURCE, body=self.body(REPLY), kind="cancellation", ref=REF, row="",
                               replaces="", to="", cc="", internal=False, sender_only=False, subject_suffix="")
        return emi.draft_reply(self.mail, self.st, args, tg=FakeTelegram(), out=self.lines.append,
                               rows=lambda: rows)

    def test_reply_waits_for_the_notice_to_accounting(self):
        with self.assertRaises(emi.Refused) as e:
            self.reply()
        self.assertIn("CANCEL NOTICE TO ACCOUNTING FIRST", str(e.exception))
        self.assertIn("3.000.000", str(e.exception))

    def test_notice_then_reply(self):
        d = self.notice()
        self.assertIsNotNone(self.mail.get_draft(d["id"]))
        self.assertFalse(self.mail._meta(d["id"]).get("sent"))  # a draft: a person sends it
        self.reply()

    def test_notice_must_carry_the_sheet_figures(self):
        with self.assertRaises(emi.Refused) as e:
            self.notice(NOTICE.replace("1,800,000", "1,500,000"))
        self.assertIn("1.800.000", str(e.exception))

    def test_notice_goes_to_accounting_alone(self):
        with self.assertRaises(emi.Refused):
            self.notice(to="haya@haya-hotels.com")

    def test_no_deposit_needs_no_notice(self):
        rows = [row("NEW", "08/12/2026 10:00"), row("CANCEL", "12/12/2026 08:00", amount="0")]
        with self.assertRaises(emi.Refused):
            self.notice(rows=rows)
        self.reply(rows)  # nothing paid: the reply goes as before

    def test_not_cancelled_yet_needs_the_cancel_rows_first(self):
        with self.assertRaises(emi.Refused):
            self.notice(rows=PAID[:2])

    def test_ota_cancellation_is_not_held(self):
        rows = [dict(r, channel_type="OTA", company="Agoda") for r in PAID]
        self.reply(rows)

    def test_free_cancellation_with_deposit_still_tells_accounting(self):
        rows = PAID[:2] + [row("CANCEL", "12/12/2026 08:00", amount="0", n=3)]
        with self.assertRaises(emi.Refused):
            self.reply(rows)
        self.notice("Mã đoàn: #31900\n\nĐã thanh toán: 3.000.000 VNĐ\nPhí huỷ: 0 VNĐ (huỷ miễn phí)\n"
                    "Chênh lệch: 3.000.000 VNĐ\n\nTrân trọng,\nReservations team", rows=rows)
        self.reply(rows)


if __name__ == "__main__":
    unittest.main()
