"""Dev, 2026-12-18 (Odeon 1244511, group 32288 built, draft still "DO NOT SEND UNTIL PDF IS ATTACHED": "đã nói suốt là
toàn phải nhắc Emi check lại PDF attach"): the 15-minute confirmation check puts the PDF on by itself, no model."""
import os
from datetime import datetime, timezone
from unittest import mock

from tools import config, emi, precheck
from tools.graph_mail import DO_NOT_SEND
from tools.tests.test_confirmation_before_pdf_1107 import BUILT, PEGAS, BeforePdfTest, FakeSheet


class AutoAttachTest(BeforePdfTest):
    def run_check(self, sheet):
        with mock.patch.object(config, "state", return_value=self.st), \
                mock.patch.object(config, "state_path", return_value=self.st.path), \
                mock.patch.object(config, "telegram", return_value=None), \
                mock.patch.object(emi, "pdf_fetch", self.fake_pdf):
            return precheck.auto_attach(self.mail, sheet)

    def test_built_booking_gets_its_pdf_without_job_2(self):
        n = self.draft()
        self.assertEqual(self.run_check(FakeSheet({**PEGAS, **BUILT})), [n])
        self.assertNotIn(DO_NOT_SEND, self.html[0])
        self.assertIn("#30901", self.html[0])
        self.assertEqual(self.st.awaiting_pdf(), {})
        self.assertTrue(os.path.exists(self.st.path))

    def test_not_built_left_waiting_quietly(self):
        n = self.draft()
        self.assertEqual(self.run_check(FakeSheet(PEGAS)), [])
        self.assertTrue(self.st.data["reviews"][n]["awaiting_pdf"])
        self.assertIn(DO_NOT_SEND, self.html[0])

    def test_cancelled_booking_not_attached(self):
        self.draft()
        cancel = {**PEGAS, **BUILT, "action": "CANCEL", "_row": 1600}
        self.assertEqual(self.run_check(FakeSheet({**PEGAS, **BUILT}, cancel)), [])


class StuckOrphanTest(BeforePdfTest):
    def drafts(self, *items):
        deleted, sent = [], []
        tg = mock.Mock()
        tg.send.side_effect = lambda text, **k: sent.append(text)
        with mock.patch.object(config, "state", return_value=self.st), \
                mock.patch.object(config, "state_path", return_value=self.st.path), \
                mock.patch.object(config, "telegram", return_value=tg), \
                mock.patch.object(self.mail, "list_drafts", return_value=list(items)), \
                mock.patch.object(self.mail, "delete_draft", side_effect=deleted.append):
            precheck.drop_stuck_orphans(self.mail, now=datetime(2026, 12, 18, 8, 30, tzinfo=timezone.utc))
        return deleted, sent

    def test_untracked_do_not_send_draft_removed(self):  # Odeon 1244511, 16/12 22:01
        old = {"id": "o1", "subject": "Odeon Reservation confirmation 1244511", "createdDateTime": "2026-12-16T15:01:00Z",
               "bodyPreview": DO_NOT_SEND + " Dear Odeon Tours Vietnam Reservations Team,"}
        deleted, sent = self.drafts(old)
        self.assertEqual(deleted, ["o1"])
        self.assertIn("1244511", sent[0])

    def test_tracked_recent_or_plain_drafts_kept(self):
        self.draft()  # d1, awaiting its PDF
        tracked = {"id": "d1", "subject": "RE: New reservation", "createdDateTime": "2026-12-16T15:01:00Z",
                   "bodyPreview": DO_NOT_SEND}
        recent = {"id": "r1", "subject": "x", "createdDateTime": "2026-12-18T08:00:00Z", "bodyPreview": DO_NOT_SEND}
        plain = {"id": "p1", "subject": "y", "createdDateTime": "2026-12-16T15:01:00Z",
                 "bodyPreview": "Dear team, thank you"}
        deleted, _ = self.drafts(tracked, recent, plain)
        self.assertEqual(deleted, [])


class DraftDiffersTest(BeforePdfTest):
    def test_dates_and_total_checked(self):
        from tools.tests.test_confirmation_before_pdf_1107 import BODY
        state = [{**PEGAS, **BUILT}]
        self.assertEqual(precheck.draft_differs(BODY, state), [])
        moved = [{**PEGAS, **BUILT, "departure": "20/01/2027"}]
        self.assertIn("departure 20/01/2027", precheck.draft_differs(BODY, moved)[0])
        priced = BODY.replace("Meal plan: HB", "Total: 25,150,000 VND")
        self.assertIn("total 24,150,000", precheck.draft_differs(priced, state)[0])
        self.assertEqual(precheck.draft_differs(priced.replace("25,150,000", "24.150.000"), state), [])

    def test_changed_booking_not_auto_attached(self):
        n = self.draft()
        sheet = FakeSheet({**PEGAS, **BUILT, "departure": "20/01/2027"})
        with mock.patch.object(config, "state", return_value=self.st), \
                mock.patch.object(config, "state_path", return_value=self.st.path), \
                mock.patch.object(config, "telegram", return_value=None), \
                mock.patch.object(emi, "pdf_fetch", self.fake_pdf):
            self.assertEqual(precheck.auto_attach(self.mail, sheet), [])
        self.assertTrue(self.st.data["reviews"][n]["awaiting_pdf"])
