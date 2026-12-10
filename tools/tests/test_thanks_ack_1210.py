"""Karen 2026-12-08 (written then only in the host's AGENTS.md; code matched 2026-12-10): "simple thanks, receipt, or
acknowledgement messages with no booking confirmation, PDF, price, payment, or other substantive decision/action are
auto-sent and must not remain in Drafts" — broader than 22/11's one-line --kind thanks."""
import unittest

from tools import emi
from tools.graph_mail import thanks_refusal
from tools.tests.test_auto_send_1119 import ALL, AutoSendTest as Base

SIGN = "\n\nBest regards,\nReservations Team\nHAYA Hotel Phu Quoc, Trademark Collection by Wyndham\nsales@haya-hotels.com"
VI_SIGN = "\n\nTrân trọng,\nReservations Team\nHAYA Hotel Phu Quoc, Trademark Collection by Wyndham"
ACKS = [
    "Dear Anna,\n\nWe have received your email regarding booking 1471769. Thank you very much." + SIGN,
    "Dear Anna,\n\nWell noted, thank you for your confirmation." + SIGN,
    "Dear Anna,\n\nThank you for the rooming list for reservation OV613LLPX_11_1. Well noted." + SIGN,
    "Dear team,\n\nWe acknowledge receipt of your email for #31964, thank you." + SIGN,
    "Kính gửi anh/chị,\n\nKhách sạn đã ghi nhận thông tin mã đoàn 31964, xin cảm ơn anh/chị." + VI_SIGN,
    "Kính gửi anh/chị,\n\nKhách sạn đã nhận được email, cảm ơn anh/chị đã thông báo." + VI_SIGN,
]
NOT_ACKS = [
    "Dear Anna,\n\nWe have received your payment of 9,500,000 VND, thank you." + SIGN,  # amount, payment
    "Dear Anna,\n\nThank you, we have received 9500000." + SIGN,  # a bare number may be an amount
    "Dear Anna,\n\nWell noted. Please find attached the confirmation." + SIGN,  # a file, a confirmation
    "Dear Anna,\n\nWe confirm your booking #31964, thank you." + SIGN,  # our confirmation of a booking
    "Dear Anna,\n\nNoted, thank you. Your guests arrive on 23/12." + SIGN,  # a date
    "Dear Anna,\n\nReceived, thank you. Could you send the flight details?" + SIGN,  # a question / ask
    "Dear Anna,\n\nNoted, the room is available for those dates." + SIGN,  # availability
]


class AckTextTest(unittest.TestCase):
    def test_acknowledgements_pass(self):
        for text in ACKS:
            with self.subTest(text=text[:60]):
                self.assertEqual(thanks_refusal(text), "")

    def test_substance_refused(self):
        for text in NOT_ACKS:
            with self.subTest(text=text[:60]):
                self.assertNotEqual(thanks_refusal(text), "")


class AckAutoSendTest(Base):
    def setUp(self):
        super().setUp()
        self.env(ALL + ",thanks")

    def test_acknowledgement_is_sent(self):
        d = self.reply("thanks", ACKS[0], ref="", row_="")
        self.assertTrue(self.mail._meta(d["id"])["sent"])

    def test_holding_words_still_refused(self):
        text = "Dear Anna,\n\nWe have received your email, thank you. We will get back to you shortly." + SIGN
        with self.assertRaises(emi.Refused):
            self.reply("thanks", text, ref="", row_="")

    def test_a_file_is_refused(self):
        with self.assertRaises(emi.Refused) as e:
            emi.check_thanks(ACKS[0], ["confirmation.pdf"])
        self.assertIn("no file", str(e.exception))


if __name__ == "__main__":
    unittest.main()
