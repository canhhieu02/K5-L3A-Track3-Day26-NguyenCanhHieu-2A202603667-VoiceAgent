# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (24/24)
```

Lần chạy đầu với KB bản nháp chỉ đạt 75% (18/24). Sửa heading (thêm từ người dùng hay nói:
"deadline", "nộp trễ", "mấy người", "điểm cộng", "Chat GPT") và bỏ cụm "kết quả" khỏi câu trả lời
làm câu "kết quả bóng đá tối qua" bị nhận nhầm, rồi chạy lại.

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

Ba lỗi lấy từ các phiên nói thật (`8d104647`, `4c12fc5b`), cấu hình Groq + Piper.

| # | Lỗi quan sát | Nguyên nhân | Đã làm | Kết quả |
| --- | --- | --- | --- | --- |
| 1 | STT ghi ra câu không ai nói: "Hãy subscribe cho kênh Ghiền Mì Gõ để không bỏ lỡ những video hấp dẫn", "Cảm ơn các bạn đã theo dõi" | **STT + VAD**: Whisper "bịa chữ" khi đoạn âm thanh chỉ có tiếng nền; VAD gửi đoạn đó vì mic thu tiếng phòng | Thêm `STT_PROMPT` (thuật ngữ của lab); khuyến nghị tai nghe có mic, `VAD_CONFIDENCE=0.8` | A/B 2 giây tiếng ồn: không prompt → "Cảm ơn."; có prompt → "Cảm ơn các bạn đã theo dõi và hẹn gặp lại." ⇒ prompt **không** chữa được lỗi này; cách đúng là xử lý đầu vào âm thanh |
| 2 | Từ tiếng Anh bị nghe sai: "tuning" → "Tấn Nính", "giá vàng" → "Dạ vang", "thứ mấy" → "thư mây" | **STT**: Whisper tiếng Việt yếu với từ mượn tiếng Anh và giọng nói nhanh | `STT_PROMPT`; prompt LLM dặn đoán ý gần nhất | Với giọng Piper: "Thắng ngọc là 23h59" → "Hắn nộp là 23h59" (gần "Hạn nộp" hơn). LLM vẫn hỏi lại "Tấn Nính…" (3/3) — an toàn, không bịa |
| 3 | "Dạ vang hôm nay là bao nhiêu?" → bot đọc **giờ hiện tại** thay vì từ chối | **Prompt**: quy tắc cũ "câu hỏi về thứ, ngày, giờ hiện tại thì gọi get_current_time" làm LLM bám chữ "hôm nay" | Sửa quy tắc 3, 6, 7 trong `prompts.py` (chỉ gọi tool giờ khi hỏi chính ngày giờ; giá/thời tiết đi qua `search_knowledge`; không thêm lời khuyên) | Chạy lại trên Groq, mỗi câu 3 lần (bảng dưới) |

Trước/sau khi sửa prompt (LLM `openai/gpt-oss-120b`, đầu vào là câu STT nghe được thật):

| Câu đầu vào | Trước | Sau |
| --- | --- | --- |
| "Dạ vang hôm nay là bao nhiêu?" | 0/3 từ chối (cả 3 lần đọc giờ) | **3/3** từ chối, có gọi `search_knowledge` |
| "giá vàng hôm nay bao nhiêu", "thời tiết hôm nay thế nào" | 6/6 từ chối, nhưng chỉ 2/6 lần gọi tool trước | 6/6 từ chối, **6/6** gọi tool |
| "deadline nộp bài, la bậy giờ" | Đúng, nhưng 3/3 lần **thêm** lời khuyên không có trong tài liệu | **3/3** đúng, không thêm |
| "Hôm nay thư mây", "Tấn Nính phải thử mậy cậu hình" | Hỏi lại 6/6 | Hỏi lại 6/6 (chưa cải thiện) |

## 5. Bonus B — tool `get_current_time` (trước/sau)

Cùng câu hỏi, cùng LLM trên Groq. "Trước" = chỉ có `search_knowledge` như code gốc.

| Câu hỏi | Trước | Sau |
| --- | --- | --- |
| "hôm nay thứ mấy" | "Hôm nay là Chủ nhật." — **bịa, sai** (hôm đó là thứ Bảy 12/12/2026) | Gọi `get_current_time` → "thứ Bảy, ngày 12 tháng 12 năm 2026" |
| "bây giờ là mấy giờ rồi" | "Xin lỗi, mình không có thông tin về thời gian hiện tại…" | "… 22 giờ 41 phút (giờ Việt Nam)" |
| "giờ này còn kịp nộp bài không" (22 giờ 41) | Chỉ đọc hạn 23 giờ 59, không biết giờ hiện tại | Bản đầu: 1/3 lần kết luận **sai** "đã quá hạn". Thêm trường `time_left_until_23_59_today` do code tính → **3/3** "còn kịp, còn khoảng 1 giờ 16 phút" (lưu ý: bot không gọi `search_knowledge` mà dựa vào tên trường) |

Bằng giọng nói (phiên `4c12fc5b`, log terminal): `tool=get_current_time result={'weekday': 'thứ Bảy', 'date': 'ngày 12 tháng 12 năm 2026', ...}`.
