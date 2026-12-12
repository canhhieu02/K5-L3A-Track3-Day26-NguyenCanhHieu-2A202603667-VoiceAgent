"""Bỏ các câu "ảo" mà Whisper sinh ra khi đoạn âm thanh chỉ có tiếng nền.

Các câu dưới đây đều lấy từ transcript thật của lab (phiên 8d104647, 4c12fc5b, a1d7a571,
f5c64af6). Whisper học từ phụ đề YouTube nên khi gặp tiếng ồn hay "chép" câu cuối video; ở
phiên a1d7a571 bot còn đọc lại nguyên câu quảng cáo đó. Ngoài ra Whisper đôi khi chép lại
phần đầu của ``STT_PROMPT`` (phiên f5c64af6: "Hỏi đáp về quy chế lạc của mình").
"""

from __future__ import annotations

from loguru import logger
from pipecat.frames.frames import Frame, TranscriptionFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from .knowledge import normalize

# So khớp trên chuỗi đã chuẩn hoá (chữ thường, bỏ dấu).
HALLUCINATION_MARKERS = (
    "subscribe",
    "ghien mi go",
    "la la school",
    "dang ky kenh",
    "khong bo lo nhung video",
    "cam on cac ban da theo doi",
    "hen gap lai cac ban",
)
PROMPT_ECHO_WORDS = 4  # trùng từ 4 từ đầu của STT_PROMPT trở lên mới coi là chép prompt
MIN_WORDS_AFTER_ECHO = 4  # sau khi cắt phần chép, còn ít hơn số này thì bỏ cả câu


def _strip_prompt_echo(text: str, stt_prompt: str) -> str:
    """Cắt phần đầu câu trùng với phần đầu STT_PROMPT (so sánh từng từ đã chuẩn hoá)."""
    head = normalize(stt_prompt).split()
    words = text.split()
    k = 0
    while k < len(words) and k < len(head) and normalize(words[k]) == head[k]:
        k += 1
    return text if k < PROMPT_ECHO_WORDS else " ".join(words[k:])


def clean_transcription(text: str, stt_prompt: str = "") -> str | None:
    """Trả câu đã làm sạch, hoặc None nếu cả câu là câu ảo và nên bỏ."""
    norm = normalize(text)
    if not norm:
        return text
    if any(marker in norm for marker in HALLUCINATION_MARKERS):
        return None
    stripped = _strip_prompt_echo(text, stt_prompt)
    if stripped is text:
        return text
    return stripped if len(stripped.split()) >= MIN_WORDS_AFTER_ECHO else None


def is_stt_hallucination(text: str, stt_prompt: str = "") -> bool:
    return clean_transcription(text, stt_prompt) is None


class HallucinationFilter(FrameProcessor):
    """Đặt ngay sau STT: bỏ hoặc làm sạch TranscriptionFrame ảo; frame khác cho đi qua."""

    def __init__(self, stt_prompt: str = "", **kwargs):
        super().__init__(**kwargs)
        self._stt_prompt = stt_prompt

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, TranscriptionFrame):
            cleaned = clean_transcription(frame.text, self._stt_prompt)
            if cleaned is None:
                logger.info("Bỏ câu STT ảo: {!r}", frame.text)
                return
            if cleaned != frame.text:
                logger.info("Cắt phần chép STT_PROMPT: {!r} -> {!r}", frame.text, cleaned)
                frame.text = cleaned
        await self.push_frame(frame, direction)
