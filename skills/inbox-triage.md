# Inbox triage — what each email is

Run this on every email in sales@haya-hotels.com. Default window: everything received since the last scan, or the last 24 hours. Times are Vietnam time (UTC+7).

## 1. Read it properly
Read the whole thread and open every attachment (PDF vouchers, screenshots, Excel rooming lists, payment slips) before deciding what it is.

**A voucher only as a OneDrive / SharePoint link** (front office passing on Odeon or Pegas vouchers; dev, 2026-11-09): front office must send the voucher as an attached PDF, never a link. I reply to front office myself, gently, asking for the PDF (`email-templates.md` 10, `draft-reply … --internal`), never `ask-karen`, never a blank row, and the email is never skipped. First I check the voucher isn't already here: front office often sends the same voucher twice, once as a link and once as a PDF (Odeon 8649178 → row 1710). `skills/tour-operators.md`, Odeon step 2, has the steps.

**One open draft per booking (audit 03/11: three Odeon drafts for one booking; the old "not received yet" reply to chị Lai sent at 11:18 after the new decision).** `draft-reply`, `draft-new` and `draft-confirmation` refuse a second draft of the same kind for the same booking (or the same email when there is no ref) while an older one is still in Drafts or waiting on Telegram, accepted or not. A new decision or a second email from the same sender → one draft that answers everything, `--replaces <n>`: the old one goes to Deleted Items and its Telegram notice says not to send it. Never two drafts that each answer half.

**Then: who actually wrote it?** (dev, 2026-10-22.) If the sender is our own staff (`@haya-hotels.com`, `@palmahotel.vn`; usually front office, `haya@haya-hotels.com`) and the email is a forward ("Fw:", a quoted `From: … Sent: … To: … Subject: …` block), the writer is the **From:** of the quoted block, the first external address from the top. Classify and answer the email as if that person had written to sales@:
- **The reply goes to the writer, not to our colleague.** `mail-find` the writer or the original subject first: if the original also reached sales@, work on that one and mark the forward `done` as a duplicate. If not, `draft-reply <forward id> … --to <writer> --cc <colleague>` (`email-templates.md`, "Who the reply goes to"). `draft-reply` refuses an internal sender, so this can't slip through.
- **Never forward it back to the colleague who forwarded it in.** They have it already; the cc on the reply shows them the answer. `draft-forward` refuses this too. Another department (accounting) still gets its forward if the content calls for one.
- The quoted block's writer is a no-reply robot (OTA, SynXis, `vn.robot@`) → still a reply (dev, 2026-11-13: every email gets one): an OTA or SynXis booking notice forwarded in gets its rows and, if the notice itself isn't in sales@ too, its intake note (`ota-note`, below); another robot → to the email printed in the booking, `--to <it> --cc <colleague>`. No address at all → the reply goes to the no-reply address (section 3).
- A forward from our staff with their own note on top ("please handle", "khách hỏi…") → the note says what they want; do that.

## 2. Classify
| Type | What it looks like | Goes to |
|---|---|---|
| New booking | Agency/guest/OTA asks to book or sends a booking notice | `booking-intake.md` → action NEW. Tour operator (Anex, Odeon, Crystal Bay, Pegas, Selfie, Fun and Sun): `tour-operators.md` first — contract price, allotment or on request, Anex robot replies. An Odeon notice (Extranet Reminder, PENDING, amendment) → `email-templates.md` 6b "received, will get back to you shortly", never an ask for details: the voucher comes from front office. On request → Karen decides, and the operator gets `email-templates.md` 6c "received" at once |
| Change | Dates, rooms, names, pax, flight, pick-up, meals or requests changed or added on an existing booking | `booking-intake.md` → action CHANGE: new rows once the booking is built; before the build, `sheet-update` the NEW rows ("One email, one set of rows", dev 30/10). **A change of dates, rooms, room type, guest names, pax or meal plan gets no draft in job 1 (dev, 05/11, Amara #30124; names and pax 07/11):** no "noted", no "please confirm the room list". The reply is the change confirmation with the new PDF, from job 2. An unclear change → the rows as best read and `ask-karen`, never a question to the agency in a draft |
| Declined on request | HAYA answered an on-request booking "cannot be accommodated" | `booking-intake.md` → action CANCEL, not NEW |
| Cancellation | Sender cancels, or an OTA cancellation notice | `booking-intake.md` → a separate CANCEL row, and the cancellation reply drafted right away (`confirmation-replies.md`). Karen first only if unclear: a possible fee, or which booking (Karen, 29/10) |
| Payment slip | Bank transfer proof (UNC, remittance) for a deposit or balance, or an OTA payout advice (e.g. Citi Paylink for Traveloka) | `booking-intake.md` → a CHANGE row with the payment columns filled + `forward-slip` to accounting, always, in Vietnamese (`department-forwards.md`) + the thank-you to the agency or guest confirming the slip (`email-templates.md` 4b), same run (dev, 2026-10-30). **Slip paid to someone else** (not 1020729617 / Phương Nguyễn, or another hotel's or booking's UNC): no forward, no payment columns, no thank-you — only the reply asking for the correct UNC (`email-templates.md` 4d; dev, 2026-10-30) |
| Quote accepted | An answer to HAYA's quote that takes it: "ok book", "confirm giúp", the guest names, **"cho em số tài khoản để cọc"**, a deposit slip on a quote (dev, 2026-11-21, Turtle Adventure TA-08Jan2027-GGT06) | It's a **New booking**, not an inquiry: NEW rows now (`booking-intake.md`, "Quote accepted"; missing names in `transfer` THIẾU), reply = `draft-confirmation --before-pdf`. Never a bank-details-only reply |
| Inquiry / quote request | Availability, price, hotel questions, **no booking yet** | `inquiries-and-quotes.md` |
| Sea-view upgrade | Guest or agency asks for a sea-view room on an existing booking, ready to pay or not saying | `upgrade` command, reply with the outcome and the surcharge (`email-templates.md` 5b, dev 05/11). No Karen, no CHECK line unless the command says so |
| Money ask | Discount, free upgrade, waived fee, free extra | Flag to Karen as a request. Never resolved by me. |
| Operational | Arrival time, transfer, special request, question about the stay, complaint, invoice request on an **existing booking** (also one whose ref isn't on the sheet yet) | A CHANGE row with the request in `special_requests` and notes item 5 (front office reads it in EZFOLIO) + the reply (`email-templates.md` section 5). No forward to front office (dev, 2026-10-30). Front office forwarded it in → the reply cc's front office |
| Chaser on a booking request | "Kindly resend", "any update?", "pls confirm" on a request we haven't confirmed (e.g. first sent to the wrong address, like `sales@palmahotel.vn`, or never answered) | It's the **booking request itself**: New booking → `booking-intake.md` (check the sheet first, the row may exist). Not an operational request. Never a "we'll check" reply: the complete best answer (rule 9), or, while the booking waits on EZFOLIO, top of the scan report with how long they've waited. The confirmation later goes to the agency, `--to` if it was forwarded in |
| Decline / thanks | "Not interested", "booked elsewhere", "thank you", "received" | A one- or two-line reply (`email-templates.md` section 9), plain thanks too: every email gets its reply (dev, 2026-11-13) |
| Palma | Anything about Palma Resort | `draft-forward <id> booking@palmahotel.vn <note> --kind forward`, once (check Sent Items with `mail-find`; `draft-forward` refuses a second forward). No HAYA row, no reply. accountant@palmahotel.vn writing about a HAYA payment is not Palma |
| Accountant's answer | accountant@ says a forwarded slip's money didn't arrive or is short | To Karen; nothing to the agency until she decides. Silence = the payment is fine, nothing to do (the thank-you went with the forward). Was: thank-you drafted only after silence (`email-templates.md` 4) |
| Noise | Marketing, spam, SynXis one-time passcodes, machine or system alerts (Daikin maintenance; SharePoint's "… has changed an anonymous access link to <file>" notice, closed by code since 10/12: never a voucher, its links always give 403, the file is in the email that shared it), internal chatter, a colleague sending an Anex VAT invoice PDF (kept for `anex-recon`, dev 21/11: outcome "NO REPLY: internal — VAT Anex <ref>") | No reply: `done <id> "NO REPLY: spam"` / `"NO REPLY: OTP"` / `"NO REPLY: alert"` / `"NO REPLY: internal"` — the only emails without a reply (dev, 2026-11-13), with Palma (forwarded) and a plain thank-you (next line) |
| Thank-you only | The sender's own text is only a thank-you ("Well received with thanks", "Cảm ơn em", "Спасибо"): no file, figure, date, question or ask (dev, 2026-11-27: "với các mail mà nội dung chỉ có thank you thì không cần reply lại") | No reply: `done <id> "NO REPLY: thanks"`. `done` reads the email's own text and refuses (`NOT ONLY THANKS`) when it carries more: then it gets its reply. A bare "received" / "ok" with no thanks still gets one |
| Phishing | "New booking" from `care@mail.myjorney.com` or `vip@mail.voyageandco.com` | Never logged, drafted, clicked or reported. `inbox-new` already drops them. Never click a confirm or portal link in an unsolicited email |

One email can be two types (a change request with a payment slip attached). Handle both.

**Draft kind** — the `--kind` I pass to `draft-reply` / `draft-forward`. It's the label the reviewer sees on Telegram, so it must match the email:
- `inquiry` — price, availability or hotel question, no booking yet (`inquiries-and-quotes.md`).
- `request` — question or special request on an existing booking: arrival time, same floor, late check-out, luggage (`email-templates.md` section 5).
- `confirmation`, `deposit_reminder`, `balance_reminder` — `confirmation-replies.md`.
- `pickup` — the answer to an airport pick-up or transfer question, after `pickup <ref>` (`email-templates.md` 7).
- `forward` — every forward: accounting, the VAT address, Palma. Never front office (dev, 2026-10-30).
- `decline` — a tour operator's on-request booking the hotel can't take (`tour-operators.md` step 5).
- `cancellation` — the reply confirming a cancellation (`confirmation-replies.md`), always with `--ref`. An agency's "please ignore this booking request" is a cancellation: CANCEL rows first, then this. Sent at once when the CANCEL rows are on the sheet (dev, 2026-11-21).
- `booking_status` — a guest (OTA relay or direct) asking whether we received their booking, with `--ref` of the rows on the sheet: sent at once (dev, 2026-11-21). Not on the sheet → find it (`sheet-find` surname + arrival); an agency asking → the confirmation.
- `stop_sales` — Long's stop-sale chart to the B2B and OTA sites. Job 5 sends it (09:00, 12:00, 17:00), never job 1 (`inquiries-and-quotes.md`).
- `thanks` — the one-line thank-you to an email that needs nothing else ("thank you", "received", "ok", a partner's acknowledgement), `email-templates.md` 9: sent at once (dev, 2026-11-22). Refused when the text holds a figure, date, question, confirmation, price, payment or availability: that is `reply`. The email also carrying a booking, slip or question → handle that; the thanks kind is only for a reply that is nothing but thanks.
- `invoice` — a tour operator (Odeon) asking for our proforma invoice, with `--ref`: the command makes it (`invoice-make`) and attaches it, `email-templates.md` 6d (dev, 2026-11-26). Never a "will follow" note, never a forward to accounting for it.
- `reply` — anything else (a decline, a colleague's question).

**Reply all, always** (Tracy's audit, 29/10): `draft-reply` keeps the email's To and Cc unless `--to` sets the recipients. `--sender-only` only when a person asks for it. The draft file is plain text, never HTML tags (`email-templates.md`).

**Rates another agency gets** ("same rate as Aurora Travel", "as our partner X"): never quoted or compared (`inquiries-and-quotes.md`). The row's rate waits in `missing_info` and the question goes to Karen.

## 3. OTA emails
OTA booking, change, and cancellation notices (SynXis, Agoda, Booking.com, Expedia, Trip.com, Traveloka, Ohmyhotel, MG, MakeMyTrip, Dida Travel, Mytour, VNTrip) go through intake like any other booking. **Exception — MyTour Partner Solution:** an email headed `[MYTOUR PARTNER SOLUTION] Xác nhận phòng trống …` is an accept/decline request, not a confirmed booking: do not add an intake row. Reply with the concrete accept or decline. Only MyTour's follow-up headed `Đơn phòng … thành công` is the NEW booking notice to enter. No `ota-note` on the request; `done <id> "MYTOUR AVAILABILITY: no row, #n"` (#n = the reply). Since 16/12 the code holds it too (H7477598 row 3644, H7484417 row 3658 were written anyway): `sheet-append` refuses a NEW from the request (`MYTOUR AVAILABILITY REQUEST`). An Agoda email usually has a matching SynXis email: enter the booking once.

**Every OTA notice gets its rows and its intake note (Karen, 2026-11-14; replaces the dev's 13/11 confirmation to the guest).** Karen: "việc reply cho booking OTA thì chỉ cần reply cho email Synxis no reply để chị biết được là Emi nhận thông tin bổ sung vào intake sheet rồi. Chị thấy rất nhiều New booking hoặc cancel bị miss." The note in the thread is how Karen sees a notice is on the sheet: no note = not entered.
- **The rows, always, the same run.** An OTA booking is always accepted (Karen, 04/11) and never waits on Karen: anything missing (a nationality, a phone, a flight) is listed in `transfer`, column AJ, as `THIẾU: Country; …` and the row goes in, nothing guessed (dev, 13/11; `booking-intake.md`, "Missing information: column AJ"), never asked. `ask-karen` refuses a missing-nationality question, and `done` refuses an OTA notice closed with "no row" (`OTA BOOKING WITHOUT A ROW`). 10/11: the three SynXis notices of Trip.com 1653718335673330 (JAMIL HUSSAIN, 92777EF003348–3350) were held for a nationality question and reached the sheet on 12/11 only because Karen saw them.
- **Confirmed → NEW rows; Modification → CHANGE rows (or `sheet-update` of the NEW rows before the build); Cancelled → CANCEL rows.** A SynXis cancellation always gets its CANCEL rows; an OTA booking is prepaid or card-guaranteed, so no fee question to Karen unless the notice itself names a fee.
- **Which emails are OTA notices (dev, 2026-11-27, Trip.com 1359049748321348 "Thông báo đơn đặt mới" from auto_reservation@trip.com, answered by mistake with a draft-reply that was never auto-sent):** decided by the code, not by the subject's language. `inbox-new` marks each one `OTA NOTICE (robot)`; that email gets its rows and `ota-note`, never `draft-reply` (it refuses, `--to` too). A robot's mail about money or a report (payout, remittance, invoice, statement) is not a notice: a slip → `forward-slip`, a report → `done "NO REPLY: alert"`.
- **Then the note:** `ota-note <id> --ref <booking_ref as written on the rows>`. It writes the text itself (a courteous Vietnamese email to Bộ phận Lễ tân: what happened through which channel, booking, guest, stay with nights, rooms in words, the intake rows, what is still missing; `email-templates.md` 1d) and drafts it as a reply on the notice's thread, to haya@haya-hotels.com (Karen, 2026-11-15: a reply to the no-reply address bounces). A note drafted earlier to the no-reply address and still waiting: `ota-note <id> --ref <ref> --replaces <n>` moves it. It refuses while the rows aren't on the sheet (`ROW NOT ON THE SHEET`) and a cancellation without its CANCEL rows (`NO CANCEL ROW`): write them, then run it again. No confirmation, no PDF, no reply to the guest's or the OTA's email: `draft-reply` / `draft-confirmation` refuse an OTA notice (`OTA NOTICE`).
- **One booking, one note.** The Agoda + SynXis pair is one booking: the note on the first email; the other email's `done` names it ("same booking as #760"). A multi-room booking sent as several SynXis numbers: one note per notice is fine, or the others name the first. `done` refuses an OTA notice with no note (`NO OTA NOTE`).
- `confirmations-due` owes no OTA confirmation (only a change a person at the agency asked for by email). An OTA confirmation drafted before the PDF on 13–14/11 shows as `DENY #n … OTA: intake note instead`: deny it.
- **Missed ones:** `inbox-new` lists first, marked `MISSED EARLIER`, any email from the 3 days before the last scan that was never marked done. `ota-audit [--days 7]` checks every OTA notice in the inbox against the sheet: `MISSING` (no row, or a cancellation with no CANCEL row), `CHECK` (on the sheet but never marked done, or a modification with no CHANGE row).
- **Emails with no reply (dev, 2026-11-15: "CÁC EMAIL 13/11 - CHO EMI CHẠY REPLY HẾT NHÉ, thấy sót nhiều lắm"):** `reply-audit [--since 13/11/2026]` (read only) puts every inbox email since that day against Sent Items and my drafts. `SENT` (something went out on its thread or with its booking number after it arrived) and noise are not listed. `NO REPLY` is the work list: each one handled like a job 1 email, oldest first (`show`, the row if it needs one, then the reply: `draft-reply` / `draft-confirmation` / `ota-note` / a forward), then `done <id> "REPLY AUDIT: …"` naming the draft. `DRAFTED` waits on a person: nothing to redo, listed in the report. `DELETED` (my draft left Drafts and nothing went out): a person may have dropped it on purpose, so I `show` the thread; still unanswered and still worth an answer → a new draft, otherwise listed for the dev. An email already answered by staff some other way → `done <id> "ANSWERED BY STAFF <when>"`. Stale ones get no draft: a booking whose guests have checked out, or an inquiry the sender already booked or dropped in a later email, is `done` with why.

**A request inside an OTA notice** (non-smoking, bed type, early check-in, arrival time, a note from the guest): no forward. It goes on the NEW row, `special_requests` and notes item 5, with the net amount and the cancellation terms in items 6–7; front office reads them in EZFOLIO (dev, 2026-10-30, after #205). The confirmation says it is noted.

A guest who booked through an OTA and writes to us from their own address (questions, requests on that booking) is not an OTA notice: it's Operational: a CHANGE row and a reply, even when the OTA ref isn't found on the sheet at first (look again by the Latin spelling of the name and the arrival date, `booking-intake.md` step 2). That includes the OTA's relay addresses that pass mail to the guest (`…@guest.trip.com`, `…@guest.booking.com`): those are the guest, reply to them.

B2B reservation systems and bedbanks (RezLive, Hotelbeds, WebBeds and the like) writing about a booking they hold — reconfirmations, special requests — are agencies, not OTA robots: they get a reply, a no-reply address too (dev, 13/11).

**A TA booking is accepted too** (Karen, 04/11): a full room type doesn't hold it, the build tool places the guests higher and the confirmation keeps the booked type. Only a TA asking to *check* availability with no booking yet is an inquiry, which can be declined when full. A direct guest's booking is checked against availability first (`booking-intake.md` step 5).

**OTA and B2B bookings are always accepted and logged** (Booking.com, Agoda, Expedia, Trip.com, MG Bedbank, HotelBeds, WebBeds, Ohmyhotel…; Tracy's audit, 29/10): no rate-floor flag, no availability question to Karen. The old 1,000,000 VND floor is gone.

## 4. Report to Karen
After each scan, a short report: new bookings, changes, cancellations, payment slips, drafts waiting for review, money asks, anything in `missing_info`, and anything I couldn't classify. Leave pure OTA noise out unless she asks for it.

The report is read on Telegram, which can't show tables. **No tables, no `|` columns, no `#` headings.** Plain lines in
Vietnamese, one block per email, in this shape (drop a line that has nothing to say):

```
Emi: 2 mail mới (12:13–12:40)

1. TEST - Đặt phòng TEST-2210 (Quang Nguyễn Minh)
- Loại: booking mới, khách lẻ
- Sheet: dòng 57, NEW TEST-2210
- Draft: không có, vì xác nhận chỉ soạn khi EZFOLIO đã có PDF
- Thiếu: giá Direct hết hạn sau 31/05/2026, chờ Karen

2. Hỏi giá 15–18/11 (ABC Travel)
- Loại: hỏi giá, TA
- Draft: #2, xem tin draft ở trên
- Phòng: STD hết 16/11, đã chào DLX-SV (còn đủ 3 đêm)

3. Hỏi về hồ bơi (Zion)
- Loại: hỏi thông tin khách sạn
- Draft: #3, có dòng CHECK BEFORE SENDING (hồ bơi trong nhà hay ngoài trời), đã hỏi E-003

Chờ Karen: …
```

- Every email gets a `Draft:` line: its number (`#12`, the notice is already on Telegram), exactly as the `draft-*` command printed it for this email (never another email's: 29/10 23:34 named #182 for two bookings), or "không có" plus the reason in a few words. A draft with a CHECK BEFORE SENDING line: say so and the E-0nn asked.
- No line about the steps that have no command yet (Sent folder, flags, 40-hour reminders). They go in the daily report, not in every scan report.
- Under 25 lines. Several emails of the same kind (OTA notices, noise): one line with the count.
- Emails left for the next run (a run takes 5, `schedule.md` job 1 step 4): last line `Còn N mail, lượt sau tiếp tục.` That is a normal end; `AUTOMATION_FAILED` only for a command that failed and couldn't be run again.
