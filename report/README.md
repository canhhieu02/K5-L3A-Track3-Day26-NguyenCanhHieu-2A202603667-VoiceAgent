# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Cảnh Hiếu - 2A202603667
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Trợ lý quy chế và hướng dẫn nộp bài Lab Day 26 (nguồn: tài liệu chính thức của lab)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1NMpXAlHZkuwhAuKhKD56srlhQ7UAF48L/view?usp=sharing

## Phần đã làm

- **CP1–CP2:** chạy bot Pipecat; knowledge base 20 mục (`knowledge/faq.md`), lấy từ tài liệu của lab.
- **CP3:** bộ eval 24 câu, có 4 câu ngoài phạm vi; retrieval offline đạt 100% (24/24).
- **CP4:** đo 4 cấu hình tuning, chốt `VAD_CONFIDENCE=0.8`; thêm bộ lọc câu ảo của Whisper (`stt_filter.py`) và lệnh `voice-agent latency`.
- **CP5:** đánh giá bằng giọng 24 câu (`docs/EVALUATION.md`), phân tích 4 lỗi, sửa prompt và retrieval.
- **Bonus B:** tool `get_current_time` (giờ Việt Nam), có so sánh trước/sau.
- **Ngoài đề:** chuyển sang stack miễn phí Groq (STT + LLM) + Piper (TTS offline), thêm `STT_PROMPT`.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus) | Soạn nháp `knowledge/faq.md` và `eval/questions.json` từ tài liệu lab; viết code và test: provider Groq/Piper, `STT_PROMPT`, tool `get_current_time`, bộ lọc câu ảo, lệnh `voice-agent latency`, sửa prompt và retrieval; đọc log của các phiên chạy thật để tính latency và chấm từng câu; soạn nội dung `ARCHITECTURE.md` và `docs/EVALUATION.md` từ các số liệu đó |

Các phiên nói chuyện với bot (baseline, 3 cấu hình tuning, 24 câu eval, video demo) do tôi tự nói vào mic. Mọi số
latency, transcript và kết quả đánh giá đều lấy từ log của chính các phiên đó (`logs/`, không commit), không do AI
tự tạo. Việc tôi tự ghi nhận chỉ có số lần bị cắt lời.
