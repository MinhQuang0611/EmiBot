"""Outlook access for sales@haya-hotels.com through Microsoft Graph.

Emi drafts (AGENTS.md rule 1); `_call` refuses any Graph endpoint that sends, so a prompt can't talk its way into
sending. Two exceptions, both needing Karen's sign-in with Mail.Send (`tools.acceptance mail-login-start --send`;
the ordinary sign-in is Mail.ReadWrite only):
- `send_slip_forward`: a payment slip forwarded to accounting, to that one address and nobody else (dev,
  2026-11-04), with EMI_SEND_SLIPS=1.
- `send_auto_draft`: one of AUTO_KINDS (Karen, 2026-11-19, the auto-send list), with that kind named in
  EMI_AUTO_SEND. Payment reminders and pick-up replies to the guest or agency, the OTA intake note to front office.
"""
import base64
import html
import json
import os
import re
import time
import urllib.parse

from . import httpjson

GRAPH = "https://graph.microsoft.com/v1.0"
EMI_CATEGORY = "Emi"
APPROVED_CATEGORY = "Emi approved"  # a person pressed Accept on Telegram; still a draft until someone sends it
# A draft whose first line asks the sender to check something (AGENTS.md rule 9) is never sent by Emi.
CHECK_LINE = "[CHECK BEFORE SENDING"
# A confirmation drafted before the build tool's PDF exists (dev, 2026-11-07): this first line, bold red, until
# confirmation-attach puts the PDF on and takes the line off. Never sent with it.
DO_NOT_SEND = "[DO NOT SEND UNTIL PDF IS ATTACHED]"
# Odeon's confirmation carries our proforma invoice too, and a person still makes that PDF (dev, 2026-11-09, Odeon
# 4801957: built 08/11 23:55, draft #652 waited all day "chờ invoice" with no PDF on it). The EZFOLIO PDF goes on as
# soon as it exists; this line takes DO_NOT_SEND's place until the invoice is on too.
NO_INVOICE = "[DO NOT SEND UNTIL INVOICE IS ATTACHED]"
STOP_LINES = (DO_NOT_SEND, NO_INVOICE)
RED_LINES = (CHECK_LINE, DO_NOT_SEND[:-1], NO_INVOICE[:-1])
# The only address Emi may send to, and only a payment slip (send_slip_forward).
ACCOUNTING = "accountant@palmahotel.vn"
FRONT_OFFICE = "haya@haya-hotels.com"
# Drafts Emi may send itself (Karen, 2026-11-19: "Các email được auto send, không cần phải chị Karen duyệt"), each only
# when named in EMI_AUTO_SEND. The OTA intake note goes to front office alone; the others to the guest or agency.
# dev, 2026-11-21: "Email của khách - họ hỏi booking của mình đã nhận được chưa thì cũng cho auto gửi nếu đã có trong
# intake sheet rồi" (booking_status) and the cancellation reply once its CANCEL rows are on the sheet (cancellation).
# dev, 2026-11-21: Long's stop-sale chart to the partners (Karen's list item 2), Bcc to stop_sales.RECIPIENTS only.
# dev, 2026-11-22 (reply to Trip.com Lodging Support on the stop-sale thread, "Thank you for your email. We look
# forward to welcoming your guests."): "Email đơn giản cảm ơn Khách thì ko cần phải duyệt. Được auto gửi" (thanks).
# dev, 2026-12-23, Google Doc "HAYA PALMA - Emails to send automatically" (approved, added to the list): the guest's
# arrival time noted (arrival_note), the VAT invoice asked of the company accountant (vat_request, a forward), a guest
# name change noted (name_change), a booking re-confirmed with its group code (reconfirm). The doc's OTA note,
# thank-you and free-cancellation items were already here (ota_note, thanks, cancellation).
AUTO_KINDS = ("deposit_reminder", "balance_reminder", "ota_note", "pickup", "booking_status", "cancellation",
              "stop_sales", "thanks", "arrival_note", "name_change", "reconfirm", "vat_request")
# Who a vat_request goes to: the accountant (department-forwards.md, red invoice requests) or the company's accounting
# Gmail (VAT chasers). One of them alone.
VAT_ADDRESSES = ("accountant@palmahotel.vn", "ctyphuongnguyenpq.kt@gmail.com")
# A thanks reply is a short courtesy and nothing else (email-templates.md 9): no figure, date or booking number, no
# question, no promise. Anything more is a --kind reply a person reads.
# Widened (Karen, 2026-12-08, written then only in the host's AGENTS.md; code matched dev 2026-12-10): "simple thanks,
# receipt, or acknowledgement messages with no booking confirmation, PDF, price, payment, or other substantive
# decision/action are auto-sent and must not remain in Drafts". So a receipt or acknowledgement ("We have received
# your email", "Well noted", "Khách sạn đã ghi nhận") is one too, a few sentences long, and may name the booking by its
# reference ("booking 1471769", "#31964"). Still never a price, amount, date, question, payment, confirmation of a
# booking, availability, discount or a promise to come back later (AGENTS rule 9), and never with a file.
# THANKS_WORDS is gratitude alone: inbound_thanks_refusal reads it too, and a bare "Received." from the sender still
# gets its reply (dev 27/11). ACK_WORDS widen only what Emi may send.
THANKS_WORDS = re.compile(r"thank|cảm ơn|cám ơn|спасибо|благодар|감사|고맙|谢谢|感谢|多謝|ありがとう", re.I)
ACK_WORDS = re.compile(r"\breceived\b|\bwell noted\b|\bnoted\b|\backnowledg|đã nhận|ghi nhận|получил|принят"
                       r"|확인했|收到", re.I)
THANKS_GREETING = re.compile(r"^(?:dear|hi|hello|kính gửi|kính chào|chào|thân gửi|уважаем|здравствуй|добрый)\b", re.I)
THANKS_SIGN_OFF = re.compile(r"^(?:best regards|kind regards|warm regards|regards|best|sincerely|trân trọng|"
                             r"thân ái|с уважением|reservations team)\b", re.I)
THANKS_NOT = re.compile(r"\d|\?|confirm|xác nhận|cancel|\bhu[ỷỹ]\b|discount|giảm giá|\bfree|miễn phí|complimentary|"
                        r"upgrade|nâng hạng|waive|refund|hoàn tiền|\bprices?\b|\brates?\b|\bgiá\b|deposit|\bcọc\b|"
                        r"payment|thanh toán|\bbank|tài khoản|invoice|hoá đơn|hóa đơn|availab|còn phòng|hết phòng|"
                        r"fully booked|sold out|attach|đính kèm|скидк|бесплат|\bцен[аыу]\b|оплат|подтвер|отмен", re.I)
# A booking named by its reference, taken out before THANKS_NOT: "booking 1471769", "ref. HV 327MPQ1151126",
# "voucher OV613LLPX_11_1", "#31964", "mã đoàn 31964". A bare number stays refused (it may be an amount).
THANKS_REF = re.compile(r"#\s?\d{3,}\b|\b(?:booking|reservation|res\.?|ref(?:erence)?\.?|voucher|group(?: code)?|"
                        r"mã đoàn|mã booking|booking no\.?|số booking)\s*(?:no\.?|number|code|#|:)?\s*"
                        r"[A-Z0-9][A-Z0-9_/-]{3,}(?:\s*/\s*[A-Z0-9][A-Z0-9_/-]{3,})?\b", re.I)
# "your confirmation" is their confirmation being thanked for, not ours of a booking
THANKS_THEIR_CONFIRMATION = re.compile(r"\byour (?:kind )?confirmation\b|xác nhận của (?:anh/chị|anh|chị|quý)", re.I)
THANKS_MAX = 600  # characters between the greeting and the sign-off (300 until 10/12)


def thanks_refusal(text):
    """Why this text is not a plain thank-you / acknowledgement Emi may send by itself, or ''. Read on Emi's own plain
    text (tools.emi draft-reply), not on the Outlook body, which carries the quoted thread."""
    lines = [x.strip() for x in (text or "").strip().splitlines()]
    if lines and THANKS_GREETING.match(lines[0]):
        lines = lines[1:]
    for i, x in enumerate(lines):
        if THANKS_SIGN_OFF.match(x):
            lines = lines[:i]
            break
    body = " ".join(x for x in lines if x)
    if not (THANKS_WORDS.search(body) or ACK_WORDS.search(body)):
        return "a thanks reply says thank you, or that we received / noted their email"
    if len(body) > THANKS_MAX:
        return f"a thanks reply is a few lines ({len(body)} characters, at most {THANKS_MAX})"
    plain = THANKS_THEIR_CONFIRMATION.sub(" ", THANKS_REF.sub(" ", body))
    bad = sorted({m.group(0).lower() for m in THANKS_NOT.finditer(plain)})
    if bad:
        return (f"a thanks reply carries no figure, date, question, file or booking matter ({', '.join(bad)}): "
                f"that is --kind reply, read by a person")
    return ""


# Dev, 2026-11-27: "với các mail mà nội dung chỉ có thank you thì không cần reply lại". An email whose own text (Graph's
# uniqueBody, without the quoted thread) is only a thank-you gets no reply: done "NO REPLY: thanks". Checked here, so a
# thank-you carrying a request, a figure, a question or a file is still answered.
QUOTE_START = re.compile(r"^(?:from:|từ:|от:|sent:|-{2,}\s*original|_{5,}|on .+ wrote:|vào .+ đã viết:|"
                         r"-----)", re.I)
INBOUND_SIGN_OFF = re.compile(r"^(?:best regards|kind regards|warm regards|warmest regards|regards|rgds|br\b|best\b|"
                              r"best wishes|cheers|sincerely|trân trọng|thân ái|thanks (?:&|and) (?:best )?regards|"
                              r"с уважением|reservations team)", re.I)
# THANKS_NOT less the confirm words ("thanks for your confirmation" is the usual thank-you), plus asks
INBOUND_NOT = re.compile(r"\d|\?|cancel|\bhu[ỷỹ]\b|discount|giảm giá|\bfree|miễn phí|complimentary|upgrade|nâng hạng|"
                         r"waive|refund|hoàn tiền|\bprices?\b|\brates?\b|\bgiá\b|deposit|\bcọc\b|payment|thanh toán|"
                         r"\bbank|tài khoản|invoice|hoá đơn|hóa đơn|availab|còn phòng|hết phòng|fully booked|sold out|"
                         r"\bplease\b|\bpls\b|kindly|could you|can you|would you|let (?:me|us) know|request|\bneed|"
                         r"\badd\b|\bchange|\bamend|vui lòng|\bnhờ\b|\bgiúp\b|\bcần\b|\bmuốn\b|\bthêm\b|\bđổi\b|"
                         r"\bbáo lại\b|скидк|бесплат|\bцен[аыу]\b|оплат|отмен|пожалуйста|прошу", re.I)
SIGNATURE_LINE = re.compile(r"@|www\.|https?://|\+\s?\d|\b(?:tel|mobile|mob|phone|hotline|fax|m|t|p|add(?:ress)?|"
                            r"đ/c|địa chỉ|sđt|đt)\s*[:.]", re.I)


def inbound_thanks_refusal(message):
    """Why this received email is not only a thank-you (so it still gets a reply), or ''. `message` is Graph's message
    with uniqueBody (plain text) and hasAttachments."""
    if message.get("hasAttachments"):
        return "it has files attached"
    text = ((message.get("uniqueBody") or message.get("body") or {}).get("content") or "")
    lines = []
    for x in (y.strip() for y in text.splitlines()):
        if QUOTE_START.match(x):
            break
        if x:
            lines.append(x)
    if lines and THANKS_GREETING.match(lines[0]):
        lines = lines[1:]
    for i, x in enumerate(lines):
        if INBOUND_SIGN_OFF.match(x):
            lines = lines[:i]
            break
    body = " ".join(x for x in lines if not SIGNATURE_LINE.search(x))
    if not THANKS_WORDS.search(body):
        return "its text has no thank-you"
    if len(body) > THANKS_MAX:
        return f"it says more than a thank-you ({len(body)} characters)"
    bad = sorted({m.group(0).lower() for m in INBOUND_NOT.finditer(body)})
    if bad:
        return f"it carries a figure, a question, an ask or a booking matter ({', '.join(bad)})"
    return ""


OWN_DOMAINS = ("haya-hotels.com", "palmahotel.vn")
# A send to a no-reply robot bounces (Karen, 15/11, SynXis): such a draft waits for a person to readdress it.
NO_REPLY_ADDRESS = re.compile(r"(?:^|[._-])(?:no-?reply|do-?not-?reply|donotreply)[^@]*@", re.I)


def auto_send_refusal(kind, to, cc, bcc, text):
    """Why a draft of this kind must not be sent by Emi, or '' (shared by GraphMail and SimMail)."""
    if kind not in AUTO_KINDS:
        return f"a {kind} draft is never sent by Emi"
    if any(line.lower() in (text or "").lower() for line in RED_LINES):
        return "it still has a red [CHECK BEFORE SENDING] / [DO NOT SEND …] line"
    if kind == "stop_sales":
        from .stop_sales import RECIPIENTS
        if to or cc or sorted(bcc) != sorted(a.lower() for a in RECIPIENTS):
            return "a stop-sale chart goes Bcc to the partner list alone, no To or Cc"
        return ""
    if bcc:
        return "it has Bcc recipients"
    if kind == "ota_note":
        if to != [FRONT_OFFICE] or cc:
            return f"an OTA note goes to {FRONT_OFFICE} alone"
        return ""
    if kind == "vat_request":
        if len(to) != 1 or to[0] not in VAT_ADDRESSES or cc:
            return f"a VAT invoice request goes to one of {', '.join(VAT_ADDRESSES)} alone"
        return ""
    if not to:
        return "it has no recipient"
    ours = [a for a in to if a.split("@")[-1] in OWN_DOMAINS]
    if ours:
        return f"it is addressed to our own {', '.join(ours)}, not the guest or agency"
    robots = [a for a in to + list(cc or []) if NO_REPLY_ADDRESS.search(a)]
    if robots:
        return f"{', '.join(robots)} is a no-reply address: the send would bounce"
    return ""

# Graph actions that send mail immediately. The create* versions only make drafts.
SEND_ACTIONS = {"send", "sendmail", "reply", "replyall", "forward"}

# Graph rejects inline attachments over 3 MB; larger ones need an upload session (not built).
MAX_INLINE_ATTACHMENT = 3 * 1024 * 1024

# Files opened from a OneDrive/SharePoint link in an email (fetch_shared).
MAX_LINK_FILE = 25 * 1024 * 1024
MAX_LINK_FILES = 5
SHARE_HOSTS = ("sharepoint.com", "1drv.ms", "onedrive.live.com")
_URL = re.compile(r"https?://[^\s<>\"'\]\)]+", re.I)


def fetch_public_link(url, timeout=30):
    """TEST (Dũng, 2026-11-11): the file behind a public ("Anyone with the link") OneDrive/SharePoint share, with no
    sign-in: a cookie jar keeps the FedAuth cookie SharePoint sets on the guest-access redirect, and download=1 asks
    for the file itself. {name, data}, or None when the link isn't public (403, a sign-in page, an HTML viewer)."""
    import http.cookiejar
    import urllib.error
    import urllib.request
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    link = url + ("&" if "?" in url else "?") + "download=1"
    try:
        with opener.open(urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"}), timeout=timeout) as r:
            ctype = r.headers.get("Content-Type", "")
            disp = r.headers.get("Content-Disposition", "")
            data = r.read(MAX_LINK_FILE + 1)
    except (urllib.error.URLError, OSError, ValueError):
        return None
    if not data or len(data) > MAX_LINK_FILE or "html" in ctype.lower():
        return None
    m = re.search(r"filename\*=UTF-8''([^;]+)", disp, re.I) or re.search(r'filename="?([^";]+)"?', disp, re.I)
    name = urllib.parse.unquote(m.group(1)).strip() if m else ""
    if not name:
        name = "linked-file.pdf" if data[:5] == b"%PDF-" else "linked-file"
    return {"name": name, "data": data}


def _not_a_file(path):
    """SharePoint's own page furniture in a notice email (dev, 2026-12-10): the file-type icon
    (/_layouts/15/images/pdf.png, saved as "linked-file" on 09/12) and the Remove Access page (RevokeInvite.aspx,
    403). Never a voucher."""
    p = urllib.parse.unquote(path or "").lower()
    return ("/_layouts/15/images/" in p or p.endswith("/revokeinvite.aspx")
            or p.endswith((".png", ".gif", ".jpg", ".jpeg", ".svg")))


def share_links(text):
    """OneDrive / SharePoint links in an email body, each once, in order. Outlook's SafeLinks wrapper
    (…safelinks.protection.outlook.com/?url=…) is taken off first."""
    found = []
    for raw in _URL.findall(text or ""):
        url = raw.rstrip(".,;:!?")
        parts = urllib.parse.urlsplit(url)
        if parts.netloc.lower().endswith("safelinks.protection.outlook.com"):
            inner = urllib.parse.parse_qs(parts.query).get("url")
            if not inner:
                continue
            url = inner[0]
            parts = urllib.parse.urlsplit(url)
        host = parts.netloc.lower()
        if _not_a_file(parts.path):
            continue
        if any(host == h or host.endswith("." + h) for h in SHARE_HOSTS) and url not in found:
            found.append(url)
    return found



def drop_line(content, line):
    """The red stop line taken out of a draft's HTML with its paragraph, whatever order Outlook put the tags in
    (<b><span> as Emi writes it, <span><b> after Outlook saved it: #686 kept an empty red paragraph on top, 09/11)."""
    inline = r"(?:<(?:b|strong|span|font)\b[^>]*>\s*)*"
    close = r"(?:</(?:b|strong|span|font)>\s*)*"
    esc = re.escape(html.escape(line))
    content = re.sub(r"<(p|li)[^>]*>\s*" + inline + esc + r"\s*" + close + r"</\1>\s*", "", content, flags=re.I)
    # a line inside a paragraph of several: it goes with its <br> (dev 27/11, the 50% balance line)
    content = re.sub(esc + r"\s*<br\s*/?>\s*", "", content, flags=re.I)
    content = re.sub(r"<br\s*/?>\s*" + esc, "", content, flags=re.I)
    content = content.replace(html.escape(line), "")
    # a red paragraph left with nothing in it is the line's shell
    red = r"(?=(?:<[^>]*>\s*)*?<[^>]*(?:255,\s*0,\s*0|#ff0000|color:\s*red)[^>]*>)"
    return re.sub(r"<p[^>]*>\s*" + red + inline + close + r"</p>\s*", "", content, flags=re.I)


class SendBlocked(Exception):
    pass


class ClientCredentialsToken:
    """App-only token for an app registration scoped to the sales mailbox."""

    def __init__(self, tenant_id, client_id, client_secret, http=httpjson.request):
        self.url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
        self.client_id = client_id
        self.client_secret = client_secret
        self.http = http
        self._token = None
        self._expires = 0

    def __call__(self):
        if not self._token or time.time() > self._expires - 300:
            resp = self.http("POST", self.url, form={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "https://graph.microsoft.com/.default",
                "grant_type": "client_credentials",
            })
            self._token = resp["access_token"]
            self._expires = time.time() + int(resp.get("expires_in", 3600))
        return self._token


class SignInNeeded(RuntimeError):
    """Microsoft refused the cached refresh token: a person signs in again (tools.acceptance mail-login-start)."""


class DeviceCodeToken:
    """Delegated token, signed in once with a device code. No client secret.

    EMI_AUTH=device: personal Outlook.com test mailbox (tenant "consumers").
    EMI_AUTH=delegated: the HAYA tenant, signed in as sales@ itself (same pattern as Sunny).
    First run prints a link and a code to sign in with; the refresh token is cached in
    `cache_path` (mode 600) so later runs don't ask again. Scope is Mail.ReadWrite + Files.Read.All; start(send=True)
    adds Mail.Send, and the scope signed in with is kept in the cache so a refresh asks for the same.
    Files.Read.All (dev, 2026-11-09): front office sends Odeon/Pegas vouchers as OneDrive/SharePoint links (Odeon
    8649178, row 1609 left blank); read-only, so Emi can open the file the link points to. A token signed in before
    this keeps its old scope until the next sign-in.
    """

    SCOPE = "offline_access https://graph.microsoft.com/Mail.ReadWrite https://graph.microsoft.com/Files.Read.All"
    SEND_SCOPE = SCOPE + " https://graph.microsoft.com/Mail.Send"

    def __init__(self, client_id, cache_path, tenant="consumers", http=httpjson.request, out=print, interactive=None):
        self.base = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0"
        self.client_id = client_id
        self.cache_path = cache_path
        self.http = http
        self.out = out
        # Waiting for a device-code sign-in only when asked for (EMI_DEVICE_LOGIN=1, a person at the terminal).
        # 26/11 17:15–00:00: the refresh failed, every job waited 15 minutes for a sign-in nobody saw, the ones
        # holding the state lock blocked the rest, and the mail watcher was switched off after 10 timeouts.
        self.interactive = os.environ.get("EMI_DEVICE_LOGIN") == "1" if interactive is None else interactive
        self._token = None
        self._expires = 0
        self.refresh_error = ""

    def _read_cache(self):
        try:
            with open(self.cache_path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}

    def _save(self, resp, scope=None):
        self._token = resp["access_token"]
        self._expires = time.time() + int(resp.get("expires_in", 3600))
        # The access token is cached too (same 600 file), so a check every minute (tools.watch) reuses it for
        # its hour instead of redeeming the refresh token on every run.
        # 26/11 09:15 UTC: two commands refreshed at the same minute; one read the file while the other had it
        # truncated, got {}, and wrote the code's SCOPE (Files.Read.All, never consented; no Mail.Send) in place of
        # the scope Karen signed in with. The next refresh asked for it: AADSTS65001, no mail for 9 hours. Now the
        # scope written is always the one just asked for, and the file is replaced whole, never seen half-written.
        cache = self._read_cache()
        rt = resp.get("refresh_token") or cache.get("refresh_token")
        if rt:
            tmp = f"{self.cache_path}.{os.getpid()}.tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"refresh_token": rt, "access_token": self._token, "expires_at": self._expires,
                           "scope": scope or cache.get("scope") or self.SCOPE}, f)
            os.replace(tmp, self.cache_path)

    def can_send(self):
        return "mail.send" in str(jwt_claims(self()).get("scp", "")).lower().split()

    def can_read_files(self):
        return "files.read.all" in str(jwt_claims(self()).get("scp", "")).lower().split()

    def _cached_access(self):
        c = self._read_cache()
        if c.get("access_token") and time.time() < float(c.get("expires_at", 0)) - 300:
            self._token, self._expires = c["access_token"], float(c["expires_at"])
            return True
        return False

    def signed_in_as(self):
        """The account the token belongs to (upn / preferred_username claim), lower-cased."""
        claims = jwt_claims(self())
        return (claims.get("upn") or claims.get("preferred_username") or "").lower()

    def _refresh(self):
        cache = self._read_cache()
        rt = cache.get("refresh_token")
        if not rt:
            return False
        scope = cache.get("scope") or self.SCOPE
        try:
            self._save(self.http("POST", f"{self.base}/token", form={
                "client_id": self.client_id, "grant_type": "refresh_token",
                "refresh_token": rt, "scope": scope}), scope=scope)
            return True
        except httpjson.HttpError as e:
            self.refresh_error = refusal_text(e)
            return False

    def _device_login(self):
        dc = self.http("POST", f"{self.base}/devicecode", form={"client_id": self.client_id, "scope": self.SCOPE})
        self.out(dc["message"])
        interval = int(dc.get("interval", 5))
        deadline = time.time() + int(dc.get("expires_in", 900))
        while time.time() < deadline:
            time.sleep(interval)
            try:
                self._save(self.http("POST", f"{self.base}/token", form={
                    "client_id": self.client_id, "device_code": dc["device_code"],
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}))
                return
            except httpjson.HttpError as e:
                if "authorization_pending" in e.body:
                    continue
                if "slow_down" in e.body:
                    interval += 5
                    continue
                raise
        raise RuntimeError("device code sign-in timed out")

    # Two-step sign-in for shells that kill background processes when a command ends:
    # start() saves the device code next to the cache and prints the message; once the person has
    # signed in, finish() redeems it. No process has to stay alive in between.
    def _pending_path(self):
        return self.cache_path + ".pending"

    def start(self, send=False):
        scope = self.SEND_SCOPE if send else self.SCOPE
        dc = self.http("POST", f"{self.base}/devicecode", form={"client_id": self.client_id, "scope": scope})
        fd = os.open(self._pending_path(), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"device_code": dc["device_code"], "scope": scope,
                       "expires_at": time.time() + int(dc.get("expires_in", 900))}, f)
        self.out(dc["message"])

    def finish(self):
        """True once signed in; False while the person hasn't finished yet. Raises if expired or refused."""
        try:
            with open(self._pending_path(), encoding="utf-8") as f:
                pending = json.load(f)
        except (OSError, ValueError):
            pending = {}
        if "device_code" not in pending:
            raise RuntimeError("no pending sign-in; run the start step first")
        if time.time() > pending["expires_at"]:
            raise RuntimeError("the sign-in code expired; run the start step again")
        try:
            self._save(self.http("POST", f"{self.base}/token", form={
                "client_id": self.client_id, "device_code": pending["device_code"],
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}), scope=pending.get("scope"))
        except httpjson.HttpError as e:
            if "authorization_pending" in e.body or "slow_down" in e.body:
                return False
            raise
        # Redeemed: the device code is single-use, so blank the pending file (no delete needed).
        with open(self._pending_path(), "w", encoding="utf-8") as f:
            f.write("{}")
        return True

    def __call__(self):
        if not self._token or time.time() > self._expires - 300:
            if not self._cached_access() and not self._refresh():
                if not self.interactive:
                    raise SignInNeeded(
                        "sales@ sign-in refused by Microsoft (" + (self.refresh_error or "no refresh token cached")
                        + "). Karen signs in again: python -m tools.acceptance mail-login-start --send, "
                          "then mail-login-finish")
                self._device_login()
        return self._token


def refusal_text(e):
    """Microsoft's own words for a refused token request: 'invalid_grant: AADSTS700082: …' (first line only)."""
    try:
        body = json.loads(e.body or "{}")
        desc = (body.get("error_description") or "").splitlines()[0][:220]
        return f"HTTP {e.status} {body.get('error', '')}: {desc}".strip(": ")
    except (ValueError, AttributeError, IndexError):
        return f"HTTP {getattr(e, 'status', '?')}: {(getattr(e, 'body', '') or '')[:220]}"


def jwt_claims(token):
    """Payload of a JWT, unverified. Only used to show who signed in; {} if it isn't a JWT."""
    try:
        payload = token.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except (IndexError, ValueError):
        return {}


BULLET = re.compile(r"^\s*(?:[•*\-–])\s+")
# "Mã đoàn: #29519", "Lưu ý:" — a short label at the start of a line, bold in HAYA's sent emails.
LABEL = re.compile(r"^([^\s:*•\-–][^:]{0,34}?):(\s|$)")


# The dev, 06/11 (Absolute Asia AAT261113.502 slip thank-you): one font in every draft, and no wall of text.
# The font sat only on our outer <div>, so the quoted thread's own stylesheet ("p {font-family: Times New Roman}")
# won and each draft showed whatever font its thread used. Every tag now carries the font inline.
FONT = "font-family:Calibri,Arial,Helvetica,sans-serif;font-size:11pt;color:#000000"
GREETING = re.compile(r"^\s*(Kính gửi|Kính chào|Chào|Dear|Hi|Hello|Уважаем\w*|Здравствуйте|Добрый день|안녕하세요)\b",
                      re.I)
SIGNOFF = re.compile(r"^\s*(Trân trọng|Thân ái|Best regards|Kind regards|Warm regards|Regards|Best wishes|Best|"
                     r"Sincerely|Yours sincerely|Thanks (?:and|&) (?:best )?regards|С уважением|"
                     r"С наилучшими пожеланиями|감사합니다)\b[^\n]{0,15}$", re.I)
_STRUCT_LABEL = re.compile(r"^[^:]{1,40}:(\s|$)")


def _line_kind(line):
    """'list' lines (a bullet, 'Label: value', a short fragment) stay together under each other; a sentence
    ('prose') is a paragraph of its own."""
    s = line.strip()
    if s.upper().startswith(RED_LINES):
        return "prose"
    if BULLET.match(line) or _STRUCT_LABEL.match(s):
        return "list"
    if len(s) < 45 and not s.endswith((".", "!", "?")):
        return "list"
    return "prose"


def paragraphs(text):
    """The text cut into paragraphs the way a reader needs them, whatever line breaks the writer used: the
    greeting, each sentence-line and the sign-off with its signature each a paragraph; 'Label: value' lines,
    bullets and short fragments kept together as one block. A blank line always starts a new paragraph."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in block.split("\n") if l.strip()]
        group = []
        for i, line in enumerate(lines):
            if SIGNOFF.match(line):
                if group:
                    out.append(group)
                out.append(lines[i:])
                group = []
                break
            if GREETING.match(line) and len(line.strip()) < 80 or _line_kind(line) == "prose":
                if group:
                    out.append(group)
                out.append([line])
                group = []
                continue
            group.append(line)
        if group:
            out.append(group)
    return "\n\n".join("\n".join(g) for g in out)


def email_html(text):
    """text_to_html with the font and the paragraph spacing written on every tag, so the thread's own styles
    can't change them."""
    h = text_to_html(text)
    h = h.replace("<p>", f'<p style="margin:0 0 12pt 0;{FONT}">')
    h = h.replace("<ul>", '<ul style="margin:0 0 12pt 0;padding-left:24pt">')
    h = h.replace("<li>", f'<li style="margin:0;{FONT}">')
    return f'<div style="{FONT}">{h}</div>'


def text_to_html(text):
    """Plain text to the HTML HAYA's own sent confirmations use: paragraphs as `paragraphs` cuts them,
    a line break inside one stays a <br>, **label** is bold, lines starting with •, -, * or – are a list."""
    text = paragraphs(text)
    def inline(s, labels=True):
        if s.strip().upper().startswith(RED_LINES):
            # Tracy audit 29/10: bold red, no highlight; the person sending deletes it (DO NOT SEND: Emi does)
            return f'<b><span style="color:#FF0000">{html.escape(s.strip())}</span></b>'
        if labels and "**" not in s:
            # Text written without markup still gets HAYA's bold labels.
            m = LABEL.match(s)
            if m and not re.search(r"https?$|\d$", m.group(1)):
                s = f"**{m.group(1)}:**{s[m.end(1) + 1:]}"
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(s))

    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        para, items = [], []
        for line in lines + [None]:
            if line is not None and BULLET.match(line):
                if para:
                    out.append("<p>" + "<br>\n".join(para) + "</p>")
                    para = []
                items.append("<li>" + inline(BULLET.sub("", line), labels=False) + "</li>")
                continue
            if items:
                out.append("<ul>" + "".join(items) + "</ul>")
                items = []
            if line is not None:
                para.append(inline(line))
        if para:
            out.append("<p>" + "<br>\n".join(para) + "</p>")
    return "\n".join(out)


def _is_send_path(path):
    last = urllib.parse.urlparse(path).path.rstrip("/").rsplit("/", 1)[-1]
    return last.lower() in SEND_ACTIONS


def _recipients(addresses):
    return [{"emailAddress": {"address": a}} for a in addresses]


# Our own mailboxes. An email from one of these is staff, not a guest or agency: usually front office (haya@)
# forwarding a guest's mail into sales@. Replying to it would answer our own colleague.
INTERNAL_DOMAINS = ("haya-hotels.com", "palmahotel.vn")

_PREFIX = re.compile(r"^\s*(re|aw|sv|fw|fwd|tr|trả lời|chuyển tiếp)\s*:\s*", re.I)


# The dev, 12/11 (Booking.com 6672900474, KEN LUU): the extranet forwards the whole email to the guest, so the
# quoted thread below our reply (Booking.com's own notice) went to the guest too. A reply to a Booking.com
# address carries only our text, nothing below the signature.
NO_QUOTE_DOMAINS = ("booking.com",)


def _no_quote(address):
    a = (address or "").strip().lower()
    return any(a.endswith("@" + d) or a.endswith("." + d) for d in NO_QUOTE_DOMAINS)


# Mail that only repeats refs and group codes. The hourly "HAYA intake audit" (Tracy's check of Emi's work, sent into
# sales@ since 18/11) names every open booking, so a search for a group code came back as 25 audits and never reached
# the confirmation sent weeks before (dev, 2026-11-21: Travel Concierge 2793131 #30487, balance 3,300,000 short,
# stayed "NO CONFIRMATION FOUND" and got no reminder). Left out of searches for a booking; the inbox scan still reads
# every audit, and a search for the audit itself still finds it.
SEARCH_NOISE = re.compile(r"^\s*(?:(?:re|fw|fwd)\s*:\s*)*HAYA intake audit\b", re.I)


def is_search_noise(message):
    return bool(SEARCH_NOISE.search(message.get("subject") or ""))


def is_internal(address):
    a = (address or "").strip().lower()
    return any(a.endswith("@" + d) or a.endswith("." + d) for d in INTERNAL_DOMAINS)


def clean_subject(subject):
    """The subject with no RE/FW marks and single spaces: Expedia's '  Tin nhắn từ X, khách của Hotels.com '
    -> 'Tin nhắn từ X, khách của Hotels.com'."""
    s = subject or ""
    while True:
        t = _PREFIX.sub("", s)
        if t == s:
            return " ".join(s.split())
        s = t


def reply_subject(subject):
    """'Fw: RE: SI781659A - …' -> 'RE: SI781659A - …': one RE, no forward marks, no stray spaces, the way the
    sales@ Sent folder has it ('RE: Tin nhắn từ Robert Pupp, khách của Hotels.com')."""
    return "RE: " + clean_subject(subject)


class GraphMail:
    def __init__(self, mailbox, token, http=httpjson.request):
        # "me" = the signed-in personal test mailbox (DeviceCodeToken); otherwise app-only on a named mailbox.
        self.base = f"{GRAPH}/me" if mailbox == "me" else f"{GRAPH}/users/{urllib.parse.quote(mailbox)}"
        self.token = token
        self.http = http

    def _call(self, method, path, body=None, headers=None):
        if _is_send_path(path):
            raise SendBlocked(f"Emi does not send email: refused {method} {path}")
        url = path if path.startswith("https://") else self.base + path
        h = {"Authorization": f"Bearer {self.token()}"}
        h.update(headers or {})
        return self.http(method, url, headers=h, body=body)

    def _pages(self, path):
        resp = self._call("GET", path)
        yield from resp.get("value", [])
        while resp.get("@odata.nextLink"):
            resp = self._call("GET", resp["@odata.nextLink"])
            yield from resp.get("value", [])

    @staticmethod
    def _query(**params):
        return urllib.parse.urlencode({f"${k}": v for k, v in params.items()}, quote_via=urllib.parse.quote)

    # --- reading ---

    def list_folder_since(self, folder, since_iso, field="receivedDateTime", with_files=False):
        """Messages in a well-known folder (inbox, drafts, sentitems) at or after since_iso (UTC, ...Z).
        with_files: only those with attached files, filtered by Graph. 200 a page (dev, 2026-11-21: mail-find paged
        14 days of inbox 50 at a time, ~55 s, past the agent's 30 s shell call, so job 2 never saw its END)."""
        q = self._query(
            filter=f"{field} ge {since_iso}" + (" and hasAttachments eq true" if with_files else ""),
            orderby=f"{field} asc",
            select="id,subject,from,toRecipients,receivedDateTime,sentDateTime,conversationId,hasAttachments,categories",
            top="200",
        )
        return list(self._pages(f"/mailFolders/{folder}/messages?{q}"))

    def get_message_bodies(self, message_id):
        """One message with body and uniqueBody (its own text, without the quoted history) as plain text."""
        q = self._query(select="id,subject,from,toRecipients,ccRecipients,sentDateTime,categories,body,uniqueBody,"
                               "hasAttachments")
        return self._call("GET", f"/messages/{message_id}?{q}", headers={"Prefer": 'outlook.body-content-type="text"'})

    def list_inbox_since(self, since_iso, with_files=False):
        return self.list_folder_since("inbox", since_iso, with_files=with_files)

    def list_sent_since(self, since_iso):
        return self.list_folder_since("sentitems", since_iso, field="sentDateTime")

    def search(self, text, top=10):
        """Messages anywhere in the mailbox matching text (subject, body, sender), newest first, reports that only
        repeat refs (SEARCH_NOISE) left out."""
        return self._search("/messages", text, top)

    def search_sent(self, text, top=10):
        """Only what sales@ sent (Sent Items): confirmations, reminders, forwards. Whatever floods the inbox can't
        push them out of the results."""
        return self._search("/mailFolders/sentitems/messages", text, top)

    def _search(self, path, text, top):
        # Graph is asked for more than `top`: the noise is dropped after it answers.
        q = self._query(search=f'"{text.replace(chr(34), "")}"', select="id,subject,from,receivedDateTime,sentDateTime,"
                                                                         "hasAttachments,isDraft", top=str(max(top * 2, 50)))
        wanted = is_search_noise({"subject": text}) or "intake audit" in text.lower()  # looking for the audit itself
        return [m for m in self._call("GET", f"{path}?{q}").get("value", [])
                if not m.get("isDraft") and (wanted or not is_search_noise(m))][:top]

    def list_from_since(self, address, since_iso):
        """Messages from one sender, any folder, received at or after since_iso (the Pegas robot, tools/pegasys.py)."""
        q = self._query(filter=f"from/emailAddress/address eq '{address}' and receivedDateTime ge {since_iso}",
                        select="id,subject,from,receivedDateTime", top="50")
        return list(self._pages(f"/messages?{q}"))

    def received_between(self, start_iso, end_iso):
        """Mail that really arrived (any folder, no drafts) with receivedDateTime in [start, end), UTC ...Z. A sheet
        row's received_at is checked against it (dev 03/12, Victoria GD0512: CHANGE rows written at 30/11 14:51 and
        02/12 15:19, minutes when no email came in, from Karen's answer and Emi's own unsent draft)."""
        q = self._query(filter=f"receivedDateTime ge {start_iso} and receivedDateTime lt {end_iso} and isDraft eq false",
                        select="id,subject,from,receivedDateTime,isDraft", top="50")
        return [m for m in self._pages(f"/messages?{q}") if not m.get("isDraft")]

    def get_message_html(self, message_id):
        """The body as Outlook holds it (HTML): the links' addresses, which the text body may drop."""
        return (self._call("GET", f"/messages/{message_id}?$select=body").get("body") or {}).get("content", "")

    NEW_MAIL_PAGE = 50

    def has_new_inbox_mail(self, since_iso, skip_noise=False):
        """skip_noise (the every-minute watcher, dev 26/11): Tracy's hourly "HAYA intake audit" alone doesn't count.
        It started 114 job 1 runs in a week (~37M tokens) only to read "internal, no draft"; job 1 still reads each
        audit on its next run for real mail or its 3-hourly run (leftovers)."""
        if not skip_noise:
            q = self._query(filter=f"receivedDateTime ge {since_iso}", select="id", top="1")
            return bool(self._call("GET", f"/mailFolders/inbox/messages?{q}").get("value"))
        q = self._query(filter=f"receivedDateTime ge {since_iso}", select="id,subject", top=str(self.NEW_MAIL_PAGE))
        got = self._call("GET", f"/mailFolders/inbox/messages?{q}").get("value") or []
        return len(got) >= self.NEW_MAIL_PAGE or any(not is_search_noise(m) for m in got)

    def new_inbox_mail(self, since_iso):
        """The inbox's emails at or after since_iso, oldest first, at most NEW_MAIL_PAGE: the watcher's one call a
        minute, with what it needs to wait for a batch and to close auto-replies (dev 26/11)."""
        q = self._query(filter=f"receivedDateTime ge {since_iso}", orderby="receivedDateTime asc",
                        select="id,subject,from,receivedDateTime,hasAttachments", top=str(self.NEW_MAIL_PAGE))
        return self._call("GET", f"/mailFolders/inbox/messages?{q}").get("value") or []

    def message_headers(self, message_id):
        """{lower-case header name: value} of one message (tools/auto_reply.py)."""
        q = self._query(select="internetMessageHeaders")
        got = self._call("GET", f"/messages/{message_id}?{q}").get("internetMessageHeaders") or []
        return {(h.get("name") or "").lower(): h.get("value") or "" for h in got}

    def list_drafts(self, only_emi=False):
        q = self._query(select="id,subject,toRecipients,createdDateTime,lastModifiedDateTime,categories,conversationId,bodyPreview", top="200")
        drafts = list(self._pages(f"/mailFolders/drafts/messages?{q}"))
        if only_emi:
            drafts = [d for d in drafts if EMI_CATEGORY in d.get("categories", [])]
        return drafts

    def get_message_text(self, message_id):
        return self._call("GET", f"/messages/{message_id}",
                          headers={"Prefer": 'outlook.body-content-type="text"'})

    def get_thread(self, conversation_id, text=False):
        """Every message in the conversation, oldest first. text=True: bodies as plain text,
        plus uniqueBody (the part not quoted from earlier messages)."""
        if text:
            q = self._query(filter=f"conversationId eq '{conversation_id}'",
                            select="id,subject,from,toRecipients,ccRecipients,receivedDateTime,isDraft,"
                                   "hasAttachments,body,uniqueBody")
            msgs = self._text_pages(f"/messages?{q}")
        else:
            q = self._query(filter=f"conversationId eq '{conversation_id}'")
            msgs = self._pages(f"/messages?{q}")
        return sorted(msgs, key=lambda m: m.get("receivedDateTime", ""))

    def _text_pages(self, path):
        h = {"Prefer": 'outlook.body-content-type="text"'}
        resp = self._call("GET", path, headers=h)
        yield from resp.get("value", [])
        while resp.get("@odata.nextLink"):
            resp = self._call("GET", resp["@odata.nextLink"], headers=h)
            yield from resp.get("value", [])

    def list_attachments(self, message_id):
        """File attachments with decoded bytes under 'data'. Inline logos come back too; caller filters."""
        out = []
        for a in self._pages(f"/messages/{message_id}/attachments"):
            if a.get("@odata.type") == "#microsoft.graph.fileAttachment" and a.get("contentBytes"):
                a = dict(a, data=base64.b64decode(a["contentBytes"]))
            out.append(a)
        return out

    list_draft_attachments = list_attachments

    def fetch_shared(self, url):
        """The file(s) behind a OneDrive/SharePoint sharing link, as [{name, data}] or [{name, error}]: front office
        sends vouchers as links (Odeon 8649178, Pegas 11124455). A folder link gives its first files. Read-only;
        needs the sign-in's Files.Read.All and a link sales@ may open. Raises httpjson.HttpError when it can't."""
        sid = "u!" + base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
        redeem = {"Prefer": "redeemSharingLinkIfNecessary"}
        try:
            item = self._call("GET", f"{GRAPH}/shares/{sid}/driveItem", headers=redeem)
        except httpjson.HttpError as e:
            # TEST (Dũng, 2026-11-11): an "Anyone with the link" share opens without Graph or Files.Read.All, the way a
            # browser does: the first redirect (guestaccess) sets the FedAuth cookie, then ?download=1 gives the file.
            # Only when Graph refused; a link that isn't public still raises Graph's own error.
            if e.status not in (401, 403, 404):
                raise
            got = fetch_public_link(url)
            if got is None:
                raise
            return [got]
        if "folder" in item:
            items = [k for k in self._pages(f"{GRAPH}/shares/{sid}/driveItem/children") if "file" in k]
            items = items[:MAX_LINK_FILES]
        else:
            items = [item]
        out = []
        for it in items:
            name = it.get("name") or "linked-file"
            dl = it.get("@microsoft.graph.downloadUrl")
            if int(it.get("size") or 0) > MAX_LINK_FILE:
                out.append({"name": name, "error": f"{it.get('size')} bytes, over {MAX_LINK_FILE // 2**20} MB"})
            elif not dl:
                out.append({"name": name, "error": "no download address (not a file)"})
            else:
                # pre-authenticated short-lived address: no Authorization header
                out.append({"name": name, "data": self.http("GET", dl, raw=True)})
        return out

    # --- drafting (never sending) ---

    def _tag(self, draft_id):
        self._call("PATCH", f"/messages/{draft_id}", body={"categories": [EMI_CATEGORY]})

    def create_reply_draft(self, message_id, comment, reply_all=False):
        """Draft a reply on the sender's thread. `comment` sits above the quoted thread."""
        action = "createReplyAll" if reply_all else "createReply"
        draft = self._call("POST", f"/messages/{message_id}/{action}", body={"comment": comment})
        self._tag(draft["id"])
        return draft

    def create_forward_draft(self, message_id, to, comment):
        draft = self._call("POST", f"/messages/{message_id}/createForward",
                           body={"toRecipients": _recipients(to), "comment": comment})
        self._tag(draft["id"])
        return draft

    def _prepend_text(self, draft_id, text):
        """Put the text above the quoted thread of a fresh reply/forward draft, formatted by text_to_html."""
        draft = self._call("GET", f"/messages/{draft_id}?$select=body")
        original = draft.get("body", {}).get("content", "")
        ours = email_html(text) + "<br>\n"
        m = re.search(r"<body[^>]*>", original, re.I)
        content = original[:m.end()] + ours + original[m.end():] if m else ours + original
        self._call("PATCH", f"/messages/{draft_id}", body={"body": {"contentType": "HTML", "content": content}})

    def reply_draft_with_text(self, message_id, text, reply_all=False, to=None, cc=None, subject_suffix=""):
        """Reply draft on the sender's thread with a multi-line plain-text answer on top.
        to=[...] replaces the recipients Graph picked (createReply answers whoever sent the message, which for a
        mail forwarded in by our own front office is front office): To and Cc become exactly to / cc, and the
        subject becomes 'RE: <original subject>' without the 'Fw:'."""
        draft = self.create_reply_draft(message_id, "", reply_all=reply_all)
        fields = {"toRecipients": _recipients(to), "ccRecipients": _recipients(cc or [])} if to else {}
        if draft.get("subject") and reply_subject(draft["subject"]) != draft["subject"]:
            fields["subject"] = reply_subject(draft["subject"])
        if subject_suffix:
            fields["subject"] = f"{fields.get('subject') or draft.get('subject', '')} {subject_suffix}".strip()
        if fields:
            self._call("PATCH", f"/messages/{draft['id']}", body=fields)
        recipients = to or [r.get("emailAddress", {}).get("address", "") for r in draft.get("toRecipients") or []]
        if any(_no_quote(a) for a in recipients):
            self._call("PATCH", f"/messages/{draft['id']}",
                       body={"body": {"contentType": "HTML", "content": f"<html><body>{email_html(text)}</body></html>"}})
        else:
            self._prepend_text(draft["id"], text)
        return draft

    def forward_draft_with_text(self, message_id, to, text):
        draft = self.create_forward_draft(message_id, to, "")
        self._prepend_text(draft["id"], text)
        return draft

    def create_new_draft(self, to, subject, body_text, cc=(), bcc=()):
        """A new email (not a reply): Odeon's confirmation and decline go out this way (tour-operators.md)."""
        html_body = email_html(body_text)
        draft = self._call("POST", "/messages", body={
            "subject": subject,
            "body": {"contentType": "HTML", "content": html_body},
            "toRecipients": _recipients(to),
            "ccRecipients": _recipients(cc),
            "bccRecipients": _recipients(bcc),
            "categories": [EMI_CATEGORY],
        })
        return draft

    def update_draft(self, draft_id, **fields):
        """PATCH a draft Emi owns, e.g. a refreshed deposit deadline in the body."""
        draft = self._call("GET", f"/messages/{draft_id}?$select=isDraft,categories")
        if not draft.get("isDraft") or EMI_CATEGORY not in draft.get("categories", []):
            raise PermissionError(f"{draft_id} is not an unsent Emi draft; leaving it alone")
        return self._call("PATCH", f"/messages/{draft_id}", body=fields)

    def fill_draft(self, draft_id, replacements, drop=DO_NOT_SEND, require=()):
        """An Emi draft written before its PDF (confirmation-attach): each placeholder replaced in the body as it
        is in Outlook now, so a person's own edits stay, and the red `drop` line taken out. Returns the new HTML.
        `require`: text that must still be in the draft as Emi wrote it (the payment lines rewritten for short
        notice, dev 27/11); LookupError, nothing changed, when a person has edited it."""
        draft = self.get_draft(draft_id)
        if draft is None:
            raise PermissionError(f"{draft_id} is no longer in Drafts: a person sent or deleted it")
        if EMI_CATEGORY not in draft.get("categories", []):
            raise PermissionError(f"{draft_id} is not an Emi draft; leaving it alone")
        content = self._call("GET", f"/messages/{draft_id}?$select=body").get("body", {}).get("content", "")
        gone = [t for t in require if html.escape(t.strip()) not in content and t.strip() not in content]
        if gone:
            raise LookupError(f"the draft in Outlook no longer has the line '{gone[0].strip()}' (edited by a person?): "
                              f"that line must be changed by hand")
        for old, new in replacements.items():  # DO_NOT_SEND -> NO_INVOICE keeps the line's bold red markup
            content = content.replace(html.escape(old), html.escape(new)).replace(old, html.escape(new))
        for line in ([drop] if isinstance(drop, str) else drop or []):
            content = drop_line(content, line)
        self._call("PATCH", f"/messages/{draft_id}", body={"body": {"contentType": "HTML", "content": content}})
        return content

    def get_draft(self, draft_id):
        """The draft, or None when it is gone from Drafts (a person sent or deleted it in Outlook)."""
        try:
            d = self._call("GET", f"/messages/{draft_id}?$select=id,subject,toRecipients,isDraft,categories,"
                                  "hasAttachments,parentFolderId")
        except httpjson.HttpError as e:
            if e.status == 404:
                return None
            raise
        return d if d.get("isDraft") else None

    def draft_link(self, draft_id):
        """The draft's Outlook link (opens for whoever is signed in to the mailbox). Read only; Emi's own drafts."""
        self._own_draft(draft_id)
        return self._call("GET", f"/messages/{draft_id}?$select=id,webLink").get("webLink") or ""

    def _own_draft(self, draft_id):
        d = self.get_draft(draft_id)
        if d is None:
            raise PermissionError(f"{draft_id} is no longer in Drafts: a person sent or deleted it")
        if EMI_CATEGORY not in d.get("categories", []):
            raise PermissionError(f"{draft_id} is not an Emi draft; leaving it alone")
        return d

    def approve_draft(self, draft_id):
        """Tag the draft 'Emi approved' so whoever opens Drafts sees it was reviewed. It is not sent."""
        d = self._own_draft(draft_id)
        cats = [c for c in d.get("categories", []) if c != APPROVED_CATEGORY] + [APPROVED_CATEGORY]
        self._call("PATCH", f"/messages/{draft_id}", body={"categories": cats})

    def send_slip_forward(self, draft_id):
        """Send one Emi forward of a payment slip (tools.emi forward-slip). The only send in this module, and it
        takes no address: the draft must go to ACCOUNTING alone, no cc or bcc, with no [CHECK BEFORE SENDING] line."""
        self._own_draft(draft_id)
        d = self._call("GET", f"/messages/{draft_id}?$select=toRecipients,ccRecipients,bccRecipients,body")
        to = [a["emailAddress"]["address"].lower() for a in d.get("toRecipients") or []]
        if to != [ACCOUNTING] or d.get("ccRecipients") or d.get("bccRecipients"):
            raise SendBlocked(f"{draft_id} is not addressed to {ACCOUNTING} alone; not sent")
        if CHECK_LINE.lower() in html.unescape(d.get("body", {}).get("content", "")).lower():
            raise SendBlocked(f"{draft_id} still has its {CHECK_LINE}] line; not sent")
        self.http("POST", f"{self.base}/messages/{draft_id}/send",
                  headers={"Authorization": f"Bearer {self.token()}"})

    def send_auto_draft(self, draft_id, kind):
        """Send one Emi draft of an AUTO_KINDS kind (tools.emi draft-reply / ota-note with EMI_AUTO_SEND). The
        recipients are read back from Outlook, not taken from the caller."""
        self._own_draft(draft_id)
        d = self._call("GET", f"/messages/{draft_id}?$select=toRecipients,ccRecipients,bccRecipients,body")
        addrs = lambda k: [a["emailAddress"]["address"].lower() for a in d.get(k) or []]
        why = auto_send_refusal(kind, addrs("toRecipients"), addrs("ccRecipients"), addrs("bccRecipients"),
                                html.unescape(d.get("body", {}).get("content", "")))
        if why:
            raise SendBlocked(f"{draft_id} not sent: {why}")
        self.http("POST", f"{self.base}/messages/{draft_id}/send",
                  headers={"Authorization": f"Bearer {self.token()}"})

    def delete_draft(self, draft_id):
        """Remove an Emi draft from Drafts. Outlook keeps it in Deleted Items, so a person can get it back."""
        self._own_draft(draft_id)
        self._call("DELETE", f"/messages/{draft_id}")

    def add_attachment(self, draft_id, name, data, content_type="application/pdf"):
        if len(data) > MAX_INLINE_ATTACHMENT:
            raise ValueError(f"{name} is {len(data)} bytes; over 3 MB needs an upload session (not built)")
        return self._call("POST", f"/messages/{draft_id}/attachments", body={
            "@odata.type": "#microsoft.graph.fileAttachment",
            "name": name,
            "contentType": content_type,
            "contentBytes": base64.b64encode(data).decode(),
        })
