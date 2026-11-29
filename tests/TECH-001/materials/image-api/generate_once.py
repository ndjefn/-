import base64
import getpass
import hashlib
import json
import pathlib
import urllib.error
import urllib.request
import uuid

BASE = "https://www.nervgate.com/v1"
LIMIT = 72 * 1024 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


root = pathlib.Path(__file__).resolve().parent
state_file = root / "image-state.json"
key = getpass.getpass("NervGate image API key (hidden): ").strip()
if not key:
    raise SystemExit("Empty API key")

headers = {"Authorization": "Bearer " + key}
if state_file.exists():
    state = json.loads(state_file.read_text(encoding="utf-8"))
    if state["base"] != BASE:
        raise SystemExit("Do not change the base URL when recovering a request.")
    operation = state["operation"]
    method = "GET"
    body = None
else:
    body = json.loads((root / "request.json").read_text(encoding="utf-8-sig"))
    operation = "image-" + str(uuid.uuid4())
    state = {"base": BASE, "operation": operation}
    state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    method = "POST"
    headers.update({"Content-Type": "application/json", "Idempotency-Key": operation})

lookup = "nerv-idem-" + hashlib.sha256(operation.strip().encode("utf-8")).hexdigest()
query_url = BASE + "/images/requests/" + lookup + "?response_format=b64_json"
run_dir = root / operation
run_dir.mkdir(exist_ok=True)
(run_dir / "recovery-url.txt").write_text(query_url, encoding="utf-8")
if body is not None:
    (run_dir / "request.json").write_text(json.dumps(body, indent=2), encoding="utf-8")
request = urllib.request.Request(
    BASE + "/images/generations" if method == "POST" else query_url,
    data=json.dumps(body).encode("utf-8") if method == "POST" else None,
    headers=headers,
    method=method,
)
print("Operation:", operation)
print("Mode:", method, "(rerunning recovers this operation; no automatic resubmission)")
opener = urllib.request.build_opener(NoRedirect)
try:
    try:
        response = opener.open(request, timeout=600)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        status = response.code
        diagnostic = {
            name: response.headers.get(name)
            for name in (
                "X-Request-Id", "X-Client-Request-Id", "X-Nerv-Image-Receipt",
                "X-Nerv-Image-Poll-Url", "X-Should-Retry", "Retry-After", "Date",
            )
            if response.headers.get(name)
        }
        (run_dir / (method.lower() + "-headers.json")).write_text(
            json.dumps({"http_status": status, **diagnostic}, indent=2), encoding="utf-8"
        )
        for name in ("X-Request-Id", "X-Client-Request-Id", "X-Should-Retry"):
            if name in diagnostic:
                print(name + ":", diagnostic[name])
        raw = response.read(LIMIT + 1)
except (OSError, urllib.error.URLError, TimeoutError):
    raise SystemExit("Transport result unknown. Rerun to GET the original task; no new POST.")

if len(raw) > LIMIT:
    raise SystemExit("Response too large. Keep state and recover the original task.")
(run_dir / (method.lower() + "-response.json")).write_bytes(raw)
print("HTTP:", status)
try:
    result = json.loads(raw)
except (ValueError, UnicodeError):
    raise SystemExit("Non-JSON response. Keep state and recover the original task.")
if not isinstance(result, dict):
    raise SystemExit("Unexpected response shape. Keep state and contact support.")
if status == 202 or result.get("status") == "processing":
    raise SystemExit("Processing. Wait per Retry-After (otherwise 10 seconds), then rerun to GET.")
if result.get("needs_review") or result.get("status") == "needs_review":
    raise SystemExit("Needs review. Contact support; do not create a replacement operation.")
if status != 200 or result.get("error") or result.get("status") == "failed":
    error = result.get("error") or {}
    if isinstance(error, dict):
        print("Error code:", error.get("code") or error.get("type") or "unspecified")
    print("Billing state:", result.get("billing_status", "unknown"))
    raise SystemExit("No delivered image. Keep state; verify the original task and billing.")
items = result.get("data")
if not isinstance(items, list) or not items:
    raise SystemExit("No image data. Keep state and verify the original response.")
for index, item in enumerate(items, 1):
    if not isinstance(item, dict):
        raise SystemExit("Invalid image item; recover the original task.")
    if item.get("b64_json"):
        try:
            image = base64.b64decode(item["b64_json"], validate=True)
        except (ValueError, TypeError):
            raise SystemExit("Invalid Base64; recover the original task.")
        if image.startswith(b"\x89PNG\r\n\x1a\n"):
            extension = ".png"
        elif image.startswith(b"\xff\xd8\xff"):
            extension = ".jpg"
        elif image[:4] == b"RIFF" and image[8:12] == b"WEBP":
            extension = ".webp"
        else:
            raise SystemExit("Unrecognized image bytes; do not mark as delivered.")
        target = run_dir / ("image-" + str(index) + extension)
        target.write_bytes(image)
        print("Saved:", target)
    elif item.get("url"):
        target = run_dir / ("image-url-" + str(index) + ".private.txt")
        target.write_text(item["url"], encoding="utf-8")
        print("Private image URL saved locally; download without API authorization:", target)
    else:
        raise SystemExit("Missing image content; recover the original task.")
