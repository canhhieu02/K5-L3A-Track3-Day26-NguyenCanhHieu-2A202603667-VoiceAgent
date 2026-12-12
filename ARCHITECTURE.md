# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```mermaid
flowchart LR
    MIC(["🎙️ Mic trình duyệt"]) -->|WebRTC| IN["transport.input"]
    IN --> STT["STT<br/>gpt-4o-transcribe"]
    STT --> UA["user aggregator<br/>Silero VAD + smart-turn"]
    UA --> LLM["LLM<br/>gpt-4.1-mini"]
    LLM <-->|tool| KB[("search_knowledge<br/>knowledge/faq.md · 20 mục")]
    LLM <-->|tool| CLK["get_current_time<br/>giờ Việt Nam"]
    LLM --> TTS["TTS<br/>gpt-realtime-2.1-mini"]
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
| STT | OpenAI `gpt-4o-transcribe` | `STT_PROVIDER=openai`, `AGENT_LANGUAGE=vi` | Chỉ cần một OpenAI key; nhận dạng tiếng Việt tốt, kể cả từ tiếng Anh xen vào (repo, deadline, LMS) |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Hỗ trợ function calling ổn định, token đầu nhanh hơn `gpt-4.1`; nhiệt độ thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini`, giọng `marin` | `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt | Streaming, cùng key; giọng `marin` đọc tiếng Việt rõ |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giá trị `VAD_STOP_SECS` cuối cùng chọn theo bảng tuning ở mục 4 |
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
  gọi `search_knowledge` trước và chỉ dùng thông tin tool trả về.
- **Khi nào gọi tool:** câu hỏi kiến thức → `search_knowledge`; câu hỏi thứ/ngày/giờ →
  `get_current_time`; câu cần cả hai (ví dụ "giờ này còn kịp nộp không") → gọi cả hai rồi kết hợp.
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

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Offline: 4/4 câu ngoài phạm vi trả `found=false` (`voice-agent eval`). Bằng giọng: TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 trong prompt) | TODO |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới; transcript ghi `interrupted=true` | TODO |
| Provider lỗi 401/429/timeout | Báo lỗi trước khi chạy: `voice-agent check --online` in "key bị từ chối" hoặc "hết quota"; lỗi giữa phiên hiện trong log terminal | TODO |
| Người dùng im lặng lâu | Bot chờ, không tự nói (chưa làm bonus D) | TODO |

## 6. Reproducibility

- Python 3.12.10 (Windows 11), `pipecat-ai` 1.18.0 (cài bằng `python -m pip install -e ".[dev]"`).
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` giọng `marin`.
- Lệnh: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`.
- Kiểm tra offline: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`.
- Điều kiện đo latency: TODO
