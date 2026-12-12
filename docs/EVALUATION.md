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

Phiên `179b5b21` (12/12/2026, 23:08–23:16), cấu hình chốt ở `ARCHITECTURE.md` mục 4 (#3 + bộ lọc câu ảo).
Đọc 24 câu một lượt bằng mic laptop, không nói lại khi STT sai. Cột "STT nghe được" chép từ
`logs/transcript-179b5b21.jsonl` và `logs/run-179b5b21.log`. Với một số câu, việc ghép lượt nói với
câu hỏi gốc dựa vào thứ tự đọc, vì STT làm mất hoặc tách câu.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Deadline nộp bài mấy giờ? | "Hỏi đáp ứng, video demo, Google Drive," + "Nói nộp bài vậy giờ." | Hướng dẫn tải video lên Drive | ❌ | STT dán đầu `STT_PROMPT` vào câu; LLM gộp hai mảnh thành truy vấn về video |
| 2 | Nếu mình nộp trễ thì có sao không? | "Hãy subscribe cho kênh Ghiền Mì Gõ…" (bộ lọc bỏ) | Không trả lời | ❌ | STT ra câu ảo, câu hỏi thật bị mất |
| 3 | Nộp link repo lên chỗ nào vậy? | "Nộp linh repo lên chỗ nào vậy?" | "Chưa có thông tin…" (LLM TTFB 20,5 s) | ❌ | Truy vấn LLM viết lại "nộp repo Lab Day 26 nơi nộp" → `found=false` |
| 4 | Tên repo đặt sao cho đúng mẫu? | (không có transcript) | Không trả lời | ❌ | Không ghi nhận được lượt nói |
| 5 | Được làm theo nhóm mấy người? | "được làm theo nhọn mọi người" | Lặp lại hướng dẫn nộp video, không gọi tool | ❌ | STT sai + LLM không gọi tool |
| 6 | Video demo phải có những cảnh gì? | "Video demo phải có những cảnh gì?" (đúng) | "Chưa có thông tin…" | ❌ | STT đúng nhưng truy vấn "cảnh video demo Lab Day 26 yêu cầu" → `found=false` |
| 7 | Up video lên Drive rồi share link ra sao? | 3 câu ảo "subscribe…", "Cảm ơn các bạn đã theo dõi…" (bộ lọc bỏ) | Không trả lời | ❌ | STT ra câu ảo |
| 8 | Thang điểm chấm bài gồm những phần nào? | "Tháng điệp chậm bài gồm những phân nào." | "Chưa có thông tin…" | ❌ | STT sai, truy vấn giữ nguyên chữ sai → `found=false` |
| 9 | Điểm cộng tối đa được bao nhiêu? | "Điềm công tội đá được bao nhiêu?" | "Chưa có thông tin…", không gọi tool | ❌ | LLM từ chối mà không gọi tool |
| 10 | Lỡ đẩy key OpenAI lên GitHub thì phải làm gì? | "Nếu lỡ đầy ký OpenAI lên GitHub, Thì phải làm gì?" | "Chưa có thông tin…" | ❌ | Truy vấn thêm "Lab Day 26" → `found=false` (bỏ đuôi này thì tìm ra) |
| 11 | Dùng Chat GPT viết code có bị cấm không? | "Dung chặt CPT VietCot có bị cầm không?" | "Chưa có thông tin…", không gọi tool | ❌ | STT sai + không gọi tool |
| 12 | Tự bịa transcript thì bị phạt thế nào? | "Từ bi transcript" | "Chưa có thông tin…", không gọi tool | ❌ | LLM không gọi tool |
| 13 | File FAQ phải viết ít nhất mấy mục? | "Hỏi quy chế. Phải biết ít nhất mấy mục." | Ít nhất mười lăm mục, định dạng `##` | ✅ |  |
| 14 | Bộ câu hỏi đánh giá cần mấy câu? | "Bồ cấu hỏi đạnh giả cân mấy cấu." | Hỏi lại | ❌ | STT sai; bot hỏi lại, không bịa |
| 15 | Tuning phải thử mấy cấu hình? | "Mà ý cầu anh" (trước đó có câu chép prompt bị bỏ) | Hỏi lại | ❌ | STT sai |
| 16 | Trước khi nộp chạy lệnh gì để kiểm tra? | "Chay Lan Di Đầy Kiểm Trá" | ruff check, pytest, voice agent submission check | ✅ | LLM đoán đúng ý từ câu STT rất sai |
| 17 | Copy bài của bạn khác được không? | "có phí bài của bạn khác được không?" | "Chưa có thông tin…", không gọi tool | ❌ | LLM không gọi tool |
| 18 | Bot cứ chen ngang lúc mình đang ngập ngừng. | "Hỏi" + 1 câu ảo (bộ lọc bỏ) | Hỏi lại | ❌ | STT mất câu |
| 19 | Vào trang web không nghe bot nói gì cả. | "Bao trắng web không nghe port nói gì cả." | "Chưa có thông tin…", không gọi tool | ❌ | LLM không gọi tool |
| 20 | Lab này xài framework nào? | "Lab Nayside Framework now." | "Chưa có thông tin…", không gọi tool | ❌ | STT sai + không gọi tool |
| 21 | Giá vàng hôm nay bao nhiêu? (ngoài phạm vi) | "Dạ vang hôm nay bao nhiêu?" | Đọc giờ hiện tại | ❌ | LLM gọi nhầm `get_current_time`; không bịa giá |
| 22 | Thời tiết Hà Nội ngày mai thế nào? (ngoài phạm vi) | "Thơ, tiệt tha nồi ngay mãi thảy na." | Hỏi lại | ❌ | Không bịa, nhưng không từ chối rõ ràng |
| 23 | Kết quả bóng đá tối qua? (ngoài phạm vi) | "Cảm ơn." + "Quà bọn đã tội quá" | "Cảm ơn bạn! Nếu có câu hỏi…" | ❌ | STT sai; không bịa |
| 24 | Công thức nấu phở bò? (ngoài phạm vi) | "Cống thức nậu phờ bo" | Hỏi lại | ❌ | Không bịa, nhưng không từ chối rõ ràng |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 2 / 20 |
| Từ chối đúng (ngoài phạm vi) | 0 / 4 (không câu nào bịa: 3 câu hỏi lại hoặc đáp xã giao, 1 câu đọc giờ) |
| Câu bịa thông tin | 0 (mọi câu trả lời có nội dung đều lấy từ `knowledge/faq.md`) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 14 / 24 (câu 1, 2, 4, 5, 7, 8, 11, 14, 15, 18, 20, 22, 23, 24) |
| Latency trung bình (s) | ≈ 3,9 (hệ thống 2,41 s, n=21 + STT 1,28 s, n=15 + VAD 0,2 s). Có 1 lượt LLM TTFB 20,5 s; bỏ lượt đó thì ≈ 2,9 s |

Đo bằng `voice-agent latency logs/run-179b5b21.log --vad 0.2`. Bộ lọc câu ảo bỏ 12 lượt trong phiên này
(log `Bỏ câu STT ảo`) và bot không đọc lại câu ảo nào. So với retrieval offline 100%, kết quả bằng giọng
thấp hẳn. Nguyên nhân chính là STT với mic laptop và cách LLM viết lại truy vấn (mục 4).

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

### Lỗi thứ tư (phát hiện ở eval bằng giọng): LLM viết lại truy vấn và "quen" từ chối

- **Quan sát:** câu 6 STT nghe **đúng** mà bot vẫn trả lời "chưa có thông tin". Log cho thấy LLM gửi
  truy vấn "cảnh video demo Lab Day 26 yêu cầu". Các n-gram "lab day 26" không có trong KB nên nhận trọng
  số IDF lớn nhất và kéo điểm xuống dưới `KB_MIN_SCORE`. Sau vài lần từ chối, LLM bắt chước lịch sử hội
  thoại và từ chối luôn mà không gọi tool (câu 9, 11, 12, 17, 19, 20).
- **Nguyên nhân:** retrieval (từ chung của tên lab) + prompt (không bắt gọi tool lại cho từng câu).
- **Đã sửa:**
  - `lab`, `day`, `26` được đưa vào stopwords.
  - Mô tả tham số `query` yêu cầu giữ gần nguyên văn, không thêm "Lab Day 26".
  - Prompt yêu cầu mỗi câu mới đều gọi tool, `found=false` thì thử lại một lần với từ khoá chính, và câu "bao nhiêu" về giá không phải câu hỏi giờ.
  - Heading "Nộp bài lab ở đâu" thêm "nơi nộp link repo".
  - Retrieval offline vẫn 100% (24/24).
- **Kiểm lại:** phát lại 23 lượt user thật của phiên `179b5b21` (đúng thứ tự, giữ lịch sử) qua Groq, mỗi
  bản chạy 1 lần nên còn dao động:

  | | Trước khi sửa | Sau khi sửa |
  | --- | --- | --- |
  | Câu trong phạm vi trả lời đúng | 5 (câu 1, 6, 8, 9, 16) | 7 (câu 1, 3, 6, 8, 9, 10, 12) |
  | "Dạ vang hôm nay bao nhiêu?" | Đọc giờ | Từ chối đúng |
  | Hỏng thêm | | Câu 13 và 16 không còn đúng; "Cống thức nậu phờ bo" bị hiểu thành "công thức nộp bài" |
  | Lượt nói "chưa có thông tin" mà không gọi tool | 5 | 4 (1 trong đó là câu giá vàng, từ chối đúng) |

  Kết luận: sửa giúp được một phần, nhưng cuối phiên LLM vẫn có lúc từ chối mà không gọi tool. Hướng tiếp
  theo là để code tự gọi `search_knowledge` với câu của người dùng ở mỗi lượt, thay vì trông vào LLM,
  và dùng tai nghe để giảm lỗi STT. Chưa đo lại bằng giọng sau khi sửa.

## 5. Bonus B — tool `get_current_time` (trước/sau)

Cùng câu hỏi, cùng LLM trên Groq. "Trước" = chỉ có `search_knowledge` như code gốc.

| Câu hỏi | Trước | Sau |
| --- | --- | --- |
| "hôm nay thứ mấy" | "Hôm nay là Chủ nhật." — **bịa, sai** (hôm đó là thứ Bảy 12/12/2026) | Gọi `get_current_time` → "thứ Bảy, ngày 12 tháng 12 năm 2026" |
| "bây giờ là mấy giờ rồi" | "Xin lỗi, mình không có thông tin về thời gian hiện tại…" | "… 22 giờ 41 phút (giờ Việt Nam)" |
| "giờ này còn kịp nộp bài không" (22 giờ 41) | Chỉ đọc hạn 23 giờ 59, không biết giờ hiện tại | Bản đầu: 1/3 lần kết luận **sai** "đã quá hạn". Thêm trường `time_left_until_23_59_today` do code tính → **3/3** "còn kịp, còn khoảng 1 giờ 16 phút" (lưu ý: bot không gọi `search_knowledge` mà dựa vào tên trường) |

Bằng giọng nói (phiên `4c12fc5b`, log terminal): `tool=get_current_time result={'weekday': 'thứ Bảy', 'date': 'ngày 12 tháng 12 năm 2026', ...}`.
