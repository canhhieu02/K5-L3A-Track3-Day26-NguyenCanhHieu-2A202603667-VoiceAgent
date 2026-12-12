# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```mermaid
flowchart LR
    MIC(["🎙️ Mic trình duyệt"]) -->|WebRTC| IN["transport.input"]
    IN --> STT["STT · Groq<br/>whisper-large-v3-turbo"]
    STT --> F["lọc câu ảo"] --> UA["user aggregator<br/>Silero VAD + smart-turn"]
    UA --> LLM["LLM · Groq<br/>openai/gpt-oss-120b"]
    LLM <-->|tool| KB[("search_knowledge<br/>knowledge/faq.md · 20 mục")]
    LLM <-->|tool| CLK["get_current_time<br/>giờ Việt Nam"]
    LLM --> TTS["TTS · Piper (offline)<br/>vi_VN-25hours_single-low"]
    TTS --> OUT["transport.output"] -->|WebRTC| SPK(["🔊 Loa"])
    OUT --> AA["assistant aggregator"]
    UA -.->|user| LOG[("logs/transcript-*.jsonl")]
    AA -.->|assistant, interrupted| LOG
```

- **Domain:** quy chế và hướng dẫn nộp bài của chính lab Day 26 Voice Agent (hạn nộp, đặt tên
  repo, video demo, thang điểm, bonus, quy định dùng AI, lỗi kỹ thuật thường gặp).
- **Người dùng mục tiêu:** học viên K5 Track 3 đang làm lab, cần hỏi nhanh bằng giọng thay vì
  mở nhiều file `.md`.
- **Trong phạm vi:** những gì ghi trong `README.md`, `CHECKPOINTS.md`, `RUBRIC.md`, `RULES.md`,
  `SUBMISSION.md` (20 mục trong `knowledge/faq.md`), cộng với thứ/ngày/giờ hiện tại qua tool
  `get_current_time`.
- **Ngoài phạm vi:** mọi câu không có trong tài liệu (giá vàng, thời tiết, bóng đá, nấu ăn...),
  điểm cụ thể của từng học viên, chính sách nộp muộn chi tiết của coach.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Groq `whisper-large-v3-turbo` | `STT_PROVIDER=groq`, `AGENT_LANGUAGE=vi`, `STT_PROMPT` (thuật ngữ của lab) | Free tier của Groq, không tốn tiền; Whisper nhận dạng được tiếng Việt. Cấu hình OpenAI `gpt-4o-transcribe` vẫn dùng được qua `.env` |
| LLM | Groq `openai/gpt-oss-120b` | `LLM_PROVIDER=groq`, `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300`, `reasoning_effort=low` | Cùng key Groq với STT; có function calling; mức suy luận low để token đầu nhanh; nhiệt độ thấp để bám tài liệu |
| TTS | Piper offline, giọng `vi_VN-25hours_single-low` | `TTS_PROVIDER=piper`, `TTS_SPEED=1.0` (đổi thành `length_scale = 1 / TTS_SPEED`) | Miễn phí, không cần key, chạy trên CPU. Thử offline: tổng hợp 5,12 giây âm thanh mất 0,25 giây. Giọng `vi_VN-vais1000-medium` bị loại vì báo `Missing phoneme` (mất thanh điệu) |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.8`, `ALLOW_INTERRUPTIONS=true` | Chọn theo bảng tuning ở mục 4 (cấu hình #3) |
| Lọc câu ảo | `HallucinationFilter` (`src/voice_agent/stt_filter.py`), đặt giữa STT và user aggregator | Danh sách câu ảo + `STT_PROMPT` | Whisper sinh câu kiểu "Hãy subscribe cho kênh…" khi chỉ có tiếng nền; bộ lọc bỏ câu đó trước khi tới LLM |
| Knowledge base | 20 mục, nguồn: tài liệu chính thức của lab trong repo | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | `voice-agent eval` đạt 100% (24/24) với ngưỡng mặc định, không cần chỉnh |
| Tool thứ hai | `get_current_time` (bonus B) | Không có tham số, UTC+7 cố định | Câu hỏi kiểu "bây giờ còn kịp nộp không" cần thời điểm hiện tại, KB tĩnh không có |

Cấu hình agent trong `.env` (không commit):

```dotenv
AGENT_NAME=Trợ lý quy chế Lab Day 26
AGENT_GREETING=Chào bạn, mình là trợ lý quy chế lab Day 26. Bạn cần hỏi gì về cách làm và nộp bài?
AGENT_PERSONA=Bạn thân thiện, nói ngắn gọn như một trợ giảng. Không tự đưa ra hạn nộp hay điểm số ngoài tài liệu; câu hỏi về điểm cá nhân thì khuyên liên hệ coach.
```

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt, tối đa 3 câu,
  không markdown/emoji/gạch đầu dòng (vì câu trả lời sẽ được đọc); mọi câu hỏi kiến thức **phải**
  gọi `search_knowledge` trước, chỉ dùng thông tin tool trả về và không thêm lời khuyên ngoài tài
  liệu. Câu người dùng do STT chép lại nên prompt dặn LLM đoán ý gần nhất khi bị sai chính tả,
  chỉ hỏi lại khi thật sự không đoán được.
- **Khi nào gọi tool:** câu hỏi kiến thức → `search_knowledge`; **chỉ** câu hỏi chính thứ/ngày/giờ →
  `get_current_time`. Câu về giá cả, thời tiết, tin tức dù có chữ "hôm nay" vẫn đi qua
  `search_knowledge` (sửa sau lỗi thật "giá vàng hôm nay" bị đọc giờ, xem `docs/EVALUATION.md` mục 4).
  `get_current_time` trả sẵn `time_left_until_23_59_today` để LLM không phải tự so sánh giờ.
  Chào hỏi, cảm ơn, tạm biệt thì không gọi tool.
- **`found=false`:** `search_knowledge` (`src/voice_agent/tools.py`) trả `results=[]` khi không
  mục nào đạt `KB_MIN_SCORE`, nên LLM không có dữ liệu để bịa. Prompt bắt nói đúng câu
  "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý hỏi chủ đề khác.
- **Chống trả lời ngoài tài liệu:** `LLM_TEMPERATURE=0.3`; persona không chứa kiến thức (kiến thức
  chỉ nằm trong `knowledge/faq.md`); 4 câu ngoài phạm vi trong eval đều cho `found=false`.
- **Log:** transcript chỉ ghi `ts`, `session`, `role`, `text`, cờ `interrupted`/`greeting`
  (`src/voice_agent/transcript.py`). Không ghi audio, API key hay thông tin máy. `logs/*` và
  `.env` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

Cách đo: latency TB = thời gian hệ thống trung bình từ log Pipecat (mốc "User stopped speaking" → "Bot started speaking", mốc đầu chỉ có sau khi STT xong) + STT TTFB trung bình + `VAD_STOP_SECS`. Bot tự ghi log debug mỗi phiên ra `logs/run-<session>.log`; lệnh `voice-agent latency logs/run-<session>.log` in từng lượt, TB và p90 (code: `src/voice_agent/latency.py`). Số lần bị cắt lời do người nói tự ghi nhận. 5 câu cố định: deadline, video demo, số cấu hình tuning, giá vàng (ngoài phạm vi), hôm nay thứ mấy.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline: Groq + Piper, `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7` | ≈ 3,5 | 0 | 2 / 5 | Hệ thống 2,04 s ("User stopped" → "Bot started") + STT TTFB 1,22 s + VAD 0,2 s. 3 câu sai đều do STT: "tuning" → "Tấn Nính", "giá vàng" → "Dạ vang" (LLM gọi nhầm `get_current_time`). Câu có tool chậm hơn (2–3,9 s). Phiên `4c12fc5b` |
| 1 | `STT_MODEL=whisper-large-v3` (bản không turbo), còn lại như #0 | ≈ 3,6 | 0 | 2 / 5 | Hệ thống 2,00 s + STT TTFB 1,37 s (log chỉ có 2 giá trị) + VAD 0,2 s. STT **không** tốt hơn: "deadline" → "Bịt lại" (bot đọc giờ còn lại, không nói 23 giờ 59), "tuning…" mất hẳn, thay bằng câu ảo "Hãy subscribe cho kênh Ghiền Mì Gõ" và bot **lặp lại** câu đó, "giá vàng" → "Dạ vang" (bot hỏi lại, không còn đọc giờ nhờ prompt mới). Đúng: video demo, thứ mấy. Phiên `a1d7a571` |
| 2 | `VAD_STOP_SECS=0.6`, còn lại như #0 | ≈ 5,2 | 0 | 3 / 5 | Hệ thống 2,91 s + STT TTFB 1,67 s (log chỉ có 1 giá trị) + VAD 0,6 s. Chậm hơn rõ: chờ im lặng lâu hơn và hệ thống cũng chậm hơn (2 câu > 3,8 s). Đúng: deadline ("Đít là nộp bài" vẫn tìm ra), video demo, thứ mấy. Sai: "tuning…" thành "Hỏi đáp về quy chế lạc của mình", tức Whisper **chép lại phần đầu `STT_PROMPT`**; "giá vàng" → "Dạ Vang… báo nhiễu", bot trả lời về hạn nộp thay vì từ chối. Không bị cắt lời, giống #0 nên 0,6 s không đổi được gì ở mặt này. Phiên `f5c64af6` |
| 3 | `VAD_CONFIDENCE=0.8`, còn lại như #0 | ≈ 3,6 | 0 | 2 / 5 | Hệ thống 2,06 s + STT TTFB 1,29 s (n=4) + VAD 0,2 s. **Không có lượt ảo nào** (#0 có 2, #1 có 1, #2 có 1 lượt chép prompt) và là lần duy nhất STT nghe ra câu tuning ("Thế nên phải thử mấy cậu hình" → trả lời đúng ba cấu hình). Sai: "deadline hôm nay là 7 giờ" → bot từ chối; "Dạ vang" → bot đọc giờ còn lại (lỗi prompt vẫn lặp lại khi chạy thật); "Hôm nay thử mị" → bot nhắc lại câu trả lời tuning. Phiên `d5f3f9df` |

Kết luận cấu hình chốt và trade-off: **chốt #3** — Groq `whisper-large-v3-turbo` + `openai/gpt-oss-120b` + Piper, `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.8`, `ALLOW_INTERRUPTIONS=true`, cộng bộ lọc câu ảo sau STT (`src/voice_agent/stt_filter.py`).

- `VAD_STOP_SECS=0.6` (#2) chậm thêm ≈ 1,7 s mà không bớt cắt lời (cả 4 cấu hình đều 0 lần), nên giữ 0,2 s.
- `whisper-large-v3` (#1) không nghe tiếng Việt tốt hơn bản turbo trong 5 câu này, nên giữ turbo.
- `VAD_CONFIDENCE=0.8` (#3) giữ nguyên latency của baseline mà loại hết các lượt ảo do tiếng nền. Đổi lại, nếu nói nhỏ quá thì VAD có thể bỏ qua câu nói.
- Số câu đúng 2–3/5 ở mọi cấu hình chủ yếu do STT nghe sai từ tiếng Anh ("deadline", "tuning") và cụm "giá vàng". Mỗi cấu hình chỉ có 5 câu nên chênh 1 câu chưa đủ kết luận về độ chính xác.
- Sau tuning thêm bộ lọc câu ảo (không phải biến tuning nên không đưa vào bảng). Chạy lại trên **toàn bộ 64 lượt người dùng thật** trong `logs/`: bỏ 19 lượt ảo ("Hãy subscribe cho kênh…", "Cảm ơn các bạn đã theo dõi", chép `STT_PROMPT`), cắt phần prompt bị chép ở 1 lượt có câu hỏi thật phía sau, không chặn câu hỏi nào. Có test trong `tests/test_stt_filter.py`.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có. Offline: 4/4 câu `found=false` (`voice-agent eval`). Bằng giọng (phiên `4c12fc5b`): "giá vàng" bị STT nghe thành "Dạ vang" và LLM đọc giờ → đã sửa prompt; chạy lại cùng câu trên Groq: 3/3 từ chối đúng |
| STT nghe sai / câu mơ hồ | Đoán ý gần nhất; không đoán được thì hỏi lại một câu ngắn (quy tắc 6) | Có. "Tấn Nính phải thử mậy cậu hình" → "Bạn có thể nói rõ hơn câu hỏi của mình được không?" (phiên `4c12fc5b`); không bịa câu trả lời |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới; transcript ghi `interrupted=true` | Có. Phiên `8d104647`: 4 lượt `interrupted=true`, log có `broadcasting interruption`. Rủi ro: tiếng nền cũng ngắt được bot → dùng tai nghe |
| Provider lỗi 401/429/timeout | Báo lỗi trước khi chạy: `voice-agent check --online` in "key bị từ chối" hoặc "hết quota"; lỗi giữa phiên hiện trong log terminal | Có (trước khi chạy). Key Groq giả → `✗ groq: key bị từ chối (HTTP 401)`; thiếu key → `Thiếu GROQ_API_KEY`; endpoint chết → `không kết nối được (ConnectError)`. Chưa gặp 429/timeout giữa phiên |
| Người dùng im lặng lâu | Bot chờ, không tự nói (chưa làm bonus D) | Có. Phiên `4c12fc5b`: im lặng 130 giây sau lượt bot cuối, bot không nói gì |

## 6. Reproducibility

- Python 3.12.10 (Windows 11), `pipecat-ai` 1.18.0, `groq` 1.7.0, `piper-tts` 1.9.1 (cài bằng `python -m pip install -e ".[dev]"`).
- Model: STT Groq `whisper-large-v3-turbo`, LLM Groq `openai/gpt-oss-120b`, TTS Piper `vi_VN-25hours_single-low`.
  Giọng Piper (~63MB) tự tải về `~/.cache/pipecat/piper` ở lần chạy đầu.
- Lệnh: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`.
- Kiểm tra offline: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`.
- Điều kiện đo latency: laptop Intel Core i5-10300H, RAM 16 GB, Windows 11; mạng Wi-Fi; Groq (STT, LLM) là
  dịch vụ cloud, Piper chạy trên CPU của máy; trình duyệt Chrome tại `localhost:7860/client`; log debug
  của Pipecat (`enable_metrics=True`). Số liệu lấy từ log terminal của từng phiên (`logs/`, không commit).
