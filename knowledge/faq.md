# Trợ lý quy chế Lab Day 26 — FAQ

Nguồn: tài liệu chính thức của lab Day 26 Voice Agent (README.md, CHECKPOINTS.md, RUBRIC.md,
RULES.md, SUBMISSION.md). Mỗi mục bắt đầu bằng "## Câu hỏi", câu trả lời viết thành văn xuôi
ngắn để TTS đọc dễ nghe.

## Hạn chót deadline nộp bài lab là mấy giờ, ngày nào?
Hạn nộp là hai mươi ba giờ năm mươi chín phút ngày làm lab, theo giờ Việt Nam. Coach có thể gia hạn thêm tối đa bốn mươi tám giờ.

## Nộp bài muộn, nộp trễ sau deadline thì bị xử lý thế nào?
Bài nộp sau deadline, kể cả sau khi đã được gia hạn, sẽ được xử lý theo quy định của coach và của chương trình.

## Nộp bài lab ở đâu, nơi nộp link repo là chỗ nào?
Mỗi cá nhân tự nộp đường link repo GitHub lên LMS, kể cả khi làm nhóm. Ai không nộp trên LMS thì bị tính là chưa nộp bài.

## Đặt tên repo GitHub như thế nào cho đúng?
Bài cá nhân đặt tên theo mẫu K5, gạch ngang, lớp L3A hoặc L3B, gạch ngang Track3, gạch ngang Day26, gạch ngang họ tên không dấu, gạch ngang mã số sinh viên, gạch ngang VoiceAgent. Bài nhóm thay họ tên và mã số bằng tên nhóm. Đặt sai tên repo bị trừ năm điểm.

## Lab làm cá nhân hay làm nhóm, nhóm mấy người?
Lab có thể làm cá nhân hoặc nhóm từ hai đến ba người. Làm nhóm thì chỉ dùng một repo của trưởng nhóm và phải điền đủ file TEAM.

## Video demo cần quay những tình huống nào?
Video dài từ một đến hai phút, quay màn hình có tiếng. Video phải có một câu trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối và một lần người dùng ngắt lời bot.

## Tải video demo lên đâu và chia sẻ link thế nào?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link vào file report README. Không có link hoặc link không mở được thì mất toàn bộ hai mươi lăm điểm phần demo.

## Bài lab được chấm điểm theo tiêu chí nào?
Bài chấm trên thang một trăm điểm. Demo chạy được end-to-end hai mươi lăm điểm, grounding hai mươi lăm điểm, tuning có số liệu hai mươi điểm, tài liệu kiến trúc và đánh giá mười lăm điểm, chất lượng repo mười lăm điểm.

## Điểm cộng bonus tối đa được bao nhiêu?
Bonus tối đa mười điểm, dùng để bù điểm bị mất ở phần bắt buộc, tổng điểm cuối cùng không quá một trăm. Muốn có bonus phải làm ít nhất một bài nâng cao, có code, có test mới và có số liệu trước sau.

## Lỡ commit API key hoặc file env lên GitHub thì sao?
Commit API key hoặc file env sẽ bị không điểm phần chất lượng repo. Phải thu hồi key đó ngay ở trang của nhà cung cấp, chỉ xoá commit là chưa đủ.

## Có được dùng AI như Chat GPT hay Claude để viết code làm bài không?
Được dùng AI để viết code và tài liệu, nhưng phải khai báo công cụ và phần đã dùng trong file report README. Bạn phải giải thích được mọi phần mình nộp.

## Bịa số liệu latency hoặc transcript thì bị trừ điểm gì?
Số liệu latency, transcript và số liệu đánh giá phải đo thật, không được để AI tạo ra. Số liệu hoặc transcript bịa đặt sẽ bị không điểm ở mọi mục dùng số liệu đó.

## Knowledge base cần tối thiểu bao nhiêu mục?
File knowledge faq cần ít nhất mười lăm mục. Mỗi mục bắt đầu bằng hai dấu thăng và một câu hỏi, bên dưới là câu trả lời ngắn từ một đến ba câu.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu?
File eval questions cần ít nhất mười lăm câu, trong đó ít nhất ba câu ngoài phạm vi có expect bằng null. Lệnh voice agent eval phải đạt độ chính xác từ tám mươi phần trăm trở lên.

## Phần tuning cần thử bao nhiêu cấu hình?
Cần thử ít nhất ba cấu hình, ví dụ đổi VAD, model, giọng đọc hoặc số token tối đa. Mỗi cấu hình hỏi cùng ít nhất năm câu, đo latency thật và ghi vào mục bốn của file ARCHITECTURE.

## Lệnh nào để tự kiểm tra trước khi nộp bài?
Chạy ruff check và pytest, sau đó chạy voice agent submission check. Lệnh này kiểm tra tài liệu không còn chữ TODO, đủ số mục knowledge base và câu eval, retrieval đạt tám mươi phần trăm, có link video Google Drive và file env không bị commit.

## Có được chép knowledge base hay bài của bạn khác không?
Được trao đổi ý tưởng và cách gỡ lỗi với nhau. Không được chép knowledge base, bộ câu hỏi eval, số liệu, tài liệu hoặc video của người khác. Bài mẫu trong thư mục examples chỉ để tham khảo, không được nộp lại.

## Bot hay cắt lời khi mình đang ngập ngừng thì sửa thế nào?
Tăng biến VAD stop secs trong file env dần từ mặc định không phẩy hai giây lên khoảng không phẩy sáu đến một giây. Giá trị lớn hơn giúp bot chờ lâu hơn nhưng trả lời chậm hơn.

## Mở trang web mà không nghe thấy tiếng bot thì làm sao?
Hãy cho phép trình duyệt dùng micro và mở bằng địa chỉ localhost cổng bảy tám sáu không, không dùng địa chỉ IP, vì WebRTC cần secure context. Nếu bot tự ngắt vì nghe tiếng loa của chính nó thì đeo tai nghe.

## Lab dùng framework gì và cần những API key nào?
Lab dùng Pipecat, một framework mã nguồn mở bằng Python. Cách nhanh nhất chỉ cần một OpenAI API key dùng chung cho nhận dạng giọng nói, mô hình ngôn ngữ và đọc giọng nói.
