"""SharePoint's "has changed an anonymous access link" notice is not a voucher (dev, 2026-12-10).

09/12: haya@ sent five Odeon voucher links at 16:44, Emi read them at 16:55 (row 3336). At 19:04 sales@ forwarded
that email to Palma, SharePoint mailed a link-change notice per file, haya@ forwarded them to sales@; their links
(`:b:/r/` path, RevokeInvite) gave 403 and Emi told Telegram the vouchers couldn't be opened.
"""
import os
import tempfile
import unittest

from tools import auto_reply, emi
from tools.graph_mail import share_links
from tools.tests.test_tools import mail_with

SUBJECT = ('FW: HAYA Hotels Sales (sales@haya-hotels.com) has changed an anonymous access link to '
           '"hotelextranet.odeontours.com_Accommodation_HotelExtranet_PrintReservation_ID=8739853.pdf"')
OPEN = ("https://hayahotel-my.sharepoint.com/:b:/r/personal/haya_haya-hotels_com/Documents/%C4%90i%CC%81nh%20ke"
        "%CC%80m/x_ID=8739853.pdf?d=w01b92c90&csf=1&web=1")
ICON = "https://hayahotel-my.sharepoint.com/personal/haya_haya-hotels_com/_layouts/15/images/pdf.png"
REVOKE = ("https://hayahotel-my.sharepoint.com/personal/haya_haya-hotels_com/_layouts/15/RevokeInvite.aspx"
          "?invitation=anonymous&listId=b7116f29&itemId=01b92c90")
SHARE = "https://hayahotel-my.sharepoint.com/:b:/g/personal/haya_haya-hotels_com/IQCQLLkByDf_Q4jiitAH9nBJAbeIP64KXpEM0gSulAiGzFk"


class AlertSubjectTest(unittest.TestCase):
    def test_notice_is_closed_by_code_with_its_own_outcome(self):
        self.assertTrue(auto_reply.by_subject(SUBJECT))
        self.assertIn("SharePoint", auto_reply.outcome({"subject": SUBJECT}))
        self.assertTrue(auto_reply.outcome({"subject": SUBJECT}).startswith("NO REPLY: alert"))

    def test_voucher_email_and_real_share_are_not_alerts(self):
        for s in ("", "FW: Odeon voucher 8739853", "Karen shared a file with you"):
            self.assertFalse(auto_reply.by_subject(s), s)
        self.assertEqual(auto_reply.outcome({"subject": "Automatic reply: away"}), auto_reply.OUTCOME)


class FurnitureLinksTest(unittest.TestCase):
    def test_icon_and_revoke_page_are_not_files(self):
        text = f"[{ICON}] file <{OPEN}> Remove Access<{REVOKE}> shared <{SHARE}>"
        self.assertEqual(share_links(text), [OPEN, SHARE])


class ShowNoticeTest(unittest.TestCase):
    def test_show_does_not_open_a_notice_links(self):
        body = f"[{ICON}] Open<{OPEN}> Remove Access<{REVOKE}>"
        target = {"id": "m9", "conversationId": "c9"}
        thread = {"value": [
            {"id": "m9", "receivedDateTime": "2026-12-09T12:05:00Z", "subject": SUBJECT, "hasAttachments": False,
             "from": {"emailAddress": {"address": "haya@haya-hotels.com"}}, "body": {"content": body}}]}
        mail, http = mail_with([("GET", "/messages/m9/attachments", {"value": []}), ("GET", "/messages?", thread),
                                ("GET", "/messages/m9", target)])
        lines = []
        with tempfile.TemporaryDirectory() as d:
            emi.show(mail, "m9", work_dir=d, out=lines.append)
            self.assertFalse(os.path.exists(os.path.join(d, "m9")) and os.listdir(os.path.join(d, "m9")))
        text = "\n".join(lines)
        self.assertIn("[SharePoint sharing-link notice: not a voucher", text)
        self.assertNotIn("[link not opened", text)
        self.assertFalse(any("/shares/" in str(c) for c in getattr(http, "calls", [])))


if __name__ == "__main__":
    unittest.main()
