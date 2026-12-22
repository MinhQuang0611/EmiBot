"""dev, 2026-12-22: staff ask Sunny for an email job, Emi does it (skills/sunny-mail-jobs.md). draft-attach takes #n."""
import os
import tempfile
import unittest

from tools import emi, review


class FakeMail:
    def __init__(self, there=True):
        self.there, self.added = there, []

    def get_draft(self, draft_id):
        return {"id": draft_id} if self.there else None

    def add_attachment(self, draft_id, name, data, content_type=None):
        self.added.append((draft_id, name, data, content_type))


class FakeState:
    def __init__(self, **over):
        self.r = {"draft_id": "AAA", "status": emi.REVIEW_OPEN, "attachments": [], "history": [], **over}
        self.data = {"reviews": {"7": self.r}}

    def review(self, n):
        if str(n) not in self.data["reviews"]:
            raise KeyError(f"no draft #{n}")
        return str(n), self.data["reviews"][str(n)]

    def review_by_draft(self, draft_id):
        return "7" if draft_id == self.r["draft_id"] else None

    def close_review(self, n, status, note=""):
        self.data["reviews"][n]["status"] = status


class DraftAttachNumberTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.pdf = os.path.join(self.dir.name, "conf.pdf")
        with open(self.pdf, "wb") as f:
            f.write(b"%PDF")

    def attach(self, mail, st, n):
        emi.draft_attach(mail, st, n, self.pdf, out=lambda *_: None)

    def test_number_or_id(self):
        for n in ("7", "#7", "AAA"):
            mail = FakeMail()
            self.attach(mail, FakeState(), n)
            self.assertEqual(mail.added, [("AAA", "conf.pdf", b"%PDF", "application/pdf")])

    def test_refusals_attach_nothing(self):
        for mail, st, n in ((FakeMail(), FakeState(), "8"), (FakeMail(), FakeState(status="denied"), "7"),
                            (FakeMail(), FakeState(awaiting_pdf=True), "7"),
                            (FakeMail(), FakeState(awaiting_invoice=True), "7"), (FakeMail(there=False), FakeState(), "7")):
            with self.assertRaises(emi.Refused):
                self.attach(mail, st, n)
            self.assertEqual(mail.added, [])

    def test_gone_draft_is_closed(self):
        st = FakeState()
        with self.assertRaises(emi.Refused):
            self.attach(FakeMail(there=False), st, "#7")
        self.assertEqual(st.r["status"], "gone")


if __name__ == "__main__":
    unittest.main()
