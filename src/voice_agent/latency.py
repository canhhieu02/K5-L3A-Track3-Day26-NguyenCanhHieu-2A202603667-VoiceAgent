"""Tính latency từng lượt từ log debug của Pipecat (file ``logs/run-<session>.log``).

Mỗi lượt lấy hai mốc trong log:

- ``User stopped speaking``: Pipecat chốt là người dùng đã nói xong. Với STT kiểu Whisper
  (Groq/OpenAI), mốc này chỉ có **sau khi** STT chép xong đoạn âm thanh.
- ``Bot started speaking``: âm thanh đầu tiên của bot bắt đầu phát.

``system_s`` = hiệu hai mốc (LLM + tool + TTS). Latency người dùng cảm nhận được ước tính bằng
``system_s + STT TTFB + VAD_STOP_SECS``. Phần tính toán viết thuần Python để test offline.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

_LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}) \| \w+ +\| [^-]+- (.*)$")
_STT_TTFB = re.compile(r"(?:Groq|OpenAI)STTService#\d+ TTFB: ([\d.]+)s")
_TRANSCRIPTION = re.compile(r"Transcription: \[(.*)\]")


@dataclass(frozen=True)
class Turn:
    text: str
    system_s: float
    stt_s: float | None

    def perceived(self, vad_stop_secs: float) -> float | None:
        """Ước tính từ lúc ngừng nói đến tiếng bot đầu tiên; None nếu thiếu số STT."""
        return None if self.stt_s is None else self.system_s + self.stt_s + vad_stop_secs


def parse_turns(lines: list[str]) -> list[Turn]:
    """Ghép mốc ``User stopped`` với ``Bot started`` kế tiếp thành một lượt.

    STT TTFB của một lượt là giá trị log gần nhất trước mốc ``User stopped`` hoặc ngay sau nó
    (trước khi bot nói), vì Pipecat có lúc in dòng TTFB sau mốc dừng.
    """
    turns: list[Turn] = []
    stopped: datetime | None = None
    stt: float | None = None
    text = ""
    for line in lines:
        m = _LINE.match(line.strip())
        if not m:
            continue
        ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S.%f")
        msg = m.group(2)
        if hit := _STT_TTFB.search(msg):
            stt = float(hit.group(1))
        elif hit := _TRANSCRIPTION.search(msg):
            text = hit.group(1)
        elif "User stopped speaking" in msg:
            stopped = ts
        elif "Bot started speaking" in msg and stopped is not None:
            turns.append(Turn(text, (ts - stopped).total_seconds(), stt))
            stopped, stt, text = None, None, ""
    return turns


def summarize(values: list[float]) -> tuple[float, float]:
    """(trung bình, p90 theo nearest-rank)."""
    if not values:
        raise ValueError("không có lượt nào để tính")
    xs = sorted(values)
    p90 = xs[min(len(xs) - 1, math.ceil(0.9 * len(xs)) - 1)]
    return sum(xs) / len(xs), p90


def read_turns(path: Path) -> list[Turn]:
    return parse_turns(Path(path).read_text(encoding="utf-8", errors="replace").splitlines())
