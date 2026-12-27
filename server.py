#!/usr/bin/env python3
"""Local storybook server for Jo Padha So Hua. Python 3 standard library only."""

import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import unquote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
AUDIO_DIR = ROOT / "audio"

MAX_UPLOAD = 5 * 1024 * 1024
MAX_RESPONSE = 2 * 1024 * 1024
READ_TIMEOUT = 20
FFMPEG_TIMEOUT = 20
STT_TIMEOUT = 45

SARVAM_URL = "https://api.sarvam.ai/speech-to-text"
HELPER = os.environ.get("SARVAM_HELPER", "").strip()
API_KEY = os.environ.get("SARVAM_API_KEY", "").strip()
FFMPEG = shutil.which("ffmpeg")

MODE = "helper" if HELPER else "api" if API_KEY else "tap"

AUDIO_TYPES = {
    "audio/wav": (".wav", "audio/wav"),
    "audio/x-wav": (".wav", "audio/wav"),
    "audio/wave": (".wav", "audio/wav"),
    "audio/webm": (".webm", "audio/webm"),
    "video/webm": (".webm", "audio/webm"),
    "audio/ogg": (".ogg", "audio/ogg"),
    "application/ogg": (".ogg", "audio/ogg"),
    "audio/mp4": (".m4a", "audio/mp4"),
    "video/mp4": (".mp4", "video/mp4"),
    "audio/x-m4a": (".m4a", "audio/mp4"),
    "audio/mpeg": (".mp3", "audio/mpeg"),
    "audio/flac": (".flac", "audio/flac"),
    "audio/aac": (".aac", "audio/aac"),
}


class ServiceError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def identify_audio(data, content_type):
    """Choose a safe filename and MIME type without trusting client filenames."""
    if data[:4] in (b"RIFF", b"RF64") and data[8:12] == b"WAVE":
        return ".wav", "audio/wav"
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return ".webm", "audio/webm"
    if data.startswith(b"OggS"):
        return ".ogg", "audio/ogg"
    if data.startswith(b"fLaC"):
        return ".flac", "audio/flac"
    if data[4:8] == b"ftyp":
        return ".m4a", "audio/mp4"
    if data.startswith(b"ID3"):
        return ".mp3", "audio/mpeg"

    return AUDIO_TYPES.get(content_type, (".bin", "application/octet-stream"))


def prepare_audio(directory, data, content_type):
    """Convert to 16 kHz mono PCM WAV, or preserve the original if unavailable."""
    suffix, mime = identify_audio(data, content_type)
    source = directory / ("recording" + suffix)
    source.write_bytes(data)

    if not FFMPEG:
        return source, mime

    destination = directory / "speech.wav"

    command = [
        FFMPEG,
        "-nostdin",
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-protocol_whitelist", "pipe",
        "-i", "pipe:0",
        "-map", "0:a:0",
        "-vn",
        "-sn",
        "-dn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        "-f", "wav",
        str(destination),
    ]

    try:
        with source.open("rb") as recording:
            result = subprocess.run(
                command,
                stdin=recording,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=FFMPEG_TIMEOUT,
                check=False,
            )
    except subprocess.TimeoutExpired:
        raise ServiceError(504, "Audio conversion timed out.")
    except OSError:
        raise ServiceError(500, "Audio conversion is unavailable.")

    if (
        result.returncode != 0
        or not destination.is_file()
        or destination.stat().st_size <= 44
    ):
        raise ServiceError(400, "Could not decode the recording.")

    return destination, "audio/wav"


def extract_transcript(raw):
    """Accept both direct Sarvam JSON and the helper's response wrapper."""
    if not raw or len(raw) > MAX_RESPONSE:
        raise ServiceError(502, "Invalid speech service response.")

    try:
        payload = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        raise ServiceError(502, "Invalid speech service response.")

    if not isinstance(payload, dict):
        raise ServiceError(502, "Invalid speech service response.")

    for candidate in (payload.get("response"), payload):
        if not isinstance(candidate, dict):
            continue

        transcript = candidate.get("transcript")
        if isinstance(transcript, str):
            # An empty transcript is valid silence. The story engine retries.
            return transcript.strip()

    raise ServiceError(502, "Speech service returned no transcript.")


def transcribe_with_helper(audio_path):
    command = [
        "python3",
        HELPER,
        "stt",
        "--file", str(audio_path),
        "--mode", "verbatim",
    ]

    try:
        result = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=STT_TIMEOUT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise ServiceError(504, "Speech recognition timed out.")
    except OSError:
        raise ServiceError(502, "Could not start the speech helper.")

    if result.returncode != 0:
        raise ServiceError(502, "Speech recognition failed.")

    return extract_transcript(result.stdout)


def make_multipart(audio_path, mime):
    boundary = "SarvamStorybook" + uuid.uuid4().hex
    marker = ("--" + boundary).encode("ascii")
    body = bytearray()

    fields = {
        "model": "saaras:v4",
        "language_code": "hi-IN",
        "mode": "verbatim",
    }

    for name, value in fields.items():
        body.extend(marker + b"\r\n")
        body.extend(
            ('Content-Disposition: form-data; name="{}"\r\n\r\n'.format(name))
            .encode("ascii")
        )
        body.extend(value.encode("utf-8"))
        body.extend(b"\r\n")

    body.extend(marker + b"\r\n")
    body.extend(
        (
            'Content-Disposition: form-data; name="file"; filename="{}"\r\n'
            .format(audio_path.name)
        ).encode("ascii")
    )
    body.extend(("Content-Type: " + mime + "\r\n\r\n").encode("ascii"))
    body.extend(audio_path.read_bytes())
    body.extend(b"\r\n")
    body.extend(marker + b"--\r\n")

    return bytes(body), boundary


def transcribe_with_api(audio_path, mime):
    body, boundary = make_multipart(audio_path, mime)

    request = Request(
        SARVAM_URL,
        data=body,
        method="POST",
        headers={
            "Content-Type": "multipart/form-data; boundary=" + boundary,
            "Accept": "application/json",
        },
    )

    # Do not forward the subscription key if the endpoint redirects.
    request.add_unredirected_header("api-subscription-key", API_KEY)

    try:
        with urlopen(request, timeout=STT_TIMEOUT) as response:
            raw = response.read(MAX_RESPONSE + 1)
    except HTTPError as exc:
        status = exc.code
        exc.close()

        if status == 429:
            raise ServiceError(429, "Speech service is busy. Please try again.")
        if status in (408, 504):
            raise ServiceError(504, "Speech recognition timed out.")
        if status in (400, 413, 415, 422):
            raise ServiceError(400, "Speech service could not read the recording.")

        raise ServiceError(502, "Speech recognition failed.")
    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise ServiceError(504, "Speech recognition timed out.")
        raise ServiceError(502, "Speech service is unavailable.")
    except TimeoutError:
        raise ServiceError(504, "Speech recognition timed out.")
    except OSError:
        raise ServiceError(502, "Speech service is unavailable.")

    return extract_transcript(raw)


def transcribe(data, content_type):
    if MODE == "tap":
        raise ServiceError(
            503,
            "Speech recognition is not configured. Tap a story choice instead.",
        )

    started = time.monotonic()

    # All recordings and converted files are removed on success or failure.
    with tempfile.TemporaryDirectory(prefix="jo-padha-") as temp_dir:
        audio_path, mime = prepare_audio(Path(temp_dir), data, content_type)

        if MODE == "helper":
            transcript = transcribe_with_helper(audio_path)
        else:
            transcript = transcribe_with_api(audio_path, mime)

    latency_ms = round((time.monotonic() - started) * 1000)

    return {
        "transcript": transcript,
        "latency_ms": latency_ms,
    }


def static_file_for(path):
    """Only serve index.html and direct audio assets inside audio/."""
    if path in ("/", "/index.html"):
        candidate = ROOT / "index.html"
        if candidate.is_symlink() or not candidate.is_file():
            return None
        return candidate

    match = re.fullmatch(
        r"/audio/([A-Za-z0-9_-]+\.(?:wav|mp3|ogg|m4a|webm|flac))",
        path,
        flags=re.IGNORECASE,
    )

    if not match or AUDIO_DIR.is_symlink():
        return None

    candidate = AUDIO_DIR / match.group(1)

    if candidate.is_symlink() or not candidate.is_file():
        return None

    try:
        if candidate.resolve().parent != AUDIO_DIR.resolve():
            return None
    except (OSError, RuntimeError):
        return None

    return candidate


def parse_byte_range(header, size):
    """Parse a single HTTP byte range for browser audio playback."""
    if not header:
        return None

    match = re.fullmatch(r"bytes=(\d*)-(\d*)", header.strip())

    if not match or size == 0:
        raise ValueError("Invalid byte range")

    first, last = match.groups()

    if not first and not last:
        raise ValueError("Invalid byte range")

    if first:
        start = int(first)
        end = min(int(last), size - 1) if last else size - 1
    else:
        suffix_length = int(last)
        if suffix_length <= 0:
            raise ValueError("Invalid byte range")
        start = max(0, size - suffix_length)
        end = size - 1

    if start >= size or start > end:
        raise ValueError("Unsatisfiable byte range")

    return start, end


class StorybookHandler(BaseHTTPRequestHandler):
    server_version = "Storybook/1.0"
    sys_version = ""
    timeout = READ_TIMEOUT

    def log_message(self, format, *args):
        # Never log requests, transcripts, recordings, or credentials.
        return

    def request_path(self):
        raw_path = self.path.partition("?")[0]

        try:
            path = unquote(raw_path, encoding="utf-8", errors="strict")
        except UnicodeError:
            return ""

        if "\x00" in path or "\\" in path:
            return ""

        return path

    def send_json(self, status, payload):
        encoded = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()

        if self.command != "HEAD":
            self.wfile.write(encoded)

    def send_error_json(self, status, message):
        self.send_json(status, {"error": message})

    def send_static(self, path):
        target = static_file_for(path)

        if target is None:
            self.send_error_json(404, "Not found.")
            return

        try:
            stream = target.open("rb")
        except OSError:
            self.send_error_json(404, "Not found.")
            return

        with stream:
            size = os.fstat(stream.fileno()).st_size
            is_audio = target.parent == AUDIO_DIR

            if is_audio:
                mime = (
                    "audio/wav"
                    if target.suffix.lower() == ".wav"
                    else mimetypes.guess_type(target.name)[0]
                    or "application/octet-stream"
                )
            else:
                mime = "text/html; charset=utf-8"

            byte_range = None

            if is_audio:
                try:
                    byte_range = parse_byte_range(
                        self.headers.get("Range"),
                        size,
                    )
                except ValueError:
                    self.send_response(416)
                    self.send_header("Content-Range", "bytes */{}".format(size))
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return

            if byte_range is None:
                start = 0
                end = size - 1
                self.send_response(200)
            else:
                start, end = byte_range
                self.send_response(206)
                self.send_header(
                    "Content-Range",
                    "bytes {}-{}/{}".format(start, end, size),
                )

            length = end - start + 1

            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Content-Type-Options", "nosniff")

            if is_audio:
                self.send_header("Accept-Ranges", "bytes")

            self.end_headers()

            if self.command == "HEAD":
                return

            stream.seek(start)
            remaining = length

            while remaining > 0:
                chunk = stream.read(min(65536, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def do_GET(self):
        try:
            path = self.request_path()

            if path == "/api/health":
                self.send_json(200, {"ok": True, "mode": MODE})
                return

            if path == "/api/transcribe":
                self.send_error_json(405, "Use POST for transcription.")
                return

            self.send_static(path)

        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            return

    def do_HEAD(self):
        self.do_GET()

    def read_recording(self):
        if self.headers.get("Transfer-Encoding"):
            raise ServiceError(400, "Send a raw audio body with Content-Length.")

        lengths = self.headers.get_all("Content-Length", [])

        if not lengths:
            raise ServiceError(411, "Content-Length is required.")

        if len(lengths) != 1:
            raise ServiceError(400, "Invalid Content-Length.")

        raw_length = lengths[0].strip()

        if not re.fullmatch(r"[0-9]+", raw_length):
            raise ServiceError(400, "Invalid Content-Length.")

        significant_digits = raw_length.lstrip("0") or "0"

        if len(significant_digits) > len(str(MAX_UPLOAD)):
            raise ServiceError(413, "Recording exceeds the 5 MB limit.")

        length = int(significant_digits)

        if length > MAX_UPLOAD:
            raise ServiceError(413, "Recording exceeds the 5 MB limit.")

        if length == 0:
            raise ServiceError(400, "The recording is empty.")

        content_type = self.headers.get_content_type().lower()

        if content_type.startswith("multipart/"):
            raise ServiceError(415, "Send raw audio, not multipart form data.")

        if MODE == "tap":
            raise ServiceError(
                503,
                "Speech recognition is not configured. Tap a story choice instead.",
            )

        try:
            data = self.rfile.read(length)
        except TimeoutError:
            raise ServiceError(408, "Recording upload timed out.")

        if len(data) != length:
            raise ServiceError(400, "Incomplete recording.")

        return data, content_type

    def do_POST(self):
        self.close_connection = True

        try:
            if self.request_path() != "/api/transcribe":
                self.send_error_json(404, "Not found.")
                return

            try:
                data, content_type = self.read_recording()
                result = transcribe(data, content_type)
            except ServiceError as exc:
                self.send_error_json(exc.status, exc.message)
                return
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception:
                # Do not expose subprocess output, upstream messages, or keys.
                self.send_error_json(500, "Could not process the recording.")
                return

            self.send_json(200, result)

        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            return


class StorybookServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = False
    block_on_close = True

    def handle_error(self, request, client_address):
        # Keep unexpected request failures out of logs.
        return


def main():
    parser = argparse.ArgumentParser(
        description="Jo Padha So Hua local storybook server."
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind address (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8769,
        help="Listen port (default: 8769).",
    )

    args = parser.parse_args()

    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")

    try:
        server = StorybookServer((args.host, args.port), StorybookHandler)
    except OSError:
        parser.exit(1, "Could not bind to the requested host and port.\n")

    with server:
        actual_port = server.server_address[1]

        print("Jo Padha So Hua", flush=True)
        print(
            "URL: http://{}:{}/".format(args.host, actual_port),
            flush=True,
        )
        print("Mode: {}".format(MODE), flush=True)

        if MODE == "tap":
            print(
                "Speech recognition is not configured. Tap fallback is available.",
                flush=True,
            )
        elif FFMPEG:
            print("Audio: ffmpeg, 16 kHz mono WAV", flush=True)
        else:
            print(
                "Audio: ffmpeg unavailable, sending original recording.",
                flush=True,
            )

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
