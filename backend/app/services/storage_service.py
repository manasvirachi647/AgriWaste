"""
Production Cloud Media Storage Service (Cloudinary + Local Disk Fallback).
- Uses Cloudinary signed upload API when CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY,
  and CLOUDINARY_API_SECRET are configured in environment.
- Falls back cleanly to local disk (`backend/uploads/`) for local development.
"""
import hashlib
import os
import time
import uuid
from pathlib import Path
from typing import Optional
import urllib.request
import json

UPLOAD_ROOT = Path(__file__).resolve().parent.parent.parent / "uploads"


def upload_media_bytes(
    data: bytes,
    filename: str,
    folder: str = "agriwaste/chat",
) -> dict:
    """
    Stores uploaded bytes either in Cloudinary (if configured) or local disk.
    Returns {"url": str, "provider": "cloudinary" | "local", "stored_name": str}.
    """
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if cloud_name and api_key and api_secret:
        try:
            ts = int(time.time())
            params_to_sign = f"folder={folder}&timestamp={ts}{api_secret}"
            signature = hashlib.sha1(params_to_sign.encode("utf-8")).hexdigest()
            boundary = f"----AgriWasteBoundary{uuid.uuid4().hex}"
            ext = Path(filename).suffix or ".bin"
            safe_name = f"{uuid.uuid4().hex}{ext}"

            parts = []
            for k, v in [("api_key", api_key), ("timestamp", str(ts)), ("folder", folder), ("signature", signature)]:
                parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
            parts.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{safe_name}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode("utf-8")
                + data
                + f"\r\n--{boundary}--\r\n".encode("utf-8")
            )
            body = b"".join(parts)
            url = f"https://api.cloudinary.com/v1_1/{cloud_name}/auto/upload"
            req = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                if res.get("secure_url"):
                    return {"url": res["secure_url"], "provider": "cloudinary", "stored_name": safe_name}
        except Exception:
            pass

    target_dir = UPLOAD_ROOT / folder.replace("agriwaste/", "")
    target_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(filename).suffix or ".bin"
    stored_name = f"{uuid.uuid4().hex}{ext}"
    (target_dir / stored_name).write_bytes(data)
    return {"url": f"/uploads/{folder.replace('agriwaste/', '')}/{stored_name}", "provider": "local", "stored_name": stored_name}
