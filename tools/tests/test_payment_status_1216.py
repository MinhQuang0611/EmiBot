"""Payment status of next 7 days' arrivals (dev, 2026-12-16): Sunny writes the .xlsx and latest.json in
$HAYA_SHARED_DIR/payment-status each morning; `payment-status` emails today's file to sales@ alone, once a day, and sends it
itself when EMI_AUTO_SEND names payment_status."""
import json
import os
from datetime import date
from unittest import mock

from tools import emi, review
from tools import stop_sales as ss
from tools.graph_mail import PAYMENT_STATUS_TO, auto_send_refusal
from tools.tests.test_replies import Base

TODAY = date(2026, 12, 17)
XLSX_BYTES = b"PK\x03\x04 payment status"
NAME = "HAYA_arrivals_17-23Dec_payment.xlsx"


class PaymentStatusTest(Base):
    def setUp(self):
        super().setUp()
        p = mock.patch.object(emi, "_today_vn", lambda: TODAY)
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.dict(os.environ, {"EMI_AUTO_SEND": ""})
        p.start()
        self.addCleanup(p.stop)
        self.folder = os.path.join(self.work, "payment-status")
        os.makedirs(self.folder)

    def sunny(self, made_at="2026-12-17 08:00", test=False, name=NAME, write=True):
        meta = {"file": f"/data/shared/payment-status/{name}", "name": name, "from": "17/12/2026", "to": "23/12/2026",
                "n": 87, "count": {"Prepaid via OTA/B2B": 57, "Pay at hotel": 8, "Unpaid": 8}, "made_at": made_at, "test": test}
        with open(os.path.join(self.folder, "latest.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f)
        if write:
            with open(os.path.join(self.folder, os.path.basename(name)), "wb") as f:
                f.write(XLSX_BYTES)

    def run_it(self, tg=None):
        meta, why = emi.load_payment_status(self.folder, today=TODAY)
        self.assertEqual(why, "")
        return emi.run_payment_status(self.mail, self.st, tg, meta, out=self.lines.append)

    def drafts(self):
        return [r for r in self.st.data["reviews"].values() if r["kind"] == "payment_status"]

    def test_today_s_file_goes_to_sales_alone_with_the_xlsx(self):
        self.sunny()
        self.run_it()
        d = self.drafts()[0]
        self.assertEqual(d["to"], [PAYMENT_STATUS_TO])
        self.assertEqual(d["cc"], [])
        self.assertEqual(d["attachments"], [NAME])
        meta = self.mail._meta(d["draft_id"])
        self.assertEqual(meta["attachments"][0]["contentType"], ss.XLSX)
        self.assertIn("17/12/2026 – 23/12/2026 (87 bookings)", d["text"])
        self.assertIn("- Pay at hotel: 8", d["text"])
        self.assertEqual(self.st.data["payment_status_report"]["file"], NAME)

    def test_once_a_day(self):
        self.sunny()
        self.run_it()
        self.run_it()
        self.assertEqual(len(self.drafts()), 1)
        self.assertTrue(any("already emailed today" in x for x in self.lines))

    def test_yesterday_s_or_a_test_file_is_not_sent(self):
        self.sunny(made_at="2026-12-16 08:00")
        meta, why = emi.load_payment_status(self.folder, today=TODAY)
        self.assertIsNone(meta)
        self.assertIn("not today", why)
        self.sunny(test=True)
        self.assertIsNone(emi.load_payment_status(self.folder, today=TODAY)[0])

    def test_missing_file_or_folder(self):
        self.assertIn("not found", emi.load_payment_status(os.path.join(self.work, "nope"), today=TODAY)[1])
        self.sunny(write=False)
        self.assertIn("not readable", emi.load_payment_status(self.folder, today=TODAY)[1])

    def test_latest_json_cannot_point_outside_the_folder(self):
        self.sunny(name="../../secret.xlsx", write=False)
        with open(os.path.join(self.folder, "secret.xlsx"), "wb") as f:
            f.write(XLSX_BYTES)
        meta, _ = emi.load_payment_status(self.folder, today=TODAY)
        self.assertEqual(meta["name"], "secret.xlsx")          # read from inside the folder only

    def test_auto_send_when_named(self):
        self.sunny()
        with mock.patch.dict(os.environ, {"EMI_AUTO_SEND": "payment_status"}):
            self.run_it()
        r = self.drafts()[0]
        self.assertEqual(r["status"], "sent")
        self.assertTrue(self.mail._meta(r["draft_id"])["sent"])

    def test_not_named_stays_a_draft(self):
        self.sunny()
        with mock.patch.dict(os.environ, {"EMI_AUTO_SEND": "stop_sales"}):
            self.run_it()
        self.assertFalse(self.mail._meta(self.drafts()[0]["draft_id"]).get("sent"))

    def test_telegram_mode_without_auto_waits_for_accept(self):
        self.sunny()
        tg = mock.Mock()
        tg.send.return_value = 7
        with mock.patch.dict(os.environ, {"EMI_DRAFT_MODE": "telegram"}):
            self.run_it(tg=tg)
        self.assertTrue(self.drafts()[0]["draft_id"].startswith(review.PENDING))

    def test_file_that_will_not_attach_takes_the_draft_back_out(self):
        self.sunny()
        with mock.patch.object(self.mail, "add_attachment", side_effect=OSError("boom")), self.assertRaises(OSError):
            self.run_it()
        self.assertIsNone(self.mail.get_draft("sim-draft-001"))
        self.assertIsNone(self.st.data.get("payment_status_report"))


class RefusalTest(Base):
    def test_payment_status_only_to_sales(self):
        self.assertEqual(auto_send_refusal("payment_status", [PAYMENT_STATUS_TO], [], [], "x"), "")
        self.assertIn("alone", auto_send_refusal("payment_status", ["guest@example.com"], [], [], "x"))
        self.assertIn("alone", auto_send_refusal("payment_status", [PAYMENT_STATUS_TO], ["haya@haya-hotels.com"], [], "x"))
        self.assertIn("alone", auto_send_refusal("payment_status", [PAYMENT_STATUS_TO], [], ["a@b.c"], "x"))
