"""Karen 14/12 on Telegram: MyTour's '[MYTOUR PARTNER SOLUTION] Xác nhận phòng trống …' asks HAYA to accept or decline;
no intake row until 'Đơn phòng … thành công'. Emi said 'remembered', the rule went into the skills, and on 16/12 job 1
still wrote NEW rows 3644 (H7477598) and 3658 (H7484417) with an ota-note each: the code took the email for an OTA
booking notice, and done refuses such a notice without its rows."""
import unittest

from tools import emi
from tools.state import State

ASK = "[MYTOUR PARTNER SOLUTION] Xác nhận phòng trống H7484417"
SENDER = "noreply@mytour.vn"


class FakeMail:
    def __init__(self, *mails):
        self.mails = mails

    def received_between(self, start, end):
        return [m for m in self.mails if start <= m["receivedDateTime"] < end]


def mail_at(iso, subject, sender=SENDER):
    return {"receivedDateTime": iso, "subject": subject, "from": {"emailAddress": {"address": sender}}}


NEW = [dict(action="NEW", booking_ref="Mytour H7484417", company="Mytour", channel_type="OTA",
            received_at="16/12/2026 13:25", room_code="STD", rooms="1")]


class MytourAvailabilityTest(unittest.TestCase):
    def test_subject(self):
        self.assertTrue(emi.is_mytour_availability(ASK))
        self.assertTrue(emi.is_mytour_availability("RE: " + ASK))
        self.assertTrue(emi.is_mytour_availability("[MYTOUR PARTNER SOLUTION] Xac nhan phong trong H7477598"))
        self.assertFalse(emi.is_mytour_availability("[MYTOUR PARTNER SOLUTION] Đơn phòng H7484417 thành công"))

    def test_not_an_ota_booking_notice(self):
        self.assertFalse(emi.is_ota_notice(SENDER, ASK))
        self.assertTrue(emi.is_ota_notice(SENDER, "[MYTOUR PARTNER SOLUTION] Đơn phòng H7484417 thành công"))

    def test_new_row_from_the_request_is_refused(self):
        mail = FakeMail(mail_at("2026-12-16T06:25:20Z", ASK))  # 13:25 VN
        with self.assertRaisesRegex(emi.Refused, "MYTOUR AVAILABILITY REQUEST"):
            emi.check_not_mytour_availability(NEW, mail)

    def test_new_row_from_the_booked_email_passes(self):
        mail = FakeMail(mail_at("2026-12-16T06:25:20Z", "[MYTOUR PARTNER SOLUTION] Đơn phòng H7484417 thành công"))
        emi.check_not_mytour_availability(NEW, mail)

    def test_other_bookings_pass(self):
        mail = FakeMail(mail_at("2026-12-16T06:25:20Z", "New booking 92777EF004000", "noreply@synxis.com"))
        emi.check_not_mytour_availability(NEW, mail)
        emi.check_not_mytour_availability([dict(NEW[0], action="CHANGE")], FakeMail(mail_at("2026-12-16T06:25:20Z", ASK)))

    def test_done_takes_it_without_a_row_but_with_its_reply(self):
        st = State.__new__(State)
        st.data = {"reviews": {}, "questions": {}, "processed": {}}
        msg = {"subject": ASK, "from": {"emailAddress": {"address": SENDER}}}
        with self.assertRaisesRegex(emi.Refused, "NO REPLY DRAFTED"):
            emi.check_email_answered(st, "m1", "MYTOUR AVAILABILITY: no row", lambda: msg)
        st.data["reviews"]["3400"] = {"source": "m1", "kind": "reply", "status": "pending"}
        emi.check_email_answered(st, "m1", "MYTOUR AVAILABILITY: no row, #3400", lambda: msg)
        other = {"subject": "Booking H7484417", "from": {"emailAddress": {"address": SENDER}}}
        with self.assertRaisesRegex(emi.Refused, "NOT A MYTOUR AVAILABILITY REQUEST"):
            emi.check_email_answered(st, "m1", "MYTOUR AVAILABILITY: no row", lambda: other)


if __name__ == "__main__":
    unittest.main()
