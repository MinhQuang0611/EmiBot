"""Long on Zalo, 02/12: Victoria GD0512 CHANGE rows 2924/2925 (30/11 14:51) and 3021/3022 (02/12 15:19) were written
from Karen's answer and the offer in Emi's own unsent drafts (#2228, #2378); no email came in at those minutes and the
agency had agreed to neither. Same day, Karen: no deposit received → cancellation charge 0 (Prestige DMC
PRT-10068803 / 02, CANCEL rows 3017/3018 written with 5,950,000 each)."""
import unittest

from tools import emi

STATE = [dict(action="CHANGE", booking_ref="GD0512", channel_type="TA", company="Victoria Tourism", _row=2850 + i,
              received_at="28/11/2026 11:18", arrival="05/12/2026", departure="08/12/2026", room_code=code,
              rooms=n, adults=str(2 * int(n)))
         for i, (code, n) in enumerate((("STD-TWN", "5"), ("STD", "6")))]


def change(**cells):
    rows = [dict(action="CHANGE", booking_ref="GD0512", received_at="02/12/2026 15:19", room_code="STD-TWN",
                 rooms="6", what_changed="5 Standard Double upgraded to 5 Deluxe Seaview"),
            dict(action="CHANGE", booking_ref="GD0512", received_at="02/12/2026 15:19", room_code="DLX-SV",
                 rooms="5", what_changed="5 Standard Double upgraded to 5 Deluxe Seaview")]
    return [dict(r, **cells) for r in rows]


class FakeMail:
    def __init__(self, *mails, broken=False):
        self.mails, self.broken, self.asked = mails, broken, []

    def received_between(self, start, end):
        self.asked.append((start, end))
        if self.broken:
            raise OSError("network down")
        return [m for m in self.mails if start <= m["receivedDateTime"] < end]


def mail_at(iso, sender="dieuhanh3@victoriatourism.com.vn"):
    return {"receivedDateTime": iso, "from": {"emailAddress": {"address": sender}}}


class ChangeNeedsEmailTest(unittest.TestCase):
    def test_no_email_that_minute_is_refused(self):
        # 02/12 15:19 VN = 08:19Z; the agency's emails were 14:46 and 15:20
        mail = FakeMail(mail_at("2026-12-02T07:46:10Z"), mail_at("2026-12-02T08:20:05Z"))
        with self.assertRaisesRegex(emi.Refused, "NO EMAIL BEHIND THIS CHANGE"):
            emi.check_change_has_email(change(), STATE, mail, own={"sales@haya-hotels.com"})
        self.assertEqual(mail.asked, [("2026-12-02T08:19:00Z", "2026-12-02T08:20:00Z")])

    def test_our_own_mail_does_not_count(self):
        mail = FakeMail(mail_at("2026-12-02T08:19:30Z", sender="sales@haya-hotels.com"))
        with self.assertRaisesRegex(emi.Refused, "NO EMAIL BEHIND THIS CHANGE"):
            emi.check_change_has_email(change(), STATE, mail, own={"sales@haya-hotels.com"})

    def test_the_agency_email_that_minute_passes(self):
        mail = FakeMail(mail_at("2026-12-02T08:19:30Z"))
        emi.check_change_has_email(change(), STATE, mail, own={"sales@haya-hotels.com"})

    def test_a_change_that_moves_nothing_passes_without_an_email(self):
        # Karen's own corrections (rows 3033/3034: cancellation charge 0), a name, a note: no rooms or dates moved
        mail = FakeMail()
        same = [dict(s, action="CHANGE", received_at="02/12/2026 17:24", what_changed="Cancellation charge 0")
                for s in STATE]
        emi.check_change_has_email(same, STATE, mail, own={"sales@haya-hotels.com"})
        self.assertEqual(mail.asked, [])

    def test_dates_or_rooms_moved(self):
        self.assertTrue(emi.moves_the_booking([dict(STATE[0], rooms="6"), STATE[1]], STATE))
        self.assertTrue(emi.moves_the_booking([dict(s, departure="09/12/2026") for s in STATE], STATE))
        self.assertTrue(emi.moves_the_booking([STATE[0]], STATE))  # a type left out
        self.assertFalse(emi.moves_the_booking([dict(s, guest_names="NGUYEN AN") for s in STATE], STATE))
        self.assertFalse(emi.moves_the_booking([dict(s, rooms="") for s in STATE], STATE))  # blank = carried

    def test_a_payment_passes(self):
        mail = FakeMail()
        emi.check_change_has_email(change(**{"Payment 1": "20000000"}), STATE, mail, own={"sales@haya-hotels.com"})
        self.assertEqual(mail.asked, [])

    def test_mail_not_readable_is_a_gap(self):
        lines = []
        emi.check_change_has_email(change(), STATE, FakeMail(broken=True), own={"sales@haya-hotels.com"},
                                   out=lines.append)
        self.assertTrue(lines[0].startswith("GAP: mail not readable"))


class NoDepositNoChargeTest(unittest.TestCase):
    BOOKING = [dict(action="NEW", booking_ref="PRT-10068803", channel_type="TA", company="Prestige DMC Vietnam",
                    room_code="STD", rooms="1", _row=2992)]

    def cancel(self, amount, **cells):
        return [dict(self.BOOKING[0], action="CANCEL", **{"Cancellation Amount": amount}, **cells)]

    def test_a_charge_with_nothing_paid_is_refused(self):
        with self.assertRaisesRegex(emi.Refused, "no deposit received"):
            emi.check_cancel_amount(self.cancel("5950000"), self.BOOKING)
        emi.check_cancel_amount(self.cancel("0"), self.BOOKING)

    def test_a_charge_with_a_deposit_passes(self):
        paid = [dict(self.BOOKING[0], **{"Payment 1": "20000000", "Payment 1 date + time": "06/11/2026 17:12"})]
        emi.check_cancel_amount(self.cancel("11400000"), paid)
        emi.check_cancel_amount(self.cancel("11400000", **{"Payment 1": "20000000"}), self.BOOKING)

    def test_ota_and_tour_operators_keep_their_terms(self):
        emi.check_cancel_amount(self.cancel("5950000", channel_type="OTA", company="Agoda"), self.BOOKING)
        emi.check_cancel_amount(self.cancel("5950000", channel_type="Tour operator", company="Pegas"), self.BOOKING)
        emi.check_cancel_amount(self.cancel("5950000", channel_type="TA", company="MG"), self.BOOKING)


if __name__ == "__main__":
    unittest.main()
