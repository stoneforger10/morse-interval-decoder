# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import hashlib
import json
import re
import struct

from genlayer import *


MORSE = dict(zip(
    ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. "
    "----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.".split(),
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
))
PATH = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/[0-9a-f]{40}/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.wav")
DIGEST = re.compile(r"[0-9a-f]{64}")
LIMIT = 160_044


def measure(body):
    # Canonical 8 kHz mono PCM with a 44-byte header, in 40-sample (5 ms) blocks.
    if not 124 <= len(body) <= LIMIT or (len(body) - 44) % 80:
        raise ValueError("Invalid WAV size")
    if (body[:4] != b"RIFF" or body[8:16] != b"WAVEfmt " or body[36:40] != b"data"
            or struct.unpack_from("<I", body, 4)[0] != len(body) - 8
            or struct.unpack_from("<IHHIIHH", body, 16) != (16, 1, 1, 8000, 16000, 2, 16)
            or struct.unpack_from("<I", body, 40)[0] != len(body) - 44):
        raise ValueError("Expected 8 kHz mono PCM-16")
    runs = []
    active = False
    for offset in range(44, len(body), 80):
        block = struct.unpack_from("<40h", body, offset)
        on = sum(abs(sample) >= 1024 for sample in block) >= 8
        if on != active:
            runs.append(0)
            active = on
        if runs:
            runs[-1] += 1
    if runs and not active:
        runs.pop()
    return runs


def duration(ticks, unit, multiples):
    # A duration within 20% of the nominal length is inclusive at both ends.
    for multiple in multiples:
        if 4 * multiple * unit <= 5 * ticks <= 6 * multiple * unit:
            return multiple
    return 0


def read_at_speed(runs, unit):
    text = []
    mark = ""
    for i, ticks in enumerate(runs):
        if i % 2 == 0:
            length = duration(ticks, unit, (1, 3))
            if length == 0:
                return None
            mark += "." if length == 1 else "-"
            if len(mark) > 5:
                return None
        else:
            gap = duration(ticks, unit, (1, 3, 7))
            if gap == 0:
                return None
            if gap > 1:
                if mark not in MORSE:
                    return None
                text.append(MORSE[mark])
                if gap == 7:
                    text.append(" ")
                mark = ""
    if mark not in MORSE:
        return None
    text.append(MORSE[mark])
    return "".join(text)


def decode(runs):
    candidates = {}
    for speed in range(8, 41):
        reading = read_at_speed(runs, speed)
        if reading is not None:
            candidates.setdefault(reading, []).append(5 * speed)
    return candidates


def observe(url, digest):
    response = gl.nondet.web.get(url)
    body = response.body
    if response.status != 200 or body is None:
        raise gl.vm.UserError("Pinned WAV unavailable")
    if len(body) > LIMIT or hashlib.sha256(body).hexdigest() != digest:
        raise gl.vm.UserError("WAV length or digest mismatch")
    try:
        runs = measure(body)
    except ValueError as error:
        raise gl.vm.UserError(str(error)) from error
    candidates = decode(runs)
    status = "UNREADABLE"
    if candidates:
        status = "UNIQUE" if len(candidates) == 1 else "AMBIGUOUS"
    return {"status": status, "runs_5ms": runs, "candidates_ms": candidates}


class MorseIntervalDecoder(gl.Contract):
    recordings: TreeMap[str, str]
    transcript_counts: TreeMap[str, u64]
    transcript_members: TreeMap[str, str]

    def __init__(self):
        pass

    @gl.public.write
    def record(self, coordinate: str, digest: str) -> dict:
        if (len(coordinate) > 240 or not PATH.fullmatch(coordinate)
                or coordinate.split("/")[1] in (".", "..") or not DIGEST.fullmatch(digest)):
            raise gl.vm.UserError("Expected a commit-pinned GitHub WAV path and lowercase SHA-256")
        if digest in self.recordings:
            return json.loads(self.recordings[digest])
        url = "https://raw.githubusercontent.com/" + coordinate

        def acquire():
            return observe(url, digest)

        evidence = gl.eq_principle.strict_eq(acquire)
        result = {"url": url, "sha256": digest, **evidence}
        if result["status"] == "UNIQUE":
            transcript = next(iter(result["candidates_ms"]))
            index = self.transcript_counts.get(transcript, u64(0))
            self.transcript_members[f"{transcript}:{index}"] = digest
            self.transcript_counts[transcript] = u64(index + 1)
        self.recordings[digest] = json.dumps(result, sort_keys=True, separators=(",", ":"))
        return result

    @gl.public.view
    def get_recording(self, digest: str) -> dict:
        return json.loads(self.recordings.get(digest, "{}"))

    @gl.public.view
    def find(self, transcript: str, start: u64, limit: u32) -> dict:
        if not 1 <= limit <= 32 or len(transcript) > 125 or not re.fullmatch(r"[A-Z0-9]+(?: [A-Z0-9]+)*", transcript):
            raise gl.vm.UserError("Expected a transcript and a page size from 1 to 32")
        count = self.transcript_counts.get(transcript, u64(0))
        return {"count": count, "digests": [
            self.transcript_members[f"{transcript}:{index}"]
            for index in range(start, min(count, int(start) + int(limit)))
        ]}
