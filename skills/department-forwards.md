# Department forwards — who needs to see what

Forwards go to accounting (non-VCC payment slips, invoices, refunds), the company's VAT address and Palma. Front office gets no booking-request forwards because it reads the booking's EZFOLIO notes (dev, 2026-10-30); VCC payment advice is the exception below.

**A non-VCC payment slip goes out at once (dev, 2026-11-04, on Karen's OK): `forward-slip <id> <note> --ref R --row N`.** It takes no address: accountant@palmahotel.vn alone, nobody pressing send, and Telegram gets a "đã chuyển kế toán" notice with nothing to press. A line `NOT sent: <reason>` means it stayed a normal draft for a person; that's a finished step, I put the reason in the report and don't retry. Every other forward is saved to the Drafts folder for a person to send: invoice and refund requests, VAT chasers, Palma. Forward the original email with its attachments intact; add a short note on top, never edit the original below it.

**Once per email** (Tracy's audit, 29/10): before a forward, `mail-find` the subject or ref to see whether it is already in Sent Items; `draft-forward` and `forward-slip` refuse a second forward of the same email to the same address (unless the first draft was denied). Never Karen's name in the note.

**A draft is not a forward (dev, 2026-11-05, Absolute Asia 28192).** `internal_notes`, `notes` and the report say "forward drafted #n" until the mail is in Sent Items; "forwarded" only for a `forward-slip` that printed sent. A draft that goes `gone` may have been deleted, so before anything says it went, `mail-find` the ref and look for the `FW:`.

**The note on top, in Karen's style (dev, 2026-10-22):** Vietnamese, labels and bullets, nothing else. The colleague reading it should know in five seconds which booking, when, and what to do, without opening the email below. Accounting gets the block in `email-templates.md` 4c (mã đoàn on the first line, then total, 50%, the amount on the slip and whether it is short, reference numbers, invoice details — as HAYA's own forward for An0109 on 15/10/2026, subject "Fw: … – UNC cọc #[mã đoàn]"). No reasons, no "Dear team", no sign-off paragraph.
- **Never forward an email back to the colleague who forwarded it to us** (sender `haya@haya-hotels.com` → nothing back to haya@). They have it; the reply to the guest or agency cc's them (`email-templates.md`, "Who the reply goes to"). `draft-forward` refuses it.

## Accounting — `accountant@palmahotel.vn` (no "s")
| Forward | Note on top must include |
|---|---|
| Every non-VCC HAYA payment slip, UNC, remittance, and OTA payout advice (e.g. Citi Paylink for Traveloka) | EZFOLIO **group code** (or "chưa có mã đoàn"), agency/guest, amount on the slip, which payment it is (deposit / balance) |
| Red invoice (VAT) requests and company invoice details | Group code, company name, tax code, address as given |
| Refund requests after a cancellation | Group code, amount requested, what the booking's cancellation terms say |
| A travel company's or direct guest's cancellation after a deposit (dev, 2026-12-12): `draft-forward … --kind cancel_notice --ref R`, a draft, before the agency's cancellation reply | Group code, paid total, the TA-table charge from `cancel-fee`, the difference (`email-templates.md` 4f) |

- **Odeon asking for our proforma invoice is not forwarded (dev, 2026-11-26, Odeon 1462822 / #31528).** I make Odeon's proforma myself (`invoice-make`), so it goes straight back to Odeon on its own email: `draft-reply <id> <body> --kind invoice --ref <ref>` (`email-templates.md` 6d). No forward to accounting, no "will follow" note.

- **First check who the slip paid (dev, 2026-10-30).** HAYA's account is 1020729617, CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC, Vietcombank (the old name "CT TNHH MTV DU LICH PHUONG NGUYEN" is the same account). A slip paid to anyone else, or naming another hotel or another booking — Footprint's UNC for 141C0127Y was Hoa Binh Hotel's, ref 141S1126J, 11,550,000 — is **not forwarded to accounting**, gets no payment columns and no thank-you. The only draft is a reply to the sender (`email-templates.md` 4d) asking for the correct UNC. Unreadable beneficiary → treat it as the right one and say "người nhận không đọc được" in the forward.
- `forward-slip` as soon as the slip arrives and its beneficiary is checked, without asking first, in Vietnamese. It can't be taken back, so the note's amounts come from the slip itself. Anything I'm unsure of → a `[CHECK BEFORE SENDING: …]` first line, and it stays a draft. No group code yet → forward anyway, the note says "chưa có mã đoàn" (Tracy's audit, 29/10; the old "hold until Tracy has entered it" is gone).
- The agency's thank-you (`email-templates.md` 4b) is still a draft, written in the same run as this forward (dev, 2026-10-30). No answer from the accountant means the payment is fine; an answer that it didn't arrive goes to Karen.
- Never state an amount I can't read on the slip. Unreadable = say unreadable.
- Write the payment as a CHANGE row at the same time (`booking-intake.md`, "One email, one set of rows"); the NEW row is never edited.

## Front office — booking requests stay in EZFOLIO notes (dev, 2026-10-30)
Front office reads booking requests in its EZFOLIO notes, so those are not forwarded to `haya@haya-hotels.com`. **VCC payment advice is a separate exception (Karen, 2026-12-08): do not send or forward VCC emails to accounting; front office charges VCC. Draft the forward of the payment advice to `haya@haya-hotels.com` instead. This instruction alone does not authorize sending; a person sends the draft unless Karen separately directs a specific send. Do not use `forward-slip` for VCC advice.**
Forwards for non-VCC payments go to accounting; VAT chasers and Palma follow their rules above.

Arrival time or flight, special requests (non-smoking, bed type, floor, quiet room, early check-in / late check-out, set-ups, food), rooming lists and name changes go on the booking's row instead (`booking-intake.md`):
- `special_requests`: the requests, `;`-separated, in plain words ("Non-smoking room; high floor; large bed; quiet room").
- `arrival_time` when given (a flight's landing time counts).
- `notes` item 5: the same requests and the arrival time; items 6–7 say what front office needs to know about the money (net amount, prepaid, non-refundable).
- A booking already on the sheet → a CHANGE row with all of it (`booking-intake.md`, "One email, one set of rows"). An OTA notice → the NEW row.

Why (dev, 30/10): draft #205 (Agoda 1791966280, four requests) was forwarded to haya@; the reviewer logged the requests in the booking's EZFOLIO notes instead, where front office sees them, and noted the forward left out the net amount (1,606,716 VND) and that the booking is non-refundable. Before this, 2026-10-22 to 30/10, every request was a forward to haya@ plus the reply.

A guest's or agency's email that front office forwarded in still gets its reply `--to` the original writer `--cc haya@haya-hotels.com` (`email-templates.md`, "Who the reply goes to"); that cc is a reply, not a forward.

## VAT invoice chasers — `ctyphuongnguyenpq.kt@gmail.com`
An agency chasing a VAT (red) invoice that was already requested: forward to ctyphuongnguyenpq.kt@gmail.com (Tracy's audit, 29/10), note on top with group code, company, MST and what they're chasing. This is the company's accounting address, not Karen's personal Gmail.

## VAT invoice requests are sent at once — `--kind vat_request` (dev, 2026-12-23, auto-send doc)
A guest or agency asking for a VAT invoice (first request → accountant@palmahotel.vn; a chaser → ctyphuongnguyenpq.kt@gmail.com): `draft-forward <id> <address> <note> --kind vat_request --ref <ref>`. Sent by me at once when `vat_request` is in `EMI_AUTO_SEND`. The note, in Vietnamese labels: `Mã đoàn: #<code>` (or "chưa có mã đoàn"), agency / guest, `Yêu cầu: xuất hoá đơn VAT …`, company name, `MST: <tax code>`, address, invoice email, as the sender gave them. Refused: an OTA booking (its invoice is the OTA's), no MST in the note (ask the sender with `--kind reply` instead), another address, a cc, a group code that isn't the booking's. A CHECK line keeps it a draft.

## Palma — `booking@palmahotel.vn`
Every Palma Resort email that lands in sales@: `draft-forward <id> booking@palmahotel.vn <note> --kind forward`, once. No HAYA row, no reply to the sender. accountant@palmahotel.vn writing about a HAYA payment is not a Palma item.

## Other departments
Housekeeping, F&B, engineering: no email route defined. If an email needs one of them, it goes to Karen in the scan report.

## Never
- Never forward a guest's or agency's email outside the hotel.
- Never forward one agency's rates or contract terms to another agency.
- Never use Karen's personal Gmail as a forwarding address.
