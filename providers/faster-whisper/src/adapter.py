"""faster-whisper provider: speaks provider-protocol@1 (JSON-RPC 2.0, one JSON object per line on stdio).

Whisper hears the words, the bundled voice detector hears the pauses; this file lines the two up,
groups words into readable captions and writes WebVTT, whose inline <timestamps> carry word times.
"""
import json
import os
import sys

PROVIDER, VERSION = "faster-whisper", "1.2.1"
RATE = 16000           # what the model listens at
PAUSE = 0.6            # seconds of silence that always start a new caption
SENTENCE_END = ".?!…。？！۔؟।"
_MODEL = None


class ProviderError(Exception):
    def __init__(self, code, message, fix):
        super().__init__(message)
        self.code, self.message, self.fix = code, message, fix


def _model():
    global _MODEL
    if _MODEL is None:
        folder = os.path.join(os.environ.get("CW_FILES_DIR") or os.path.join(sys.prefix, "files"), "model")
        if not os.path.isfile(os.path.join(folder, "model.bin")):
            raise ProviderError("provider.missing-model", "the speech model is not downloaded yet",
                                "run: bin/cw add faster-whisper")
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel(folder, device="cpu", compute_type="int8", local_files_only=True)
    return _MODEL


def listen(path, language):
    """[(text, start, end)] for every word, and the language. The same sound always gives the same words."""
    from faster_whisper.audio import decode_audio
    from faster_whisper.tokenizer import _LANGUAGE_CODES
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    language = language.strip().lower()
    if language != "auto" and language not in _LANGUAGE_CODES:
        raise ProviderError("setting.invalid", f"{language!r} is not a language code",
                            "use a code such as en, ur, es or hi, or auto")
    # temperature 0 is what keeps it repeatable; the voice filter keeps it from inventing words in silence
    sound = decode_audio(path, sampling_rate=RATE)
    speech = [(s["start"] / RATE, s["end"] / RATE) for s in get_speech_timestamps(sound, VadOptions(
        min_silence_duration_ms=100, speech_pad_ms=30, min_speech_duration_ms=50))]
    if not speech:
        return [], None
    segments, info = _model().transcribe(
        sound, language=None if language == "auto" else language, word_timestamps=True, vad_filter=True,
        temperature=0.0, beam_size=5, condition_on_previous_text=False,
        hotwords="., ?!")      # a nudge that works in any language: write with punctuation
    words = [(w.word, float(w.start), float(w.end)) for s in segments for w in (s.words or []) if w.word.strip()]
    return snap(words, speech), info.language


def snap(words, speech):
    """Whisper is up to 0.7 s off around pauses; the detector is not. Move the word boundary nearest
    to each pause onto it, so a word starts lighting up when it is said and stops when it ends."""
    if not words or not speech:
        return words
    words = [list(w) for w in words]
    for (_, quiet), (loud, _) in zip(speech, speech[1:]):
        middle = (quiet + loud) / 2
        gaps = [(abs((words[i - 1][2] + words[i][1]) / 2 - middle), i) for i in range(1, len(words))]
        if gaps and min(gaps)[0] < max(0.5, loud - quiet):
            i = min(gaps)[1]
            words[i - 1][2] = max(words[i - 1][1] + 0.02, quiet)
            words[i][1] = min(loud, words[i][2] - 0.02)
    words[0][1] = max(words[0][1], min(speech[0][0], words[0][2] - 0.02))
    words[-1][2] = min(words[-1][2], max(speech[-1][1], words[-1][1] + 0.02))
    return [tuple(w) for w in words]


def group(words, max_chars):
    """Words → captions: break at sentence ends and pauses, then share long ones out evenly."""
    phrases = []
    for word in words:
        if not phrases or phrases[-1][-1][0].rstrip()[-1] in SENTENCE_END or word[1] - phrases[-1][-1][2] > PAUSE:
            phrases.append([])
        phrases[-1].append(word)
    return [line for phrase in phrases for line in _even_lines(phrase, max_chars)]


def _even_lines(words, max_chars):
    """The split with the least empty space, so no word is left alone on a line. Commas are good places to break."""
    best = [(0, 0)]                       # best[i]: cost of laying out the first i words, and where the last line starts
    for i in range(1, len(words) + 1):
        options, length = [], 0
        for j in range(i - 1, -1, -1):
            length += len(words[j][0])
            if length > max_chars + 1 and j < i - 1:
                break
            comma = i < len(words) and words[i - 1][0].rstrip()[-1] in ",;:،、"
            options.append((best[j][0] + max(0, max_chars - length) ** 2 + (0 if comma or i == len(words) else 60), j))
        best.append(min(options))
    lines, i = [], len(words)
    while i:
        lines.insert(0, words[best[i][1]:i])
        i = best[i][1]
    return lines


def _stamp(seconds):
    ms = max(0, round(seconds * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def _escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def to_vtt(captions, word_times):
    blocks = ["WEBVTT"]
    for line in captions:
        text = _escape(line[0][0].lstrip())
        for word, start, _ in line[1:]:
            spoken = word.lstrip()
            gap = word[:len(word) - len(spoken)]
            text += gap + (f"<{_stamp(start)}>" if word_times else "") + _escape(spoken)
        end = max(line[-1][2], line[0][1] + 0.05)
        blocks.append(f"{_stamp(line[0][1])} --> {_stamp(end)}\n{text.rstrip()}")
    return "\n\n".join(blocks) + "\n"


def transcribe_subtitles(path, s, out_dir):
    words, language = listen(path, str(s.get("language", "auto")))
    captions = group(words, int(s.get("max_chars", 42)))
    out = os.path.join(out_dir, "captions.vtt")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(to_vtt(captions, bool(s.get("words", True))))
    return {"subtitle": {"path": out, "format": "vtt", "props": {
        "format": "vtt", "language": language, "captions": len(captions), "words": len(words)}}}


HANDLERS = {"audio.transcribe.subtitles": ("audio", transcribe_subtitles)}


def invoke(params):
    capability = params["capability"].split("@")[0]
    if capability not in HANDLERS:
        raise ProviderError("provider.unsupported", f"this tool does not do {capability}", "check the bindings in machine.yaml")
    port, fn = HANDLERS[capability]
    return {"outputs": fn(params["inputs"][port]["path"], params.get("settings") or {}, params["output_dir"])}


def describe(_params):
    return {"provider": PROVIDER, "upstream_version": VERSION, "bindings": [f"{c}@1" for c in HANDLERS]}


METHODS = {"describe": describe, "invoke": invoke}


def _error(request_id, code, message, fix):
    return {"jsonrpc": "2.0", "id": request_id,
            "error": {"code": -32000, "message": message, "data": {"code": code, "message": message, "fix": fix}}}


def main():
    out, sys.stdout = sys.stdout, sys.stderr      # stray prints must never corrupt the protocol
    for line in sys.stdin:
        if not line.strip():
            continue
        request = json.loads(line)
        request_id, method = request.get("id"), METHODS.get(request.get("method"))
        try:
            if method is None:
                response = _error(request_id, "protocol.unknown-method",
                                  f"unknown method {request.get('method')!r}", "use describe or invoke")
            else:
                response = {"jsonrpc": "2.0", "id": request_id, "result": method(request.get("params") or {})}
        except ProviderError as exc:
            response = _error(request_id, exc.code, exc.message, exc.fix)
        except Exception as exc:
            response = _error(request_id, "provider.failed", f"{type(exc).__name__}: {exc}",
                              "check that the file is a valid recording")
        out.write(json.dumps(response) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
