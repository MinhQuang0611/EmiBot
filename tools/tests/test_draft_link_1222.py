"""dev, 2026-12-22: front office asks Sunny for an email; Emi drafts it and Sunny posts the draft's link (draft-link)."""
import unittest

from tools import emi, graph_mail, review


class FakeMail:
    def __init__(self, link="https://outlook.example/draft", error=None):
        self.link, self.error = link, error

    def draft_link(self, draft_id):
        if self.error:
            raise self.error
        return self.link


class FakeState:
    def __init__(self, draft_id="AAA"):
        self.data = {"reviews": {"7": {"draft_id": draft_id, "to": ["a@agency.com"], "status": "open"}}}

    def review(self, n):
        n = str(n).lstrip("#")
        if n not in self.data["reviews"]:
            raise KeyError(f"no draft #{n}")
        return n, self.data["reviews"][n]


class DraftLinkTest(unittest.TestCase):
    def test_prints_the_link(self):
        lines = []
        self.assertEqual(emi.draft_link(FakeMail(), FakeState(), "#7", out=lines.append), "https://outlook.example/draft")
        self.assertIn("https://outlook.example/draft", lines[0])

    def test_refusals(self):
        for mail, st, n in ((FakeMail(), FakeState(), "8"), (FakeMail(), FakeState(review.PENDING + "7"), "7"),
                            (FakeMail(link=""), FakeState(), "7"),
                            (FakeMail(error=PermissionError("no longer in Drafts")), FakeState(), "7")):
            with self.assertRaises(emi.Refused):
                emi.draft_link(mail, st, n, out=lambda *_: None)

    def test_graph_reads_only_an_own_draft(self):
        calls = []
        m = graph_mail.GraphMail.__new__(graph_mail.GraphMail)

        def call(method, path, **_):
            calls.append(method)
            return {"id": "AAA", "isDraft": True, "categories": [self.category], "webLink": "https://x"}
        m._call = call
        self.category = graph_mail.EMI_CATEGORY
        self.assertEqual(m.draft_link("AAA"), "https://x")
        self.assertEqual(set(calls), {"GET"})
        self.category = "someone else"
        with self.assertRaises(PermissionError):
            m.draft_link("AAA")


if __name__ == "__main__":
    unittest.main()
