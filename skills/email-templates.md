# Email templates — how HAYA's sales mail is written

**Rebuilt 2026-10-27 (dev) from the sales@ Sent folder, 13–27/10/2026** (~350 emails, ~45 read closely; notes and the source email numbers in `docs/email-style/haya-sent-mail-notes.md`). The dev's instruction: write the way the sales mailbox writes now. This replaces the 2026-10-08 forms, including the "Best, / HAYA Team" sign-off Karen set that day — Karen to be told. What HAYA's sent mail does that Emi's hard rules forbid (free extras, holding replies, asking for flights, a cancel-by time) is listed at the end and **not** copied.

## Rules that apply to every email

**Layout**
- **Easy to read, one font (dev, 06/11, Absolute Asia AAT261113.502 slip thank-you, which came out as one block of text in a serif font).** Greeting, then one short paragraph per point, then the sign-off with the signature under it, **a blank line between each**. Never two sentences-lines one under the other with no blank line; never one long paragraph holding the thanks, the payment and the invoice details together: split it. Details go as `Label: value` lines, not inside a sentence. The font is set by the command on every line (Calibri 11pt, black): never type a font, size or colour. The commands also cut a text written on single line breaks into paragraphs and show the result on Telegram, but write it right.
- Plain lines `Label: value`, one per line, **no blank line between the lines of one block**; one blank line between blocks. Don't type `**` — `draft-reply` / `draft-confirmation` make the label before the colon bold in Outlook, as HAYA's own mail shows it.
- A rate per room type is its own line with the sum written out: `– Standard Double: 2.040.000 VND/phòng/đêm × 02 phòng × 3 đêm = 12.240.000 VND` / `29/10 – 31/10/2026: VND 1,050,000 per room per night × 3 nights = VND 3,150,000`. Lines starting with `–`, `-`, `•` or `*` become a bulleted list.
- Vietnamese counts take a leading zero: `02 phòng`, `03 trẻ em (07, 05, 05 tuổi)`, `trước 07 ngày`.
- Dates `DD/MM/YYYY`, stays `14/01/2027 – 17/01/2027 (3 đêm)` / `(3 nights)`. Money: Vietnamese `13.500.000 VND`, English `VND 16,750,000`.
- Group code always with `#` (`#30287`); confirmation number without.

**Greeting** (exactly as the sender's own name is written; never transliterate, shorten or guess the family name)
- Vietnamese, agency: `Kính gửi chị [Tên],` · two people: `Kính gửi chị [Tên] và chị [Tên],` · the company too: `Kính gửi chị [Tên] và Quý Đối tác [Đại lý],` · no name: `Kính gửi Quý Đối tác,` · accounts: `Kính gửi Phòng Kế toán [Đại lý],`
- English, agency: `Dear Ms. [Name],` · `Dear Mr. [Name] and [Agency] team,` · `Dear [Agency] team,` · a desk: `Dear Rezlive Confirmations Team,` / `Dear Anex Reservation Team,`
- Guest: `Dear Ms [Surname],` / `Dear Mr. [Surname],` · title unknown: `Dear Ms/Mr [Surname],` · no usable name: `Dear Guest,` / `Kính gửi Quý khách,`
- **Never guess chị/anh or Ms./Mr.** Use one only when the thread shows it (signature title, how they write about themselves, an earlier HAYA email to them). Otherwise `Kính gửi anh/chị [Tên],` and `Anh/Chị vui lòng…`; English `Dear [Name],`.
- **The name is the person who wrote the email I'm answering**: the signature of the latest message in the thread, not the first one and not the booking's `contact_person` (audit 03/11, Travel Concierge: the greeting named the colleague who sent the booking, while accounting had written the latest email). An accounts desk with no name → `Kính gửi Phòng Kế toán [Đại lý],` / `Dear [Agency] Accounts Team,`.

**Opening line — one sentence, thanking them for what they just did**
- Vietnamese: `HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin (chân thành) cảm ơn [chị / Quý Đối tác / Quý Công ty] đã [gửi booking cho khách sạn / gửi ủy nhiệm chi / phản hồi / quan tâm và liên hệ với khách sạn].`
- English, booking: `Thank you for choosing HAYA Hotel Phu Quoc, Trademark Collection by Wyndham.` · desks and enquiries: `Greetings from HAYA Hotel Phu Quoc, Trademark Collection by Wyndham, and thank you for your email.` · guests: `Thank you for your message.` / `Thank you for your email.`
- Then straight into the answer. Never restate their email back to them.
- **Never ask for what the thread or the sheet already has** (audit 03/11: number of guests and a phone number asked again). Before any ask, look in the whole thread, the attachments and the booking's rows; ask only for what is in none of them.

**Voice**
- Vietnamese, to a partner or guest: the hotel is `Khách sạn` ("Khách sạn xin xác nhận…", "Khách sạn đã chuyển…"). `HAYA` only inside the full name in the opening line. Internal mail (accounting, front office): `em`, `nhờ chị`.
- English: `we`.
- Requests are one sentence: `Chị vui lòng gửi giúp khách sạn danh sách tên khách và quốc tịch của đoàn.` / `Please send us the guest names when available.`
- Not in HAYA's mail: "Please be informed that", "We would like to inform you", "Kindly note", "I hope this email finds you well", emoji.
- **A no or a condition is said warmly, never bare** (audit 03/11, the airport pick-up replies to Serena and Mark Cleary read as curt). One sentence of thanks or understanding before it, what we *can* do right after it, and `please` / `vui lòng` on every ask: `Thank you for sharing your flight details. Airport pick-up is complimentary for one way on stays over USD 250; for your booking it is VND 200,000 one way, and we would be happy to arrange it.` — not `Pick-up is not free for your booking. It costs 200,000.`
- **What is left to pay comes from the row, never from memory**: the booking's `COD` and `Remaining amount`, and for an OTA notes item 7. If they disagree with each other, or say both "prepaid" and "collect at hotel", the reply says nothing about payment and the question goes to Karen (audit 03/11: Jimit Gathani was told "nothing to pay" while his row showed 7,387,200 left).

**Closing line — one sentence, fitted to the reader**
- Guest coming: `We look forward to welcoming you.` / `…welcoming you and your family to HAYA Hotel Phu Quoc.` / `We wish you a safe trip and look forward to seeing you soon.`
- Agency, desk: `We look forward to welcoming the guests.` / `Xin chân thành cảm ơn sự hợp tác của Quý Đối tác.`
- No booking (full, declined, cancelled): `We hope to welcome your guests on another occasion.` / `We apologise for the inconvenience and look forward to your next booking.` / `Cảm ơn chị và [đại lý] đã nghĩ đến khách sạn.`

**Sign-off** (every email to a partner or guest)
```
Trân trọng,                                            Best regards,
Reservations Team                                      Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham   HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com                                  sales@haya-hotels.com
```
Internal forward: `Trân trọng,` / `Reservations team / HAYA Hotel Phu Quoc` / `sales@haya-hotels.com`.

**Facts and money (unchanged hard rules)**
- **Language (Karen, 2026-10-08; dev, 2026-10-30):** the language the sender wrote in, whatever it is (their most recent own words in a mixed thread). Russian → Russian, Korean → Korean, German → German; a foreign guest gets English only if they wrote in English. The labels, sums, deposit deadline and sign-off follow the same forms in that language (`Заезд с 14:00`, `С уважением,` / `Reservations Team` stays as is).
  - **OTA relays** (Booking.com, Agoda, Trip.com messages): the wrapper and the OTA's **preset questions** are printed in the extranet's language, Vietnamese, not the guest's. "Ivan Petrov đã nhắn: Tôi có thể nhận phòng vào 12:00 - 13:00 được không?" is a Booking.com preset, not a Vietnamese guest (audit 30/10, F-14: #117 and #170 answered in Vietnamese). Go by what the guest typed themselves, in this message or an earlier one on the booking (`mail-find <ref>`). Only presets, nothing typed → English, or Vietnamese for a VNM guest, with `[CHECK BEFORE SENDING: guest wrote only Booking.com presets; replied in <language>]`.
- **Fields from the intake row and the PDF; hotel facts from `docs/rate-knowledge/hotel-info.md`.** Every email that needs an answer gets a complete best-answer draft (Tracy's audit, 29/10). What I'm not sure of goes in one first line, `[CHECK BEFORE SENDING: <what to check>]`, shown bold red in Outlook (no highlight), and to Karen with `ask-karen`; the person sending deletes the line. Never a `[…: hotel to confirm]` gap inside the text; the draft commands refuse one.
- **Never write about what I can or can't see** ("not shown in the information available to us", "we will check and revert", "our team is checking and will send … as soon as possible"). Write the best answer and put the doubt in the CHECK line.
- **Never Karen's name in a draft** (the commands refuse it). **Reply all**, To and Cc kept. **The draft file is plain text, never HTML** (a blank line for a new paragraph, `• ` for a list, `**label**` for bold): the command makes the email's HTML from it, and a `<p>` or `<br>` written in the file would show as those characters in Outlook (Midzio, 03/11). The commands refuse tags.
- **Deposit deadline (AGENTS.md rule 6):** exact time, date and Vietnam time: `trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7)` / `by [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7)`. 48 hours after the agency receives the hotel's confirmation (Karen, 2026-10-08). Balance: 7 days before check-in, with the date.
- **Short notice: one payment line (dev, 2026-11-27, Travel Concierge 2825005; Karen to be told, it is a payment-policy call).** When the 48-hour deposit deadline is not before the balance date (check-in − 7 days: a booking confirmed 9 days or less before check-in), there is no 50/50 split: the two payment lines are one, the full amount by the deposit deadline: `– Thanh toán 100% = [tổng] VND trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7), 48 giờ kể từ khi nhận xác nhận này.` / `– Full payment (VND [total]) by [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7), 48 hours after receiving this confirmation.` A deadline on or after the check-in day → `by 14:00 on [check-in date], Vietnam time (UTC+7), before check-in`. The release line says "full payment" / "đủ tiền thanh toán" instead of the deposit. Write it that way; `draft-confirmation` and `confirmation-attach` also rewrite a 50/50 draft into this line by themselves when the deadline (48 h from drafting, or from attaching the PDF) lands there. `payments-due` lists such a booking as SHORT NOTICE: no reminder by itself, Karen sets the date.
- **Total line:** Vietnamese `Tổng tiền: [tổng] VND (đã bao gồm ăn sáng và 8% VAT)`; English `Total: VND [total], including breakfast, VAT and service charge.` A surcharge is a line of its own with its reason (`Phụ thu trẻ em (ngủ chung giường với bố mẹ): 350.000 VND × 03 trẻ × 3 đêm = 3.150.000 VND`), or named in brackets on the rate line (`(đã bao gồm phụ thu 20% áp dụng cho khách quốc tịch Ấn Độ)`). Service charge is never a line of its own.
- **Bank details** — always the new name, even if their slip shows the old one:
  - HAYA has no credit-card payment link. For a card-link request, say so clearly and offer bank transfer in VND or USD, using the bank account for that currency: VND—Vietcombank Phu Quoc, 1020729617, CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC; USD—Vietcombank Phu Quoc, 1063682846, CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC, SWIFT BFTVVNVX.
  ```
  Tên tài khoản: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC        Account name: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
  Số tài khoản: 1020729617                                         Account number: 1020729617
  Ngân hàng: Vietcombank, CN Phú Quốc                              Bank: Vietcombank, Phu Quoc Branch
  ```
  and `Nội dung chuyển khoản: Tên Công ty + Mã đoàn #[mã]` / `Transfer reference: company name + group code #[code]`.
- **A slip is not money received.** "Đã chuyển cho bộ phận Kế toán đối chiếu" until accounting confirms; "đã nhận được tiền cọc (tiền về tài khoản ngày …)" only after.
- **A slip in their email (dev, 2026-12-10):** when the sender restated a detail slightly wrong without asking to change it (`booking-intake.md`, "Small slips"), the booking lines give the booking's value and one line after them says so, warmly, no CHECK line, no hold: `Lưu ý: ngày nhận phòng của booking là 23/12/2026 (email của chị ghi 22/12/2026). Nếu chị muốn đổi ngày, chị vui lòng báo lại để khách sạn cập nhật.` / `Please note: the check-in date on the booking is 23/12/2026 (your email mentions 22/12/2026). If you would like to change the date, please let us know and we will update the booking.` Same form for a name, room type, number of rooms or adults (`Lưu ý: booking gồm 02 phòng Deluxe Seaview cho 04 người lớn (email của chị ghi 03 phòng).`), one line per detail.
- **Attach the confirmation PDF** on new and changed bookings (`draft-confirmation`).
- **No arrival-time or flight questions** unless the sender asked for a transfer (dev, 2026-10-22, `docs/archive/arrival-and-transfer-asks.md`). What they volunteer goes to the row and the front-office forward.

## Who the reply goes to (dev, 2026-10-22)
A reply goes to the person who wrote the email, not to whoever put it in our inbox.
- **Forwarded in by our own staff** (`@haya-hotels.com`, `@palmahotel.vn`, usually `haya@`): the writer is the From: of the quoted block. `mail-find` the original first; if it also reached sales@, reply on that and mark the forward `done` as a duplicate. Otherwise `draft-reply <forward id> <body> --kind <kind> --to <writer> --cc <colleague>`: To the writer, **cc haya@haya-hotels.com** (HAYA does this on every reconfirmation and guest reply that came through front office). `draft-reply` refuses an internal sender. Never `--internal` for a guest or agency.
- **A no-reply sender still gets its reply (dev, 2026-11-13).** An OTA or SynXis booking notice (`NOREPLYWyndhamReservations@synxis.com`, `noreply@agoda.com`…): its reply is the intake note, `ota-note`, on the notice's thread, to haya@haya-hotels.com (Karen, 2026-11-15: a reply to the no-reply address bounces) (Karen, 2026-11-14; section 1d); `draft-reply` / `draft-confirmation` refuse it. Any other no-reply robot: the reply goes to the email printed in the mail (`Email : …`); `draft-reply` finds that address by itself and prints it in the `(to …)` line; nothing printed → the reply goes to the no-reply address itself. **Tour operator robots** keep their own desk: the Anex, Pegas and Selfie robots. Pegas (`pegasys-notifications@pegast.su`): its mail says "confirm … by answering this email", so it gets its reply, the confirmation included, **to** `reservation.vtm@pegast.com`; `draft-reply` / `draft-confirmation` set that by themselves (dev, 2026-11-07, Pegas 11124455). Anex (`vn.robot@ms.anextour.com`): every email gets a reply, and it goes **to** `reservation@anexvietnam.com` — `draft-reply` sets that by itself (dev, 2026-10-29, `tour-operators.md`). Selfie (`mailrobot@selfietravel.asia`): HAYA answers it, cc `vietnam@selfietravel.asia`.
- Confirmation on a request forwarded in: `draft-confirmation <id> <row> <body> --to <agency> --cc <colleague>`.
- Reply-all (`--all`) when the sender cc'd their own colleagues (accounts, managers) — HAYA keeps them on.

---

## 1. New booking confirmation — agency (`draft-confirmation`)
Sources: Footprint 141C0127Y (23/10, VI), Travel Concierge 2779479 (15/10, EN), Tripackers (15/10, EN).

Vietnamese:
```
Kính gửi chị [Tên] và Quý Đối tác [Đại lý],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin chân thành cảm ơn Quý Đối tác đã gửi booking cho khách sạn. Khách sạn xin xác nhận đặt phòng như sau:

Mã đoàn: #[mã đoàn]
Số xác nhận: [số xác nhận]
Mã đặt phòng: [mã của đại lý]
Tên khách: [tên khách chính / sẽ bổ sung sau (TBU)]
Quốc tịch: [quốc tịch]
Thời gian lưu trú: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] đêm)
Số khách: [n] người lớn[ và 0n trẻ em (tuổi)]
Hạng phòng: [0n phòng hạng] [+ 0n phòng hạng] (tổng [n] phòng), bao gồm ăn sáng

Đơn giá:
– [Hạng]: [giá] VND/phòng/đêm × [0n] phòng × [n] đêm = [tiền] VND
[– Phụ thu trẻ em (ngủ chung giường với bố mẹ): 350.000 VND × [0n] trẻ × [n] đêm = [tiền] VND]
Tổng tiền: [tổng] VND (đã bao gồm ăn sáng và 8% VAT)

Thanh toán:
– Đặt cọc 50% = [số tiền] VND trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7), 48 giờ kể từ khi nhận xác nhận này.
– Thanh toán 50% còn lại = [số tiền] VND trước ngày [DD/MM/YYYY] (07 ngày trước ngày đến).
Booking sẽ tự động hủy nếu khách sạn không nhận được tiền cọc đúng hạn.

Chính sách hủy: hủy trước 07 ngày so với ngày đến: miễn phí; hủy trong vòng 3–6 ngày: phí 01 đêm; hủy trong vòng 3 ngày: phí 50% tổng tiền booking; no-show: 100%.

Thông tin tài khoản thanh toán:
Tên tài khoản: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
Số tài khoản: 1020729617
Ngân hàng: Vietcombank, CN Phú Quốc
Nội dung chuyển khoản: Tên Công ty + Mã đoàn #[mã đoàn]. Sau khi chuyển khoản, chị vui lòng gửi ủy nhiệm chi qua email để khách sạn đối chiếu.

[Thông tin xuất hóa đơn đã được ghi nhận: [công ty] – MST [mã] – [email]. / Chị vui lòng gửi tên công ty, mã số thuế, địa chỉ và email nhận hóa đơn nếu cần xuất hóa đơn VAT.]
[Chị vui lòng gửi giúp khách sạn danh sách tên khách khi có.]
Chị vui lòng xem PDF xác nhận đính kèm.

Trân trọng,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```

English:
```
Dear Ms. [Name],

Thank you for choosing HAYA Hotel Phu Quoc, Trademark Collection by Wyndham.

Please find the booking confirmation below and the attached PDF:

Group code: #[group code]
Confirmation number: [confirmation no.]
Agency reference: [agency ref]
Group name: [group name / lead guest]
Travel agency: [agency]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)
Room: [number] [room type] ([bed])
Guests: [n] adults[ + n children aged x and y], [nationality]

Rate:
– [Room type]: VND [rate] per room per night × [n] rooms × [n] nights = VND [amount]
[– Child surcharge (sharing the parents' bed): VND 350,000 × [n] children × [n] nights = VND [amount]]
Total: VND [total], including breakfast, VAT and service charge.

Payment terms:
– 50% deposit (VND [amount]) by [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7), 48 hours after receiving this confirmation.
– The remaining 50% (VND [amount]) is payable 7 days before check-in (by [DD/MM/YYYY]).
The booking will be automatically released without further notice if the deposit is not received by the deadline.

Cancellation: free of charge 7 days or more before check-in; 3–6 days: 1 night charge; within 3 days: 50% of the booking total; no-show: 100%.

Bank details:
Account name: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
Account number: 1020729617
Bank: Vietcombank, Phu Quoc Branch
Transfer reference: company name + group code #[group code]. Please email us the payment slip after the transfer so we can verify receipt.

[VAT invoice: we have noted [company], tax code [code]. / Please send your company's legal name, tax code, address and invoice email address if a VAT invoice is required.]
[Please send us the guest names when available.]

We look forward to welcoming your guests.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
- **Booked type differs from what they asked** (asked twin, booked Standard Double): confirm what was booked, then a `Room type note:` paragraph with the other type's rate lines and total, "Please let us know if you would like to switch, and we will send an updated confirmation." (Travel Concierge 2779479.)
- **Check-in within 7 days:** one payment line instead of two — `Do ngày nhận phòng là [date] (còn chưa đến 07 ngày), khách sạn đề nghị Quý Đối tác thanh toán 100% tổng tiền trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7).`
- Cancellation lines are the TA policy (`docs/rate-knowledge/ta.md`). A tour operator: its contract's own lines, or leave the line out.
- Tour operators (Anex, Odeon…): section 6. OTA notices: section 1d (the intake note), no confirmation.

### 1b. New booking, payment slip already sent (`draft-confirmation`)
The agency sent a UNC with the booking or before the confirmation went out, and the row has its `pdf_link`. Same form as section 1, except (dev, 2026-10-30):
- Opening: `…xin chân thành cảm ơn Quý Đối tác đã gửi booking và ủy nhiệm chi cho khách sạn. Khách sạn xin xác nhận đặt phòng như sau:` / `Thank you for choosing HAYA Hotel Phu Quoc, Trademark Collection by Wyndham, and for sending the payment slip.`
- Payment block — the deadline stays (rule 6), the slip follows it, and it is not called money received until accounting says so:
  ```
  Thanh toán:
  – Đặt cọc 50% = [số tiền] VND trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7). Khách sạn đã nhận ủy nhiệm chi [số tiền] VND ([ngân hàng], [HH:MM] ngày [DD/MM/YYYY]) và đã chuyển bộ phận Kế toán đối chiếu.
  – Thanh toán 50% còn lại = [số tiền] VND trước ngày [DD/MM/YYYY] (07 ngày trước ngày đến).
  ```
  English: `– 50% deposit (VND [amount]) by [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7). We have received your payment slip for VND [amount] ([bank], [HH:MM] on [DD/MM/YYYY]) and passed it to our accounting team to reconcile.`
- No "Booking sẽ tự động hủy…" / "automatically released" line.
- Bank details stay; the slip ask is for the balance only: `Sau khi chuyển khoản 50% còn lại, chị vui lòng gửi ủy nhiệm chi qua email để khách sạn đối chiếu.` / `Please email us the payment slip after transferring the remaining 50%.`
- **Slip short of 50%:** after the slip: `; số cọc còn thiếu: [số tiền] VND, chị vui lòng chuyển trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7).` / `; the remaining VND [amount] of the deposit is due by the same deadline.`
- **Slip for 100%:** one line, `– Thanh toán 100% = [tổng] VND: khách sạn đã nhận ủy nhiệm chi [số tiền] VND (…) và đã chuyển bộ phận Kế toán đối chiếu.` No balance line, no slip ask.
- **Accounting already confirmed the money arrived:** `Đã nhận cọc 50%: [số tiền] VND (tiền về tài khoản khách sạn ngày [DD/MM/YYYY]).` / `Deposit received: VND [amount] (credited on [DD/MM/YYYY]).`
- Also drafted: the slip forward to accounting (4c), and the CHANGE row with the payment.

### 1d. OTA notice: the intake note (`ota-note`, Karen 2026-11-14)
Every OTA or SynXis booking notice (new, modification, cancellation) is answered by a note on its own thread, sent at once when `EMI_AUTO_SEND` names `ota_note` (Karen, 2026-11-19), to haya@haya-hotels.com (Karen, 2026-11-15: a reply to the no-reply address bounces), once its rows are on the sheet, so Karen sees in the thread that it was entered. `ota-note <id> --ref <booking_ref>` writes it; nothing to write by hand:

A courteous email to front office, not a data dump (dev, 2026-11-15, on TONY TRAN's cancellation note: "sao lại reply ntn, sửa lại đi"): greeting, one sentence saying what happened and through which channel, the booking in plain words (room names, not codes; nights counted), the intake rows in one line, what is still missing in words, "Trân trọng," and "Bộ phận Đặt phòng".

```
Kính gửi Bộ phận Lễ tân,

Bộ phận Đặt phòng xin thông báo có booking mới qua Trip.com:

Mã booking: SynXis 92777EF003350 (Trip.com 1653718335673330)
Tên khách: JAMIL HUSSAIN
Ngày ở: 13/11/2026 – 15/11/2026 (2 đêm)
Phòng: 02 phòng Standard Double

Thông tin đã được ghi vào intake sheet (dòng 1937, 1938).
Thông tin còn thiếu: quốc tịch.

Trân trọng,
Bộ phận Đặt phòng
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
```
A change: "booking dưới đây có thay đổi qua …"; a cancellation: "booking dưới đây đã được huỷ qua …".

### 1c. OTA change confirmation (`draft-confirmation`, only when a person at the OTA asked)
**Since 14/11 (Karen) an OTA notice gets no confirmation: section 1d.** This form stays for an OTA change a person at the agency asked for by email (`confirmations-due` still owes that one). Was, 13–14/11 (dev): every OTA notice got the confirmation with the EZFOLIO PDF, to the email printed in the booking. The notice's language decides: SynXis and the OTAs write English, so English unless the guest wrote in another language. A change: the same form, "Please find the revised booking confirmation below", `Room: [new] (instead of [old])`, "It replaces the earlier confirmation." A cancellation: section 3.

```
Dear [Guest name / Trip.com team],

Thank you for your booking with HAYA Hotel Phu Quoc, Trademark Collection by Wyndham. Please find the confirmation below and the PDF attached.

Group code: #[GROUP CODE]
Confirmation number: [CONF NO]
Booking reference: [booking_ref as on the row: Trip.com 1653718335673330 / SynXis 92777EF003350]
Guest name: [lead guest]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)
Room: [n] [room type as the OTA names it], [n] adults[ + n children], [breakfast included / room only]
Payment: [prepaid through Trip.com / guaranteed by card through Booking.com, payable at the hotel]
Cancellation: [as the notice and the PDF say: non-refundable / free until DD/MM/YYYY]
[Special requests noted: [what the notice asked; subject to availability at check-in]]

Check-in is from 14:00 and check-out is by 12:00.

We look forward to welcoming you.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
- **No amount at all.** The row's rate and total are what the OTA pays the hotel (net, VCC), not what the guest paid; the guest's price is the OTA's business. `draft-confirmation` refuses the row's `total_vnd`, `rate_per_night_vnd` or average rate in the text.
- **No bank details, no deposit, no deadline:** the OTA holds the money. Refused too. Booking.com card guarantee: "payable at the hotel", nothing more.
- `#[GROUP CODE]` and `[CONF NO]` stay placeholders before the build; `confirmation-attach` fills them. No `[DEPOSIT DEADLINE]`.
- Cancellation words follow the PDF (`draft-confirmation` compares the days).

## 2. Changed booking (`draft-confirmation`)
Sources: PZL06270114X (22/10, VI), Victoria NPKM00130000016 (15/10, VI).

**Deposit check first (Karen, 2026-10-08):** look at the booking's latest row (Payment 1) and the thread. No deposit yet → payment block A (pay within 48 hours of *this* email, exact time). Deposit received → block B. Can't tell → no draft, report to Karen.

Vietnamese:
```
Kính gửi chị [Tên],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin cảm ơn chị đã thông tin. Khách sạn xác nhận [thay đổi cơ cấu phòng / thay đổi ngày lưu trú / …] cho đoàn như sau[. Đoàn đã được tạo lại với mã đoàn mới; mã đoàn cũ #[mã cũ] đã được hủy].

Mã đoàn: #[mã đoàn]
Số xác nhận: [số xác nhận]
Mã đặt phòng: [mã của đại lý]
Đại lý du lịch: [đại lý]
Thời gian lưu trú: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] đêm)
Hạng phòng: [mới] (thay cho [cũ])
Số khách: [n] người lớn[ + n trẻ em]

Chi tiết giá:
– [Hạng]: [giá] VND × [n] đêm × [0n] phòng = [tiền] VND
Tổng tiền: [tổng] VND (đã bao gồm ăn sáng và 8% VAT)

Thanh toán:
[KHỐI A — chưa nhận cọc]
– Đặt cọc 50% = [số tiền] VND trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7), 48 giờ kể từ khi nhận email này.
– 50% còn lại ([số tiền] VND) vui lòng thanh toán trước ngày [DD/MM/YYYY] (07 ngày trước ngày nhận phòng).
Booking sẽ tự động hủy nếu khách sạn không nhận được tiền cọc đúng hạn.
[KHỐI B — đã nhận cọc]
Đã nhận cọc: [số tiền] VND (tiền về tài khoản khách sạn ngày [DD/MM/YYYY]).
Số tiền còn lại sau điều chỉnh: [số tiền] VND, vui lòng thanh toán trước ngày [DD/MM/YYYY] (07 ngày trước ngày nhận phòng).

Thông tin tài khoản thanh toán:
Tên tài khoản: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
Số tài khoản: 1020729617
Ngân hàng: Vietcombank, CN Phú Quốc
Nội dung chuyển khoản: Tên Công ty + Mã đoàn #[mã đoàn].

Chị vui lòng xem PDF xác nhận đính kèm, bản này thay cho xác nhận trước.

Trân trọng,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
English: same blocks in the order of section 1 English; opening `Thank you for your email. Please find the revised booking confirmation below[; the group has been rebuilt under a new group code, and the old group code #[old] has been cancelled]:`; `Room: [new] (instead of [old])`; block A/B as in Vietnamese; `Please see the revised PDF attached. It replaces the earlier confirmation.`
- **A quote that replaces an earlier one** says so: `Báo giá này thay thế báo giá phòng [hạng] gửi lúc [HH:MM] ngày [DD/MM/YYYY].`

## 3. Cancellation confirmed (`draft-reply --kind cancellation --ref <ref>`) — as soon as the CANCEL row is written for a clear cancellation; Karen first only when the fee or the booking is unclear (AGENTS.md rule 7)
**Sent at once (dev, 2026-11-21)** when `cancellation` is in `EMI_AUTO_SEND` and the ref's current rows are CANCEL rows; any open confirmation draft of that booking goes to Deleted Items. No `--ref`, no CANCEL row, a CHECK line (fee unclear) or a no-reply recipient → a normal draft. "Please ignore this booking request, booking was cancelled" (Travel Concierge 2817840, 21/11) is a cancellation: CANCEL rows, then this form, never a `--kind reply`.
Sources: Anex 112887487 (14/10), Anex 112885099 (15/10).

English (tour operators and most agencies):
```
Dear [Ms. Name / Anex Reservation Team],

Thank you for your email. We confirm that reservation No. [ref] ([lead guest], [room], [DD/MM/YYYY] – [DD/MM/YYYY]) has been cancelled in our system [without charge / with a cancellation charge of VND [amount]].

Group code: #[group code]
Confirmation number: [confirmation no.]

[Please note that the guests' new reservation No. [ref] remains confirmed under group #[code].]

Please let us know if you need anything else.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Vietnamese:
```
Kính gửi chị [Tên],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin cảm ơn chị đã thông tin. Khách sạn xác nhận đã hủy đặt phòng [mã đặt phòng] ([khách chính], [DD/MM/YYYY] – [DD/MM/YYYY]) trên hệ thống[, không tính phí / , phí hủy: [số tiền] VND].

Mã đoàn: #[mã đoàn]
Số xác nhận: [số xác nhận]

Cảm ơn chị và [đại lý] đã nghĩ đến khách sạn. Nếu có booking khác trong thời gian tới, chị cứ liên hệ để khách sạn hỗ trợ.

Trân trọng,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
- "without charge" / the charge comes from Karen's decision and the `cancel-fee` output, never assumed.
- **A deposit was paid** (travel company or direct guest): accounting's note 4f first (`--kind cancel_notice`), then this reply; `draft-reply --kind cancellation` refuses before it (dev, 2026-12-12).
- **Cancel notice for an on-request booking HAYA had already declined** (Anex 112948898, 25/10): `We acknowledge the cancellation of reservation No. [ref] ([operator office]): [room, stay, guests]. This on-request booking had already been declined by the hotel and was never confirmed, so there is no hotel group code and no cancellation charge. Reservation No. [ref] is closed on our side.` — no intake row (`booking-intake.md`).

## 4. Payment emails
Sources: Victoria #29648 / #28931 (22/10, VI), Travel Concierge 2779479 (22/10, EN), Travel Concierge 2779479 slip (23/10, VI), Threeland 65-061126-MVS-GD (26/10, VI), Tripackers (19/10, EN), Phú Minh Quang An0109 forward (15/10).

### 4a. Payment reminder — deposit (at 40 hours) or balance (before the 7-day date), `--kind deposit_reminder` / `balance_reminder` (sent at once with `EMI_AUTO_SEND`, Karen 2026-11-19)
Reply on the booking's thread; add `- NHẮC THANH TOÁN #[mã đoàn]` / `- PAYMENT REMINDER #[code]` to the end of the subject.

Vietnamese:
```
Kính gửi chị [Tên],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin gửi chị lời nhắc thanh toán cho đặt phòng sau. Đến nay bộ phận kế toán khách sạn chưa nhận được [khoản đặt cọc / khoản thanh toán 50% còn lại]:

Mã đoàn: #[mã đoàn]
Số xác nhận: [số]
Mã đặt phòng: [mã]
Khách đại diện: [tên] ([n] người lớn)
Đại lý du lịch: [đại lý]
Thời gian lưu trú: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] đêm)
Hạng phòng: [phòng]
Tổng tiền: [tổng] VND (đã bao gồm ăn sáng và 8% VAT)
Đã thanh toán: [số tiền] VND
Số tiền cần thanh toán: [số tiền] VND ([50% / 100%])
Hạn thanh toán: [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7)

Thông tin tài khoản thanh toán:
Tên tài khoản: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
Số tài khoản: 1020729617
Ngân hàng: Vietcombank, CN Phú Quốc

Nội dung chuyển khoản: Tên Công ty + Mã đoàn #[mã đoàn]. Sau khi chuyển khoản, chị vui lòng gửi ủy nhiệm chi (UNC) qua email để khách sạn đối chiếu.

Nếu đã thanh toán, chị vui lòng gửi giúp UNC và bỏ qua email này.

Trân trọng,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
English: `Dear Ms. [Name],` / `Greetings from HAYA Hotel Phu Quoc, Trademark Collection by Wyndham.` / `This is a friendly payment reminder for the booking below. Our accounting team has not yet received [the deposit / the remaining 50%]:` then the same lines (Group code, Confirmation number, Agency reference, Guests, Stay, Room, Total, Paid to date, Amount due, Deadline: [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7)), bank details, `Please include your company name + group code #[code] in the transfer reference, and email us the payment slip after the transfer so we can verify receipt.` / `If payment has already been made, please send us the slip and disregard this reminder.`
- Balance reminder: the deadline line is the date the confirmation gave, `Hạn thanh toán: trước ngày [DD/MM/YYYY]` / `Deadline: before [DD/MM/YYYY]`. Amount, deadline and recipients come from `payments-due`; the subject ending goes in `--subject-suffix`.
- **Follow-up (`REPEAT n of 3` on the line, Karen 2026-12-26; replaces Monica's "one reminder per deadline"):** the deadline has passed and nothing came 48 hours after the last reminder: the same form, with the run's `--repeat`, opening line `HAYA Hotel Phu Quoc xin nhắc lại: đến nay khách sạn vẫn chưa nhận được [khoản …] cho đặt phòng sau, hạn thanh toán đã qua.` / `This is a follow-up to our earlier reminder: we have not yet received [the deposit / the balance] for the booking below, and the deadline has passed.`; the deadline line reads `Hạn thanh toán: [as printed] (đã qua)` / `Deadline: [as printed] (passed)`, then `Chị vui lòng thanh toán sớm nhất có thể và gửi UNC cho khách sạn.` / `Please arrange the payment as soon as possible and send us the slip.` At most 3 reminders per deadline (`draft-reply` / `draft-new` refuse a 4th). Never "the booking will be cancelled / released": releasing is Karen's decision, after the 3rd (`OVERDUE … Karen decides`).
- **Tour operators and direct bookings (`PEGAS`, `SELFIE`, `CRYSTAL BAY`, `DIRECT`… on the line, 2026-12-26):** the same form, `Số tiền cần thanh toán: … (100%)` / `Amount due: … (100%)`, the deadline as printed (`before DD/MM/YYYY` / `before check-in on DD/MM/YYYY`), the operator's ref as Agency reference; a direct guest or company: `Đại lý du lịch` / `Agency` line left out. In the language of the booking's emails (Pegas, Odeon, Crystal Bay, Selfie: English).
- **A new email (`draft-new` on the line, 2026-12-26):** sales@ never mailed the group code (a booking from before the intake sheet, one Karen gave in chat): the command printed sends a new email to the operator's desk or the booking's own email, subject as printed. Greeting `Dear Sir/Madam,` / `Kính gửi Quý công ty,` when no name is known.

### 4b. Payment slip received — thanks to the agency (`--kind reply`)
Drafted in the same run as the forward to accounting (4c), as soon as the slip arrives (dev, 2026-10-30). Form from the dev's own reply to Travel Concierge, 30/10 (one UNC, three bookings):
```
Kính gửi Phòng Kế toán [Đại lý],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin cảm ơn quý công ty đã gửi UNC. Chúng tôi xác nhận đã nhận chứng từ chuyển khoản [số tiền] VND ([ngân hàng], [DD/MM/YYYY], nội dung "[nội dung chuyển khoản trên UNC]") – [đặt cọc 50% / thanh toán phần còn lại] cho [booking / các booking] sau:

BK [mã] – Mã đoàn #[mã đoàn] – [tên khách; tên khách] ([DD/MM] – [DD/MM/YYYY]): đặt cọc [số tiền] VND; còn lại [số tiền] VND, hạn thanh toán trước [DD/MM/YYYY]
[one line per booking the UNC pays]

Thông tin xuất hóa đơn đã được ghi nhận: [TÊN CÔNG TY] – MST [mã] – [địa chỉ] – email nhận hóa đơn [email][; yêu cầu: nội dung hóa đơn ghi số booking …, xuất đúng ngày check-out].

Khi thanh toán phần còn lại, quý công ty vui lòng ghi Tên công ty + Mã đoàn trong nội dung chuyển khoản và gửi UNC cho chúng tôi.

Trân trọng,
Bộ phận Đặt phòng
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
- "Xác nhận đã nhận **chứng từ** chuyển khoản": the slip, not the money (accounting checks the bank). Never "đã nhận được tiền" here.
- This form says `Chúng tôi` / `quý công ty` and signs `Bộ phận Đặt phòng`, as the dev wrote it; the other Vietnamese forms keep `Khách sạn` / `Reservations Team` until the dev or Karen says otherwise.
- Greeting to a person instead of the accounts desk: `Kính gửi chị [Tên],` (the greeting rules above).
- Balance date = check-in − 7 days (10/11 → 03/11). Each booking its own date.
- **Balance paid (the UNC pays the rest):** `…– thanh toán phần còn lại cho booking sau:` · `BK [mã] – Mã đoàn #[mã] – [khách] ([ngày]): đã thanh toán đủ [tổng] VND`. No "Khi thanh toán phần còn lại" line.
- **Slip short:** the booking line says what the slip covers and what is still due: `đặt cọc [số trên UNC] VND (thiếu [số tiền] VND so với 50%, vui lòng chuyển bổ sung trước [HH:MM] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7)); còn lại …`.
- No VAT details in the thread → leave the invoice line out (don't ask for them here).
- Accounting answers later that the money didn't arrive or is short → to Karen; nothing to the agency until she decides.

English: `Dear [Agency] Accounts Team,` / `Thank you for sending the payment slip. We confirm receipt of your transfer slip for VND [amount] ([bank], [DD/MM/YYYY], reference "[reference]"), the [50% deposit / balance] for the following booking(s):` / `BK [ref] – Group code #[code] – [guests] ([DD/MM] – [DD/MM/YYYY]): deposit VND [amount]; balance VND [amount], due by [DD/MM/YYYY]` / `VAT invoice details noted: …` / `When paying the balance, please include your company name and the group code in the transfer reference and send us the slip.` / `Best regards,` / `Reservations Team` …

### 4c. Slip forwarded to accounting (`forward-slip <id> <note> --ref R --row N`, sent at once)
Subject: `Fw: [original subject] – UNC cọc #[mã đoàn]` (or `– UNC thanh toán #[mã đoàn]`).
```
Mã đoàn: #[mã đoàn]

Dear chị, em gửi UNC [đặt cọc / thanh toán] của [Đại lý] cho booking [mã] (mã đoàn #[mã đoàn], conf [số xác nhận]).

Tổng đoàn: [tổng] VNĐ
Cọc 50% theo hợp đồng: [số tiền] VNĐ
Số trên UNC ([ngân hàng], [DD/MM/YYYY HH:MM]): [số tiền] VNĐ — [đủ 50% / thiếu [số tiền] so với 50%]
Số tham chiếu: [số] | Mã GD: [mã]
Nội dung CK: [nội dung]
Tài khoản nhận: 1020729617 Vietcombank

Nhờ chị đối chiếu số tiền vào tài khoản [và xuất hóa đơn VAT theo:
[TÊN CÔNG TY]
MST: [mã]
[Địa chỉ]
Email: [email]]

UNC đính kèm.

Trân trọng,
Reservations team / HAYA Hotel Phu Quoc
sales@haya-hotels.com
```

### 4d. Slip paid to someone else — ask for the correct UNC (`--kind reply`, no forward)
The slip's beneficiary isn't HAYA's account, or it names another hotel or booking (`department-forwards.md`; dev, 2026-10-30, Footprint 141C0127Y). The only draft for that email: no forward to accounting, no thank-you.
```
Kính gửi chị [Tên],

HAYA Hotel Phu Quoc, Trademark Collection by Wyndham xin cảm ơn chị đã gửi UNC. UNC đính kèm là chuyển khoản cho [người nhận trên UNC] (mã [mã trên UNC], [số tiền] VND), không phải cho booking [mã] tại HAYA Hotel Phu Quoc.

Chị vui lòng kiểm tra và gửi lại giúp khách sạn UNC đúng cho booking [mã] (mã đoàn #[mã đoàn]).

Thông tin tài khoản của khách sạn:
Tên tài khoản: CÔNG TY TNHH DU LỊCH PHƯƠNG NGUYỄN PHÚ QUỐC
Số tài khoản: 1020729617
Ngân hàng: Vietcombank – CN Phú Quốc

Trân trọng,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
English: `Thank you for sending the payment slip. The attached slip is a transfer to [beneficiary] ([reference], VND [amount]), not for booking [ref] at HAYA Hotel Phu Quoc.` / `Could you please check and send us the correct slip for booking [ref] (group code #[code])?` / the bank details / `Best regards,` …
- Say what the slip shows, nothing about how it happened. Don't guess that the money reached HAYA.

### 4e. Deposit deadline moved (`--kind reply`, dev 2026-11-07)
After `deposit-extension` and the COD on the row. Same greeting and sign-off as 4a; the deadline exactly as the command prints it.

Vietnamese:
```
Kính gửi chị [Tên],

Khách sạn đã nhận được đề nghị gia hạn tiền cọc của chị.

Khách sạn đồng ý gia hạn tiền cọc cho đặt phòng [ref] (mã đoàn #[code]) đến trước [HH:MM] [thứ] ngày [DD/MM/YYYY] (giờ Việt Nam, UTC+7).

Số tiền cọc: [số tiền] VND.

Chị vui lòng gửi lại UNC sau khi chuyển khoản để bộ phận kế toán kiểm tra.

Trân trọng,
```
English:
```
Dear Ms. [Name],

Thank you for your email.

We have extended the deposit deadline for booking [ref] (Group code: #[code]) to [HH:MM] on [DD/MM/YYYY], Vietnam time (UTC+7).

Deposit due: VND [amount].

Please send us the payment slip once the transfer is made so that our accounting team can check it.

Best regards,
```
They asked for less time than 2 days → "đến trước [their time]" as they asked. Their current deadline is already later (`nothing to move`) → the same text with that deadline, no "gia hạn": `Hạn đặt cọc của đặt phòng [ref] là trước …`.

### 4f. Cancelled after a deposit — note to accounting (`draft-forward <id> <note> --to accountant@palmahotel.vn --kind cancel_notice --ref <ref>`, dev 2026-12-12)
A travel company or direct guest cancels a booking they have already paid part of. Order, same run: (1) `cancel-fee <ref> --at "<when the cancellation email came>"` (TA table, `docs/rate-knowledge/ta-rates.json`); (2) the CANCEL rows with its Cancellation Amount; (3) this note, the cancellation email forwarded to chị Hải; (4) the agency's reply, section 3, with the charge. `draft-reply --kind cancellation` refuses until (3) is drafted (`CANCEL NOTICE TO ACCOUNTING FIRST`); `cancel_notice` refuses a text without the sheet's paid total, charge and difference. A draft: a person sends it (not a slip, not on the auto-send list). OTA and tour operator cancellations: not this note (their own terms and money); nothing paid: no note, charge 0 (Karen 02/12).
Subject: `Fw: [original subject] – Huỷ booking #[mã đoàn]`.
```
Mã đoàn: #[mã đoàn]

Dear chị, [Đại lý] đã huỷ booking [mã] ([khách chính], [DD/MM/YYYY] – [DD/MM/YYYY]) lúc [HH:MM DD/MM/YYYY], [n] ngày trước ngày nhận phòng.

Tổng đoàn: [tổng] VNĐ
Đã thanh toán: [số tiền] VNĐ ([DD/MM/YYYY][; [số tiền] VNĐ ([DD/MM/YYYY])])
Phí huỷ theo bảng giá TA: [số tiền] VNĐ ([cancel-fee's "how": 1 đêm mỗi phòng / 50% tiền phòng / miễn phí])
Chênh lệch (đã thu dư so với phí huỷ): [số tiền] VNĐ
[or: Còn thiếu so với phí huỷ: [số tiền] VNĐ]

Nhờ chị ghi nhận khoản huỷ này.

Trân trọng,
Reservations team / HAYA Hotel Phu Quoc
sales@haya-hotels.com
```
- Figures from `cancel-fee` and the sheet, never typed by hand: `PAID (sheet)`, `CHARGE`, `paid − charge`.
- No refund promise and no "chờ duyệt" / approval words (`INTERNAL STEP`): whether the difference is refunded is Karen's decision (`ta-rates.json` deposit_note), told to her on Telegram, not to accounting or the agency.

## 5. Request or update on an existing booking (`--kind request`)
Sources: Booking.com Loo / Voong / Bettiol, Expedia Ho, Agoda 2056156621, Ohmyhotel 28374, RezLive REZ6AD9A3A2, Jain meal 211Q1126Y (13–25/10).

- **One draft, the reply.** The request goes on a CHANGE row (`special_requests`, notes item 5), which front office reads in EZFOLIO; no forward to front office (dev, 2026-10-30). Front office forwarded it in → the reply `--to` the writer `--cc haya@haya-hotels.com`.
- **Smoking and booked twin rooms (Karen, 2026-12-15):** HAYA is entirely non-smoking: confirm a non-smoking request outright and decline a smoking request outright, never “subject to availability.” A booking in a Twin room category already includes twin beds: state the booked Twin room, not a tentative twin-bed preference.
- **Shape:** greeting · `Thank you for your message.` · [a short booking block when the writer is a desk, an OTA or a group: ref, group code, guest, stay, room] · one sentence or one labelled paragraph per point, in their order · closing line · sign-off.

Guest, English:
```
Dear Ms [Surname],

Thank you for your message.

We have noted your request for [a non-smoking room away from the elevator, with two single beds] for your stay [in a Deluxe Sea View room] from [16] to [19 October 2026]. We will do our best to arrange this for you, subject to availability at check-in.

We look forward to welcoming you.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Desk or OTA team (Agoda, RezLive, Ohmyhotel), English:
```
Dear [Agoda / RezLive Reconfirmation] team,

Thank you for your email regarding [ref]. We have noted the guest's request as follows:

[Agoda booking ID / Supplier confirmation number]: [ref]
Hotel group code: #[code]
Guest(s): [names]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights), 1 [room], breakfast included
Request: [what they asked]

[The answer, one or two sentences.]

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
**Sent at once (dev, 2026-12-23, auto-send doc), when the email only tells the arrival time or new guest names:**
- **`--kind arrival_note --ref <ref>`**: the CHANGE (or NEW) row with `arrival_time` first; the reply is greeting · `Thank you for your message.` · the "Arrival time told" line below with the row's time · the check-in line when it applies · sign-off. No pick-up (section 7, `--kind pickup`), no price, no question, no "front office has been told". An arrival with another request (early check-in charge, room, food) is `--kind request` for a person.
- **`--kind name_change --ref <ref>`**: the CHANGE row with the new names (what_changed names them) first. `Thank you for your email. We have noted the guest name change for booking <ref>. The guest(s) now: <names as on the row>.` / `Khách sạn đã ghi nhận thay đổi tên khách cho booking <ref>: <tên>.` No "confirm" / "xác nhận": the change confirmation with EZFOLIO's PDF still comes from job 2.

Lines by point (keep only what applies):
- **Arrival time told:** `We have noted your arrival at around [HH:MM] on [DD/MM/YYYY].` If that's after 14:00: `Check-in time is from 14:00, so your room will be ready for you on arrival.` Late at night: `Our hotel staff is available 24/7 to assist you with check-in.`
- **Arrives before 14:00 / asks for early check-in** — also when they didn't ask but the thread shows an arrival or a flight landing before 14:00 (dev, 2026-10-30: #206, a guest landing at 07:20 who asked only for the address): `Our standard check-in time is 14:00. We will do our best to have your room ready earlier, subject to availability on the day. If it is not yet ready when you arrive, you are welcome to leave your luggage with us and enjoy the hotel facilities in the meantime.` Never "free of charge" (rule 8): an early check-in charge question → the bands in `hotel-info.md`, or Karen. Short form inside another answer: `Check-in is from 14:00; early check-in is subject to availability.` / `Nhận phòng từ 14:00; nhận phòng sớm tùy tình trạng phòng.` / Russian `Заезд с 14:00; ранний заезд по возможности.`
- **Room request** (bed, floor, quiet, near each other): `We have noted your request for [ ], subject to availability at check-in.` Bed already in the booked type: say the bed size (`hotel-info.md`). A group in several types: `As the group stays in [n] different room types, we will do our best to place the rooms as close to each other as possible; final allocation is subject to availability at check-in.`
- **Food** (vegetarian, Jain): `Vegetarian options are available at our breakfast. We have noted your [ ] requirements and passed them to our kitchen team.`
- **Baby cot:** `A baby cot will be provided in the room, subject to availability.` ("free of charge" only once Karen confirms the cot is free; `hotel-info.md`.)
- **Transfer:** section 7.
- A fact not in `hotel-info.md` → the best answer I can give, a `[CHECK BEFORE SENDING: …]` first line, and `ask-karen`.

Vietnamese guest: same lines in Vietnamese, `Kính gửi anh/chị [Tên],` / `Cảm ơn anh/chị đã thông tin cho khách sạn.` / `Khách sạn ghi nhận yêu cầu [ ], tùy tình trạng phòng khi nhận phòng.` / `Hân hạnh được đón tiếp anh/chị tại HAYA Hotel Phu Quoc.`

### 5b. Sea-view upgrade (`--kind request`, dev 05/11, Celia Li)
Before writing: `py -m tools.emi upgrade --arrival D --departure D --booked <code> --adults <n> [--rooms <n>] --channel <TA|OTA|Direct>`. It looks at the two sea-view types on the Future Availability sheet (DLX-SV, SUITE-SV), free every night of the stay, and gives the surcharge: the rate-table difference from the booked type, on the sender's table; an OTA has none, so the TA card. Tour operators: `ask-karen`. It prints `NOT VERIFIED` or `NOT CHECKED` → a `[CHECK BEFORE SENDING]` line and `ask-karen`, nothing called free.

Free (one option per line; only what it marks `AVAILABLE`), English:
```
Thank you for your message.

[Deluxe Double Seaview] is available from [DD/MM/YYYY] to [DD/MM/YYYY]. The upgrade surcharge is VND [x] per night × [n] nights = VND [total], payable at the hotel.

Please let us know if you would like us to go ahead.
```
Vietnamese: `Hạng phòng [ ] còn trống từ [DD/MM/YYYY] đến [DD/MM/YYYY]. Phụ thu nâng hạng: [x] VND/đêm × [n] đêm = [tổng] VND, thanh toán tại khách sạn.` / `Anh/chị vui lòng phản hồi nếu muốn khách sạn thực hiện.` An agency's booking: the surcharge goes on the booking, not "at the hotel".

Not free (`NO SEA VIEW FREE`), English: `Thank you for your message.` / `Our sea-view rooms are fully booked from [DD/MM/YYYY] to [DD/MM/YYYY], so we are unable to arrange an upgrade for your stay.` No charge quoted, no "subject to availability at check-in".

When they say yes: a CHANGE row with the new room type and the surcharge; the reply is the change confirmation once it is built (`confirmation-replies.md`). An OTA booking keeps its OTA rate on the row, the difference in `Surcharge amount`. A request for it free → Karen (AGENTS rule 8).

## 6. Tour operators: confirmation, decline (on request)
Sources: Odeon 4609701 (22/10), Pegas 11091234 / 11095509 (23/10), Selfie 14559551 (23/10).

**Odeon confirmation** — a new email (not a reply), subject `Odeon Reservation confirmation [ref]`, to `vietnamreservations@odeontours.com`, cc `vietnamaccounts@odeontours.com`, with the PDF:
```
Dear Odeon Tours Vietnam Reservations Team,

Thank you for your reservation.

We are pleased to confirm the following booking at HAYA Hotel Phu Quoc – Trademark Collection by Wyndham:

Ref: [ref] ([Sunmar / Coral Travel …], voucher [no.])
Guests: [names]
Dates: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)
Room: 1 [room], [n] adults
Meal plan: BB
Hotel confirmation no.: [no.]
Group code: #[code]

Please find attached our confirmation.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Both PDFs go with it: the build tool's confirmation and our proforma invoice (`tour-operators.md` Odeon). `draft-confirmation <voucher email id> <row> <body> --to vietnamreservations@odeontours.com --cc vietnamaccounts@odeontours.com --subject "Odeon Reservation confirmation [ref]" --attach Invoice_[ref].pdf` — it refuses an Odeon row without the new-email options. The invoice is made by the command (`invoice-make`, dev 2026-11-09); when it can't be, the PDF still goes on and the first line is `[DO NOT SEND UNTIL INVOICE IS ATTACHED]` until `confirmation-attach <n>` makes it.

### 6b. Odeon notice received (`draft-reply <id> <body> --kind reply --ref <ref>`, dev 2026-11-14)
Every Odeon notice: "Extranet Hatırlatma - Extranet Reminder" (Extranet Mail Vietnam), a PENDING list or reminder, an amendment or cancellation notice. Reply on the notice's thread. The extranet's sender, hotelextranet.vietnam@odeontours.com, bounces (NDR 14/11), so `draft-reply` sends the reply to vietnamreservations@odeontours.com by itself; any other Odeon sender gets the reply. The details come from front office's voucher, never from Odeon: no ask for amendment or booking details, no `[CHECK BEFORE SENDING]` line, no booking lines. This and 6c are the two acknowledgements AGENTS rule 9 allows; the confirmation (above) is still the real answer.
```
Dear Odeon Tours Vietnam Reservations Team,

Thank you very much for your email regarding reservation [ref].

We have received the information with thanks, and our reservations team will get back to you as soon as possible.

Thank you for your kind cooperation.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Several refs in one notice → `reservations [ref], [ref] and [ref]`. No ref in it → `Thank you very much for your email.`

### 6d. Proforma invoice asked for (`draft-reply <id> <body> --kind invoice --ref <ref>`, dev 2026-11-26)
A tour operator (Odeon so far) asks for our proforma invoice, often "in the attached format". I make it (`invoice-make`, run by the command itself) and it goes on this reply, reply all on Odeon's email. Never "the proforma invoice will follow" or "we have noted your request" (Odeon 1462822, 26/11: that note went out and the request was forwarded to accounting; dev: "Emi đã biết làm invoice cho Odeon thì phải gửi luôn"). `--attach <EZFOLIO PDF>` adds the confirmation when they ask for it too. The invoice can't be made (`NO INVOICE` line) → no draft; fix the cause, or `ask-karen` with the cause. The draft is refused if it doesn't say the invoice is attached.
```
Dear [name],

Thank you for your email.

Please find attached our proforma invoice HAYA - [group] for reservation [ref] ([guest surnames], [DD/MM/YYYY] – [DD/MM/YYYY]), amount [X] VND, to be settled by [DD/MM/YYYY].

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```

**No holding words in any draft (dev, 2026-11-26).** Every draft command refuses "will follow", "we'll check", "we will get back to you", "revert", "in due course", "sẽ kiểm tra", "sẽ gửi sau", "sẽ phản hồi", "проверим", "свяжемся" (`HOLDING REPLY`). The only exception is 6b's and 6c's own sentence "our reservations team will get back to you as soon as possible", and never in a reply about an invoice.

### 6c. On-request booking received (`draft-reply <id> <body> --kind reply --ref <ref>`, dev 2026-11-15)
A tour operator's on-request booking while Karen decides (`tour-operators.md` step 5). On the operator's email; `draft-reply` addresses Anex's robot to reservation@anexvietnam.com and Pegas's to reservation.vtm@pegast.com. No booking lines, no promise either way, no `[CHECK BEFORE SENDING]` line. Karen's yes brings the confirmation, her no the decline (below). Odeon: 6b.
```
Dear [Anex Reservation / Pegas / Selfie Travel / Crystal Bay] Team,

Thank you very much for your reservation request no. [ref] and for choosing HAYA Hotel Phu Quoc.

We have received your request, and our reservations team is now reviewing it. We will get back to you as soon as possible.

Thank you for your patience, and we look forward to welcoming your guests.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Several refs → `reservation requests no. [ref], [ref] and [ref]`.

**Tone (dev, 2026-11-15: "nội dung nghe đang cứng quá, Emi là 1 nhân viên sale nên văn phong phải lễ phép chút"):** 6b and 6c are a sales desk's courtesy notes: thank them warmly, say the team is on it, close with thanks for their patience or cooperation. Still no booking lines, no yes or no, no promise of a date.

**Other tour operators' confirmation** — a reply on the operator's email (Anex: to reservation@anexvietnam.com), the same lines as Odeon's with `Dear [Anex Reservation / Pegas / Selfie Travel / Crystal Bay] Team,`, the group code and the EZFOLIO PDF. No deposit or bank block: they pay under their contract. Crystal Bay: our invoice attached too (`--attach`).

**Decline on request** — only once Karen has said no (dev, 2026-11-10: every on-request booking is her call; `on-request`'s REJECT is only my suggestion to her). `--kind decline`. Reply on the operator's email (Anex: to reservation@anexvietnam.com); subject `Booking [no.] – Declined (on request)`:
```
Dear [Pegas / Selfie Travel] team,

Thank you for your reservation request[s].

Unfortunately we are unable to accommodate the following on-request booking[s]:

Booking no.: [no.]
Guests: [names]
Room: 1 [room], [n] adults[, BB]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)

This booking falls outside our allotment, and we are unable to accept on-request bookings at the moment. Kindly decline [this request / these requests] in your system. We apologise for the inconvenience and look forward to your next booking.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
**Odeon decline** — a new email, not a reply (the voucher came through front office), to both Odeon addresses: `draft-new <voucher email id> vietnamreservations@odeontours.com,vietnamaccounts@odeontours.com "Voucher [no.] – Declined (on request)" <body> --kind decline --ref [no.]`:
```
Dear Odeon Tours Vietnam Reservations Team,

Thank you for your reservation request.

Voucher no. [no.] is declined: it falls outside our allotment, and we are unable to accept on-request bookings at the moment.

Guests: [names]
Room: 1 [room], [n] adults, [meal plan]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)

Kindly decline this request in your system. We apologise for the inconvenience and look forward to your next booking.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Cancellation of an operator booking: section 3.

## 7. Airport transfer asked for (`--kind pickup`, sent at once on FREE / PAID, Karen 2026-11-19)
Sources: Agoda 2058164209 (19/10), Klook KOK (16/10), Tushar Malik (25/10).
- **The guest gets one answer: free or paid (dev, 05/11, Ms. Ip's draft).** `draft-reply --kind pickup` refuses a text that gives both or puts the rule as a condition ("if the booking is below…", "please confirm the paid amount"; Utegelova #1550, 21/11). Never the rule on its own ("applies when the amount paid is above USD 250", "if the booking does not qualify") and never both outcomes in one draft.
- **The answer comes from `pickup`, never from one row (dev, 06/11).** `py -m tools.emi pickup <booking_ref> --ota-rooms <N>`, N = the room count the OTA itself gives: the Booking.com message's `Tổng số phòng` / `Total rooms`, the voucher, or the SynXis notices. It adds up **every room of the booking**: an OTA booking reaches SynXis one room per number, so a 2-room Booking.com booking is two SynXis numbers and two NEW rows, and the guest's messages land on one of them. On 06/11 Emi priced two such bookings on one room and told both guests the pick-up was paid (Erkinbek Uzakbaev 6907944253: 003193 + 003194 = 11,520,000; Adrian Sequeira 5337759531: Booking.com says 2 rooms, the sheet had 003205 only). The figure the guest paid, when the email or voucher gives it, goes in with `--paid-vnd` / `--paid-usd` (an Agoda voucher's `Reference sell rate`, not `Total Cost with Tax`, which is the net). `PICK-UP: FREE` → the free form below; `PAID` → the paid form; `CHECK` → its `why` says what to read or pass; still nothing → the CHECK case at the end of this section. A note that a room is missing from the sheet → find its email (`mail-find <surname>`) and write the row before the reply.
- **One answer per booking, kept.** Before drafting, read what sales@ already told this guest about the pick-up (`show` the thread). A new draft never contradicts it: a guest told the driver will contact him is not later told the pick-up is paid and unconfirmed.
- **Qualifies for the free one-way transfer** (the amount **the guest paid** is above USD 250, never the hotel's net: `hotel-info.md`, Karen 04/11 and 12/11). This applies to every OTA, including Trip.com, Agoda, Booking.com and Expedia. Confirm it outright, no CHECK BEFORE SENDING line and no "being verified":
  ```
  We are pleased to confirm that we can arrange your complimentary airport pick-up from Phu Quoc International Airport to the hotel:

  Booking reference: [ref]
  Guest name: [name]
  Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights), [n] room(s)
  Pick-up date: [DD/MM/YYYY]

  To arrange the driver, could you please reply with:
  – Your flight number and scheduled landing time
  – A WhatsApp number on which our driver can contact you
  – The number of guests travelling

  Our driver will meet you in the arrival hall after you have cleared immigration and collected your baggage.
  ```
- **Doesn't qualify:** `Complimentary one-way airport pick-up applies when the amount paid for the booking is above USD 250. Your booking is below that amount, so pick-up is available as a paid transfer at [price] VND one way.` Price from `hotel-info.md` (200.000 VND, 4-seat car); a larger car's price → Karen until it's in `hotel-info.md`. Then `If you would like us to arrange it, please reply to confirm and send your flight number and landing time.`
- **One rate, 26,000 VND/USD (dev, 2026-11-21): USD 250 = 6,500,000 VND.** A guest figure above it → free, at or below → paid; no in-between CHECK any more.
- **`pickup` says CHECK (the sheet holds only the hotel's net, below 6,500,000, and the booking email has no guest figure):** still one form, with `[CHECK BEFORE SENDING: guest paid <figure or "not shown">, confirm free or paid]` on top and `ask-karen`. Net above 6,500,000 alone → the free form, no check line. Otherwise the paid form.
- Asking for the flight here is fine: they asked for the transfer.
- **`--kind pickup --ref <the ref given to pickup>` (Karen, 2026-11-19, auto-send list).** `draft-reply` refuses it before `pickup <ref>` has run. With `pickup` in `EMI_AUTO_SEND` the reply goes out at once when `pickup` said FREE or PAID and the text matches: the paid form names 200,000 VND, the free form doesn't. CHECK, TA, a CHECK line or a mismatch → a normal draft with the reason on Telegram.

## 8. Reconfirmation / hotel confirmation number (HCN) request — bedbanks, OTAs, B2B desks (`--kind reconfirm`, sent at once; dev 2026-12-23)
Sources: RezLive (15/10), BiziTrip (19/10), TBO 22541062 (26/10), Within Earth (25/10), Arbitrip (27/10).
Only when the booking is in EZFOLIO (the row has its group code / confirmation number). Not there yet → no draft; report "chờ EZFOLIO". Never "we are checking and will revert".
`--kind reconfirm --ref <ref>` is sent by me at once (auto-send doc, dev 2026-12-23) and refused unless the rows have the group code, the text names it, and the stay's dates are the sheet's (DD/MM/YYYY). No amount: the `Payment:` line says only who pays (prepaid by the agency / supplier). Anything else asked in the same email → `--kind reply` for a person.
```
Dear [Rezlive Confirmations / TBO / BiziTrip Booking] Team,

Greetings from HAYA Hotel Phu Quoc, Trademark Collection by Wyndham, and thank you for your email. [We confirm that the following reservation is held in our system as Definite: / Please find the hotel confirmation for the booking below:]

Hotel confirmation number: [no.] (hotel group code #[code])
[Your reference / TBO Booking ID]: [ref]
[Supplier reference]: [ref] ([MG Bedbank / …])
Guest(s): [names] ([nationality])
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)
Room: 01 [room] – [n] adults
Meal plan: Breakfast included
[Payment: prepaid by the booking agency / covered by the third-party supplier]

[The confirmation number is valid for all nights of the stay.]

We look forward to welcoming the guests.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
A guest asking the same, or just "have you received my booking?" (via a booking platform's relay address or direct): `--kind booking_status --ref <ref on the sheet>`, sent at once (dev, 2026-11-21; refused when the ref is not on the sheet or is cancelled). `Dear [Name],` / `Thank you for your email. We confirm that your reservation at HAYA Hotel Phu Quoc, Trademark Collection by Wyndham is held in our system:` + booking reference, guest name, stay, room(s) + `We look forward to welcoming you.` No CHECK line unless something on the sheet differs from what the guest wrote (that holds it for a person).

## 9. Short replies — decline, "thank you", fully booked (`--kind reply`)
- **They decline our offer:** `Thank you for letting us know.` + `We look forward to welcoming you on [DD/MM/YYYY].` (they still have a booking) or `We hope to welcome you on another occasion.` Don't try to win them back with a price (Karen's).
- **The hotel is full for their dates** (availability sheet: nothing free on some night): `Thank you for your email and your interest in HAYA Hotel Phu Quoc. Unfortunately, the hotel is fully booked for [dates], so we are unable to offer a room for these dates.` / `We hope to welcome your guests on another occasion.` Only when no type is free every night; otherwise offer the type that is (`inquiries-and-quotes.md`).
- **An email that only says thank you gets no reply (dev, 2026-11-27):** `done <id> "NO REPLY: thanks"` (`inbox-triage.md`, Thank-you only). **A plain "received", "ok"** with no thanks → a one-line reply (dev, 2026-11-13: every email gets its reply): `Thank you for your email. We look forward to welcoming your guests.` / `Khách sạn đã nhận được, xin cảm ơn anh/chị.` + the sign-off. **`--kind thanks`: sent at once, no review (dev, 2026-11-22: "Email đơn giản cảm ơn Khách thì ko cần phải duyệt. Được auto gửi").** Greeting, the thank-you (600 characters at most), sign-off; no number, date, question, confirmation, price, payment, discount or availability — `draft-reply` refuses those, they are `--kind reply`. **Receipts and acknowledgements too (Karen, 2026-12-08; code 10/12):** a simple "we have received / well noted / đã ghi nhận" with no confirmation, PDF, price, payment or other decision is `--kind thanks`, auto-sent, never left in Drafts: `We have received your email regarding booking <ref>. Thank you very much.` / `Well noted, thank you for your confirmation.` / `Khách sạn đã ghi nhận thông tin mã đoàn <code>, xin cảm ơn anh/chị.` It may name the booking by its reference (`booking 1471769`, `#31964`, `mã đoàn 31964`); a bare number, a date, a file (`--attach`) or "will get back to you" is refused. An email that needs something done is answered with the thing done (`--kind reply`), never with an acknowledgement (AGENTS rule 9).

## 9b. Booking declined — no room in EZFOLIO (`--kind decline`)
Dev, 2026-11-21 (E-638, MG): a new booking the build tool could not place because nothing is free (`build-stuck` prints `DECLINE`). After its CANCEL rows; reply on the booking's email, in the sender's language. No reason beyond "fully booked", no offer of another type (there is none), no overbooking talk.
```
Dear [Name / MG Reservations Team],

Thank you for choosing HAYA Hotel Phu Quoc, Trademark Collection by Wyndham.

Unfortunately, the hotel is fully booked for these dates, so we are unable to accept the following booking:

Booking no.: [ref]
Guests: [names]
Room: [n] [room type]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)

Kindly cancel this booking in your system. We apologise for the inconvenience and hope to welcome your guests on another occasion.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
Vietnamese: `Rất tiếc khách sạn đã hết phòng trong thời gian này, nên khách sạn không thể nhận booking sau:` … `Chị/Anh vui lòng huỷ booking này trên hệ thống giúp khách sạn. Khách sạn xin lỗi vì sự bất tiện và rất mong được đón tiếp khách của Quý Đối tác vào dịp khác.`

## 9c. Booking sold after our stop sale (`--kind stop_sale_decline`)
Dev, 2026-11-26: `sheet-append` said `STOP SALE LEAK` (no row). Reply on the booking's email; `draft-reply` sends it to the partner's stop-sale address itself (MG → roomupdate@mgholiday.com: the booking robot's address bounces). It must name the booking's number and say the dates were on stop sale, with the date and time of the chart from the `STOP SALE LEAK` line. A draft; a person presses Send. English unless the partner wrote in another language.
```
Dear [MG Reservations Team],

Thank you for your booking at HAYA Hotel Phu Quoc, Trademark Collection by Wyndham.

We are unable to accept the following booking, as these dates were already on stop sale in the stop sale chart we sent you on [DD/MM/YYYY] at [HH:MM] (Vietnam time, UTC+7):

Booking no.: [ref]
Guests: [names]
Room: [n] [room type]
Stay: [DD/MM/YYYY] – [DD/MM/YYYY] ([n] nights)
Stopped nights: [DD/MM/YYYY], [DD/MM/YYYY]

Kindly cancel this booking in your system and close these dates as shown in the chart. We apologise for the inconvenience.

Best regards,
Reservations Team
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```

---

## 10. Front office sent a voucher as a link — ask for the PDF (`draft-reply <id> <body> --kind reply --internal`)
Dev, 2026-11-09: front office has to send vouchers as a PDF attached to the email, never a OneDrive / SharePoint link (Odeon 8649178 came as a link twice; row 1609 went to the sheet blank). The reply goes to front office (haya@), the sender of the email; reply on the same email. Gentle: a reminder to a colleague, not a reprimand. Vietnamese, the internal voice (`em`):
```
Chào [chị/anh Tên, or anh/chị when the email has no name],

Em cảm ơn [chị/anh] đã chuyển voucher [Odeon 8649178] sang bộ phận Đặt phòng.

Email này chỉ có link OneDrive, em không mở được voucher. [Chị/Anh] gửi lại giúp em file PDF đính kèm trực tiếp trong email nhé.

Những lần sau, [chị/anh] gửi voucher dạng file PDF đính kèm giúp em, không gửi link ạ.

Em cảm ơn [chị/anh]!

Trân trọng,
Bộ phận Đặt phòng
HAYA Hotel Phu Quoc, Trademark Collection by Wyndham
sales@haya-hotels.com
```
- The ref as the email or the link names it; several vouchers in one email → `các voucher [ref], [ref]`.
- The voucher is already here (row on the sheet, or the PDF in another email): leave out the "gửi lại" paragraph, keep the thanks and the "những lần sau" line.
- `show` opened the link (`[link file saved: …]`): same as above, the voucher is here; the row is written from the file.
- Never Karen's name, never the intake sheet (front office doesn't know it).

---

## What HAYA's sent mail does that Emi does not copy
- Promising something free that isn't written policy ("early check-in … free of charge") — AGENTS.md rule 8.
- Holding replies ("our reservations team is checking … we will send … as soon as possible", "Bộ phận Kinh doanh sẽ gửi … trong thời gian sớm nhất") — rule 9.
- Asking for flight details or arrival time when no transfer was asked for — dev, 2026-10-22.
- A cancel-by time in a reminder ("If payment is not received by 10:00 on …, the booking will be cancelled") — Karen's call.
- The old bank account name "CÔNG TY TNHH MTV DU LỊCH PHUONG NGUYỄN".
- A balance due "48 giờ trước ngày nhận phòng" — the rule is 7 days before check-in.
- Asking a group for details before giving any rate — `inquiries-and-quotes.md` gives rates first (dev, 2026-10-22).
