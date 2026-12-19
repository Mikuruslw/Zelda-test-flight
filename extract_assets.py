import base64
import hashlib
import os
import re

HTML_PATH = "index.html"
OUT_DIR = "assets"
PREFIX = "img_"

os.makedirs(OUT_DIR, exist_ok=True)

with open(HTML_PATH, "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

orig_size = len(text)
ext_map = {"png": "png", "jpeg": "jpg", "jpg": "jpg", "webp": "webp", "gif": "gif"}
seen = {}
counter = 0

def replace_data_uri(m):
    global counter
    subtype = m.group(1).lower()
    b64 = m.group(2)
    digest = hashlib.sha256(b64.encode("ascii")).hexdigest()
    if digest in seen:
        return seen[digest]
    counter += 1
    ext = ext_map.get(subtype, subtype)
    fname = f"{PREFIX}{counter:04d}.{ext}"
    rel_path = f"{OUT_DIR}/{fname}"
    with open(rel_path, "wb") as out:
        out.write(base64.b64decode(b64))
    seen[digest] = rel_path
    return rel_path

pattern = re.compile(r"data:image/(png|jpeg|jpg|webp|gif);base64,([A-Za-z0-9+/=]+)")
new_text = pattern.sub(replace_data_uri, text)

old_sg = "sgFrameEl.srcdoc = SHOOTING_GALLERY_HTML.replace('/*__SG_SLINGSHOT_FLAG__*/false', sgHasSling ? 'true' : 'false');"
new_sg = (
    "const _sgBase = new URL('./', window.location.href).href;\n"
    "  sgFrameEl.srcdoc = SHOOTING_GALLERY_HTML"
    ".replace(/<head>/i, `<head><base href=\"${_sgBase}\">`)"
    ".replace('/*__SG_SLINGSHOT_FLAG__*/false', sgHasSling ? 'true' : 'false');"
)
if old_sg in new_text:
    new_text = new_text.replace(old_sg, new_sg)

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(new_text)

print(f"Extracted {counter} unique images to {OUT_DIR}/")
print(f"HTML size: {orig_size/1024/1024:.2f} MB -> {len(new_text)/1024/1024:.2f} MB")
