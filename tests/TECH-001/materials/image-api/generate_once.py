import base64
import getpass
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
body = json.loads((root / "request.json").read_text(encoding="utf-8-sig"))
key = getpass.getpass("NervGate image API key (hidden): ").strip()
if not key:
    raise SystemExit("Empty API key")

# 在发送前持久保存。超时后用它查原任务，不重新生成 UUID 再 POST。
request_id = "nerv-studio-" + str(uuid.uuid4())
run_dir = root / request_id
run_dir.mkdir()
(run_dir / "request-id.txt").write_text(request_id, encoding="utf-8")
(run_dir / "request.json").write_text(
    json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8"
)
opener = urllib.request.build_opener(NoRedirect)
request = urllib.request.Request(
    BASE + "/images/generations",
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "Idempotency-Key": request_id,
    },
    method="POST",
)
print("Request ID:", request_id)
print("Local record:", run_dir)

try:
    try:
        response = opener.open(request, timeout=1200)
    except urllib.error.HTTPError as error:
        response = error  # 保留状态、领取编号及有限错误体；不重新提交。
    with response:
        status = response.code
        diagnostic_headers = {
            name: response.headers.get(name)
            for name in (
                "X-Request-Id", "X-Client-Request-Id", "X-Nerv-Image-Receipt",
                "X-Should-Retry", "Retry-After", "Date",
            )
            if response.headers.get(name)
        }
        (run_dir / "response-headers.json").write_text(
            json.dumps({"http_status": status, **diagnostic_headers}, indent=2),
            encoding="utf-8",
        )
        for name, value in diagnostic_headers.items():
            print(name + ":", value)
        receipt = response.headers.get("X-Nerv-Image-Receipt", "")
        (run_dir / "receipt-id.txt").write_text(receipt, encoding="utf-8")
        raw = response.read(LIMIT + 1)
except (OSError, urllib.error.URLError, TimeoutError):
    raise SystemExit("Transport result unknown. Query the saved original request; do not POST again.")

if len(raw) > LIMIT:
    raise SystemExit("Response too large; recover the original result instead of generating again.")
(run_dir / "response.json").write_bytes(raw)
try:
    result = json.loads(raw)
except (ValueError, UnicodeError):
    raise SystemExit("Incomplete/non-JSON response; query original request. Do not generate again.")
if not isinstance(result, dict):
    raise SystemExit("Unexpected JSON shape; query original request.")
if not receipt and isinstance(result.get("receipt_id"), str):
    receipt = result["receipt_id"]
    (run_dir / "receipt-id.txt").write_text(receipt, encoding="utf-8")
print("HTTP:", status)
if status == 202 or result.get("status") == "processing":
    raise SystemExit("Still processing. Use saved request/receipt ID to GET the original result.")
if result.get("needs_review") or result.get("status") == "needs_review":
    raise SystemExit("Needs review. Keep the original identifiers and contact support; do not regenerate.")
if status != 200 or result.get("error") or result.get("status") == "failed":
    error = result.get("error") or {}
    if isinstance(error, dict):
        print("Error code:", error.get("code") or error.get("type") or "unspecified")
    print("Billing state:", result.get("billing_status", "unknown"))
    raise SystemExit("Request not accepted as a delivered image. Verify original task/billing before retry.")

items = result.get("data")
if not isinstance(items, list) or not items:
    raise SystemExit("Empty image result; query original task. Do not regenerate automatically.")
for index, item in enumerate(items, 1):
    if not isinstance(item, dict):
        raise SystemExit("Invalid image item; recover the original result.")
    if item.get("b64_json"):
        try:
            image = base64.b64decode(item["b64_json"], validate=True)
        except (ValueError, TypeError):
            raise SystemExit("Invalid base64; recover the original result.")
        if image.startswith(b"\x89PNG\r\n\x1a\n"):
            extension = ".png"
        elif image.startswith(b"\xff\xd8\xff"):
            extension = ".jpg"
        elif image[:4] == b"RIFF" and image[8:12] == b"WEBP":
            extension = ".webp"
        else:
            raise SystemExit("Unrecognized file bytes; do not mark generation as delivered.")
        target = run_dir / ("image-" + str(index) + extension)
        target.write_bytes(image)
        print("Saved:", target)
    elif item.get("url"):
        # 不打印含领取能力的链接，不自动携带 API Key 下载任意域名。
        target = run_dir / ("image-url-" + str(index) + ".private.txt")
        target.write_text(item["url"], encoding="utf-8")
        print("Image URL saved locally; download and verify bytes before marking delivered:", target)
    else:
        raise SystemExit("No image data; recover the original result.")
