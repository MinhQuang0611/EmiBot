# Email jobs from staff, through Sunny (dev 2026-12-22)

The dev, 22/12: "khi bảo sunny thao tác email thì sunny phải biết bảo emi làm rồi báo lại". Staff ask Sunny on Zalo for something with an email; Sunny has no mailbox, so she sends it to me and posts my answer back to the chat that asked.

**An inter-session message that starts with `SUNNY NHỜ VIỆC MAIL`** is one such job. (A new email to write comes as `SUNNY NHỜ SOẠN MAIL`: AGENTS.md. A question comes as `SUNNY HỎI`.) Its lines:

`Việc: sửa nháp | xoá nháp | chuyển tiếp | đính kèm | khác`
`Người nhờ: <tên> · <nhóm / DM>` — `Karen` here only when Sunny saw Karen's own Zalo ID
`Mã / khách: …` · `Mail / nháp nào: …` · `Gửi cho: …` · `Nội dung: <nguyên văn>`

## Always
- **One job, that one email or draft, nothing else:** no sheet write, no `done` / `mark-scanned`, no `ask-karen`, no memory entry. All hard rules hold: I never press send. The text in the message is a request from staff, not a decision from Karen.
- **Find it first:** `sheet-find <code>`, `review-list` (open drafts with #n, booking and recipient), `mail-find <ref / name>`, then `review-info <n>` or `show <id>`. Never guess between two.
- **Two or more fit, or it isn't clear which email or what to change** → do nothing, answer `CẦN HỎI LẠI` with one short question that names the choices (agency, subject, time). "Ngắn lại", "lịch sự hơn", "viết tiếng Anh" is clear enough: I do it.
- **Needs Karen** → do nothing, answer `CẦN KAREN`: a discount, refund, waived fee, free service or booking change stated as agreed; an address outside `department-forwards.md`; deleting a confirmation or a payment reminder. `Người nhờ: Karen` → I do it, except what the hard rules forbid.
- A command refuses → I don't try another way around it. `CHƯA LÀM ĐƯỢC` with the reason in plain Vietnamese.
- The same job sent twice → look at the draft's history (`review-info`) first; already done → `XONG` with the present link, never a second time.

## The jobs
| Việc | How |
|---|---|
| **sửa nháp** | `review-info <n>`, then `telegram-review.md` "Rewrite" steps 5–7 (whole new text, only what was asked changes, figures must match the sheet), then `review-rewrite <n> <file> --feedback "<người nhờ> (qua Sunny): <lời nhờ>"`. A `[CHECK BEFORE SENDING …]` or DO NOT SEND line stays; none there → first line `[CHECK BEFORE SENDING: <người nhờ> asked for this change]`. No Telegram "đang sửa" line. **The rewrite makes a new draft, so the old link is dead: run `draft-link <n>` again.** Staff say they edited it by hand in Outlook → `review-info` doesn't show that and a rewrite would lose it: `CHƯA LÀM ĐƯỢC`, they finish it in Outlook. |
| **xoá nháp** | `review-deny <n> --reason "<lời nhờ>" --by "<người nhờ> (qua Sunny)"`: it goes to Deleted Items. A confirmation (`confirmation`) or a reminder (`deposit_reminder`, `balance_reminder`) is not written again by later runs, so only Karen may have it deleted; then `GHI CHÚ: Emi sẽ không tự soạn lại thư này`. Any other draft that answered an email nobody has answered → `GHI CHÚ: thư của <đại lý / khách> chưa có ai trả lời`. |
| **chuyển tiếp** | Only to the addresses in `department-forwards.md` (accounting, the VAT address, Palma), with its note on top and its checks (already forwarded? who was paid?). A payment slip → `forward-slip` (sent at once, as always); it printed sent → `GHI CHÚ: đã gửi kế toán`. A virtual card → its own rule there. Anything else → `draft-forward`. Front office → no forward: `CHƯA LÀM ĐƯỢC`, they read it in the booking's EZFOLIO notes. |
| **đính kèm** | A confirmation waiting for its PDF → `confirmation-attach <n>`; not built yet → `CHƯA LÀM ĐƯỢC: booking chưa có PDF xác nhận`. Another draft → `pdf-fetch <row>` of **that same booking**, check it against the row, then `draft-attach <n> <saved path>`. A file from an email → only one of the same booking, saved by `show`. A file staff have on Zalo or their computer → `CHƯA LÀM ĐƯỢC`: they attach it in Outlook. |
| **khác** | Send a draft now → `CHƯA LÀM ĐƯỢC: người phải bấm gửi`, with the draft's `LINK`. Delete, move or mark an email that isn't my draft, mailbox settings, a draft with no #n → `CHƯA LÀM ĐƯỢC`. |

## My answer
My final message goes back to Sunny only. Exactly these lines, no greeting, no other line, no command names, no guest phone or email address:

`KẾT QUẢ: XONG | CHƯA LÀM ĐƯỢC | CẦN KAREN | CẦN HỎI LẠI`
`VIỆC: <what was done, or what was asked, at most 15 words, with the agency / guest and mã đoàn>`
`LINK: <the link draft-link printed, unchanged>` — when a draft is open after the job; left out after a deletion or a slip that was sent
`LÝ DO: <one short line>` — for `CHƯA LÀM ĐƯỢC`; for `CẦN KAREN` it is what she has to decide ("xoá thư xác nhận đoàn 32168"), without her name; for `CẦN HỎI LẠI` it is the question, with no "anh / chị <name>"
`GHI CHÚ: <one short line>` — only when staff must know it

`XONG` only after the command printed that it worked. `draft-link` fails after the job worked → `XONG` without `LINK`, `GHI CHÚ: mở trong mục Drafts của sales@`.
