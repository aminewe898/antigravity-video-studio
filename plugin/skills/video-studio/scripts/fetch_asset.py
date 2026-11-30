#!/usr/bin/env python3
"""
Zero-dependency local asset search & download CLI for Antigravity Video Studio.
Supports keyless free/CC0 APIs:
  - Poly Haven: HDRIs, PBR Materials, 3D Models (CC0)
  - ambientCG: PBR Materials (CC0)
  - Openverse: Reference Images & CC0/CC-BY Audio/Foley (keyless)
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile

USER_AGENT = "AntigravityVideoStudio/2.0 (local video tool)"
DEFAULT_CACHE = os.path.join(os.path.expanduser("~"), "video-studio-assets")


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def is_commercial_license(lic: str) -> bool:
    """True only for licenses that allow commercial use AND derivatives (video edits are derivatives)."""
    l = re.sub(r"[\s_/-]+", " ", (lic or "").lower()).strip()
    if re.search(r"\b(nc|nd|non ?commercial|no ?deriv\w*|fair use|copyrighted|all rights reserved)\b", l):
        return False
    if l in ("by", "by sa"):  # Openverse short codes
        return True
    return bool(
        re.search(r"\b(cc0|cc by|cc attribution|public ?domain|pd|pdm|gfdl|mit|licenses by)\b", l)
    )


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest_path: str) -> str:
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    # Reuse a cached file only if it came from this URL, so attribution always matches the file
    source_path = dest_path + ".source"
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0 and os.path.exists(source_path):
        with open(source_path, "r", encoding="utf-8") as f:
            if f.read() == url:
                print(f"[cache] {dest_path}")
                return dest_path
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    part_path = dest_path + ".part"
    with urllib.request.urlopen(req, timeout=60) as resp, open(part_path, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)
    os.replace(part_path, dest_path)
    with open(source_path, "w", encoding="utf-8") as f:
        f.write(url)
    print(f"[saved] {dest_path}")
    return dest_path


def write_attribution(out_dir: str, meta: dict):
    path = os.path.join(out_dir, "ATTRIBUTION.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


# ---------------- POLY HAVEN ----------------
def polyhaven_search(asset_type: str, query: str, limit: int):
    type_map = {"hdri": "hdris", "material": "textures", "model": "models"}
    t = type_map[asset_type]
    data = http_get_json(f"https://api.polyhaven.com/assets?t={t}")
    terms = [w.lower() for w in query.split() if w.strip()]
    matches = []
    for asset_id, info in data.items():
        haystack = " ".join(
            [asset_id, info.get("name", "")]
            + info.get("tags", [])
            + info.get("categories", [])
        ).lower()
        score = sum(2 if term in asset_id.lower() else (1 if term in haystack else 0) for term in terms)
        if not terms or score > 0:
            matches.append((score, info.get("download_count", 0), asset_id, info))
    matches.sort(key=lambda x: (x[0], x[1]), reverse=True)
    results = []
    for _, dl, aid, info in matches[:limit]:
        results.append(
            {
                "id": aid,
                "name": info.get("name", aid),
                "categories": info.get("categories", []),
                "tags": info.get("tags", [])[:8],
                "downloads": dl,
                "license": "CC0",
                "url": f"https://polyhaven.com/a/{aid}",
            }
        )
    print(json.dumps(results, indent=2))


def polyhaven_download(asset_type: str, asset_id: str, res: str, out_root: str):
    files = http_get_json(f"https://api.polyhaven.com/files/{asset_id}")
    out_dir = os.path.join(out_root, f"polyhaven_{asset_type}", asset_id)
    os.makedirs(out_dir, exist_ok=True)
    downloaded = []

    if asset_type == "hdri":
        hdri_res = files.get("hdri", {}).get(res) or files.get("hdri", {}).get("2k") or files.get("hdri", {}).get("1k")
        if not hdri_res:
            sys.exit(f"No HDRI resolution '{res}' found for {asset_id}")
        fmt = "hdr" if "hdr" in hdri_res else "exr"
        url = hdri_res[fmt]["url"]
        dest = os.path.join(out_dir, f"{asset_id}_{res}.{fmt}")
        downloaded.append(download_file(url, dest))

    elif asset_type == "material":
        for map_key in ("Diffuse", "Rough", "nor_gl", "Metal", "arm", "Displacement"):
            if map_key not in files:
                continue
            res_block = files[map_key].get(res) or files[map_key].get("2k") or files[map_key].get("1k")
            if not res_block:
                continue
            fmt = "png" if "png" in res_block else ("jpg" if "jpg" in res_block else next(iter(res_block.keys())))
            url = res_block[fmt]["url"]
            fname = os.path.basename(urllib.parse.urlparse(url).path)
            downloaded.append(download_file(url, os.path.join(out_dir, fname)))

    elif asset_type == "model":
        gltf_block = files.get("gltf", {}).get(res) or files.get("gltf", {}).get("2k") or files.get("gltf", {}).get("1k")
        if not gltf_block or "gltf" not in gltf_block:
            sys.exit(f"No glTF resolution '{res}' found for model {asset_id}")
        main_entry = gltf_block["gltf"]
        main_url = main_entry["url"]
        main_name = os.path.basename(urllib.parse.urlparse(main_url).path)
        downloaded.append(download_file(main_url, os.path.join(out_dir, main_name)))
        for rel_path, inc in main_entry.get("include", {}).items():
            dest = os.path.join(out_dir, rel_path.replace("/", os.sep))
            downloaded.append(download_file(inc["url"], dest))

    write_attribution(
        out_dir,
        {
            "source": "Poly Haven",
            "id": asset_id,
            "type": asset_type,
            "license": "CC0 1.0",
            "url": f"https://polyhaven.com/a/{asset_id}",
            "files": downloaded,
        },
    )
    print(json.dumps({"out_dir": out_dir, "files": downloaded}, indent=2))


# ---------------- AMBIENTCG ----------------
def ambientcg_search(query: str, limit: int):
    q = urllib.parse.quote_plus(query)
    data = http_get_json(f"https://ambientcg.com/api/v2/full_json?q={q}&type=Material&limit={limit}")
    results = []
    for a in data.get("foundAssets", []):
        results.append(
            {
                "id": a["assetId"],
                "category": a.get("category"),
                "tags": a.get("tags", [])[:8],
                "license": "CC0",
                "url": a.get("shortLink", f"https://ambientcg.com/a/{a['assetId']}"),
            }
        )
    print(json.dumps(results, indent=2))


def ambientcg_download(asset_id: str, res: str, out_root: str):
    data = http_get_json(f"https://ambientcg.com/api/v2/full_json?id={asset_id}&include=downloadData")
    assets = data.get("foundAssets", [])
    if not assets:
        sys.exit(f"ambientCG asset not found: {asset_id}")
    zips = (
        assets[0]
        .get("downloadFolders", {})
        .get("default", {})
        .get("downloadFiletypeCategories", {})
        .get("zip", {})
        .get("downloads", [])
    )
    chosen = None
    for z in zips:
        if z.get("attribute", "").lower() == res.lower():
            chosen = z
            break
    if not chosen:
        for fallback in ("2K-PNG", "2K-JPG", "1K-PNG", "1K-JPG"):
            for z in zips:
                if z.get("attribute", "").lower() == fallback.lower():
                    chosen = z
                    break
            if chosen:
                break
    if not chosen and zips:
        chosen = zips[0]
    if not chosen:
        sys.exit(f"No zip download found for ambientCG asset {asset_id}")

    out_dir = os.path.join(out_root, "ambientcg_material", asset_id)
    os.makedirs(out_dir, exist_ok=True)
    zip_path = os.path.join(out_dir, chosen["fileName"])
    download_file(chosen["downloadLink"], zip_path)

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(out_dir)

    extracted = [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.lower().endswith((".png", ".jpg"))]
    write_attribution(
        out_dir,
        {
            "source": "ambientCG",
            "id": asset_id,
            "attribute": chosen.get("attribute"),
            "license": "CC0 1.0",
            "url": f"https://ambientcg.com/a/{asset_id}",
            "files": extracted,
        },
    )
    print(json.dumps({"out_dir": out_dir, "files": extracted}, indent=2))


# ---------------- OPENVERSE (IMAGES & AUDIO) ----------------
def openverse_search(media_type: str, query: str, license_filter: str, limit: int):
    endpoint = "images" if media_type == "image" else "audio"
    params = {"q": query, "page_size": str(limit)}
    if media_type == "audio":
        params["excluded_source"] = "freesound"  # Freesound CDN blocks direct non-browser fetches (403)
    if license_filter == "cc0":
        params["license"] = "cc0,pdm"
    elif license_filter == "commercial":
        params["license_type"] = "commercial"
    url = f"https://api.openverse.org/v1/{endpoint}/?{urllib.parse.urlencode(params)}"
    data = http_get_json(url)
    results = []
    for idx, item in enumerate(data.get("results", [])):
        results.append(
            {
                "index": idx,
                "id": item.get("id"),
                "title": item.get("title"),
                "creator": item.get("creator"),
                "license": item.get("license"),
                "source": item.get("source"),
                "url": item.get("url"),
                "foreign_landing_url": item.get("foreign_landing_url"),
            }
        )
    print(json.dumps(results, indent=2))


def openverse_download(media_type: str, query: str, index: int, license_filter: str, out_root: str):
    endpoint = "images" if media_type == "image" else "audio"
    params = {"q": query, "page_size": str(max(index + 1, 5))}
    if media_type == "audio":
        params["excluded_source"] = "freesound"
    if license_filter == "cc0":
        params["license"] = "cc0,pdm"
    elif license_filter == "commercial":
        params["license_type"] = "commercial"
    url = f"https://api.openverse.org/v1/{endpoint}/?{urllib.parse.urlencode(params)}"
    data = http_get_json(url)
    items = data.get("results", [])
    if index >= len(items):
        sys.exit(f"Index {index} out of range (got {len(items)} results)")
    item = items[index]
    dl_url = item["url"]
    ext = os.path.splitext(urllib.parse.urlparse(dl_url).path)[1] or (".jpg" if media_type == "image" else ".mp3")
    safe_id = str(item.get("id", f"item_{index}"))[:16]
    out_dir = os.path.join(out_root, f"openverse_{media_type}")
    dest = os.path.join(out_dir, f"{safe_id}{ext}")
    download_file(dl_url, dest)
    write_attribution(
        out_dir,
        {
            "source": f"Openverse ({item.get('source')})",
            "title": item.get("title"),
            "creator": item.get("creator"),
            "license": item.get("license"),
            "url": item.get("foreign_landing_url") or dl_url,
            "file": dest,
        },
    )
    print(json.dumps({"file": dest, "license": item.get("license"), "creator": item.get("creator")}, indent=2))


# ---------------- SKETCHFAB (HERO 3D MODELS, CC0/CC-BY) ----------------
def sketchfab_search(query: str, limit: int):
    params = urllib.parse.urlencode(
        {"type": "models", "downloadable": "true", "q": query, "count": str(limit), "sort_by": "-likeCount"}
    )
    data = http_get_json(f"https://api.sketchfab.com/v3/search?{params}")
    results = []
    for m in data.get("results", []):
        thumbs = m.get("thumbnails", {}).get("images", [])
        thumb = thumbs[0]["url"] if thumbs else None
        results.append(
            {
                "id": m.get("uid"),
                "name": m.get("name"),
                "author": m.get("user", {}).get("displayName"),
                "likes": m.get("likeCount"),
                "faces": m.get("faceCount"),
                "license": m.get("license", {}).get("label"),
                "url": m.get("viewerUrl"),
                "thumbnail": thumb,
            }
        )
    print(json.dumps(results, indent=2))


def _get_sketchfab_token() -> str:
    tok = os.environ.get("SKETCHFAB_API_TOKEN", "").strip()
    if tok:
        return tok
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                val, _ = winreg.QueryValueEx(key, "SKETCHFAB_API_TOKEN")
                return str(val).strip()
        except Exception:
            pass
    return ""


def sketchfab_download(uid: str, out_root: str):
    token = _get_sketchfab_token()
    if not token:
        print(
            json.dumps(
                {
                    "status": "TOKEN_REQUIRED_FOR_API_DOWNLOAD",
                    "viewer_url": f"https://sketchfab.com/3d-models/{uid}",
                    "hint": "Set free SKETCHFAB_API_TOKEN env var for automatic glTF download, or download the .glb from viewer_url.",
                },
                indent=2,
            )
        )
        return
    req = urllib.request.Request(
        f"https://api.sketchfab.com/v3/models/{uid}/download",
        headers={"User-Agent": USER_AGENT, "Authorization": f"Token {token}"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        info = json.loads(resp.read().decode("utf-8"))
    dl_block = info.get("glb") or info.get("gltf")
    if not dl_block or "url" not in dl_block:
        sys.exit(f"No glb/gltf download URL returned for Sketchfab model {uid}")
    model = http_get_json(f"https://api.sketchfab.com/v3/models/{uid}")
    out_dir = os.path.join(out_root, "sketchfab_model", uid)
    os.makedirs(out_dir, exist_ok=True)
    is_glb = "glb" in info and info["glb"]
    dest = os.path.join(out_dir, f"{uid}.glb" if is_glb else f"{uid}.zip")
    download_file(dl_block["url"], dest)
    extracted = [dest]
    if dest.endswith(".zip"):
        with zipfile.ZipFile(dest, "r") as zf:
            zf.extractall(out_dir)
        extracted = [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.lower().endswith((".gltf", ".glb"))]
    write_attribution(
        out_dir,
        {
            "source": "Sketchfab",
            "id": uid,
            "url": f"https://sketchfab.com/3d-models/{uid}",
            "title": model.get("name"),
            "creator": (model.get("user") or {}).get("displayName"),
            "license": (model.get("license") or {}).get("label"),
            "files": extracted,
        },
    )
    print(json.dumps({"out_dir": out_dir, "files": extracted}, indent=2))


# ---------------- WIKIMEDIA COMMONS (REAL HISTORICAL PHOTOS & VIDEO) ----------------
def _wikimedia_query(query: str, media_type: str, limit: int, min_width: int = 700) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": query,
            "gsrlimit": str(max(limit * 3, 12)),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1920",
        }
    )
    data = http_get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = data.get("query", {}).get("pages", {})
    results = []
    for _, page in sorted(pages.items(), key=lambda kv: kv[1].get("index", 999)):
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = (info.get("mime") or "").lower()
        w = int(info.get("width") or 0)
        h = int(info.get("height") or 0)
        if media_type == "video":
            if not mime.startswith("video/"):
                continue
        else:
            if not mime.startswith("image/") or "svg" in mime or "gif" in mime:
                continue
            if w < min_width:
                continue
        meta = info.get("extmetadata") or {}
        lic = strip_html(meta.get("LicenseShortName", {}).get("value", "")) or "Unknown"
        artist = strip_html(meta.get("Artist", {}).get("value", "")) or "Wikimedia Contributor"
        # Prefer 1920px thumburl for giant TIFF/RAW/oversized images; otherwise original URL
        dl_url = info.get("url")
        if media_type != "video" and (mime in ("image/tiff", "image/webp") or w > 2600) and info.get("thumburl"):
            dl_url = info["thumburl"]
        results.append(
            {
                "index": len(results),
                "title": page.get("title", "").replace("File:", ""),
                "width": w,
                "height": h,
                "mime": mime,
                "creator": artist[:120],
                "license": lic,
                "commercial_ok": is_commercial_license(lic),
                "url": dl_url,
                "source_url": info.get("descriptionurl") or info.get("url"),
            }
        )
        if len(results) >= limit:
            break
    return results


def wikimedia_search(media_type: str, query: str, limit: int):
    results = _wikimedia_query(query, media_type, limit)
    print(json.dumps(results, indent=2))


def wikimedia_download(media_type: str, query: str, index: int, out_root: str, asset_name: str = "") -> dict:
    results = _wikimedia_query(query, media_type, max(index + 1, 6))
    if not results or index >= len(results):
        raise RuntimeError(f"Wikimedia returned no valid {media_type} results for '{query}' (index={index})")
    item = results[index]
    dl_url = item["url"]
    ext = os.path.splitext(urllib.parse.urlparse(dl_url).path)[1].lower()
    if ext not in (".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".ogv"):
        ext = ".mp4" if media_type == "video" else ".jpg"
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", asset_name or query)[:48].strip("_")
    out_dir = os.path.join(out_root, f"wikimedia_{media_type}")
    dest = os.path.join(out_dir, f"{slug}{ext}")
    download_file(dl_url, dest)
    attrib = {
        "source": "Wikimedia Commons",
        "title": item["title"],
        "creator": item["creator"],
        "license": item["license"],
        "commercial_ok": item["commercial_ok"],
        "source_url": item["source_url"],
        "attribution_text": f"{item['title']} by {item['creator']} ({item['license']}) via Wikimedia Commons",
        "file": dest,
    }
    write_attribution(out_dir, attrib)
    return attrib


# ---------------- INTERNET ARCHIVE (HISTORICAL HUMAN VIDEO CLIPS) ----------------
def _archive_query(query: str, limit: int) -> list[dict]:
    q = f"({query}) AND mediatype:movies"
    params = urllib.parse.urlencode(
        {
            "q": q,
            "fl[]": ["identifier", "title", "creator", "year", "licenseurl", "downloads"],
            "sort[]": "downloads desc",
            "rows": str(limit),
            "output": "json",
        },
        doseq=True,
    )
    data = http_get_json(f"https://archive.org/advancedsearch.php?{params}")
    docs = data.get("response", {}).get("docs", [])
    results = []
    for idx, d in enumerate(docs):
        lic_url = str(d.get("licenseurl") or "")
        results.append(
            {
                "index": idx,
                "id": d.get("identifier"),
                "title": d.get("title"),
                "creator": d.get("creator") or "Internet Archive",
                "year": d.get("year"),
                "license": lic_url or "Public Domain / Archive",
                "commercial_ok": is_commercial_license(lic_url) or ("publicdomain" in lic_url.lower()),
                "source_url": f"https://archive.org/details/{d.get('identifier')}",
            }
        )
    return results


def archive_search(query: str, limit: int):
    print(json.dumps(_archive_query(query, limit), indent=2))


def archive_download_clip(
    identifier: str,
    out_root: str,
    start_sec: float = 10.0,
    dur_sec: float = 8.0,
    asset_name: str = "",
) -> dict:
    meta = http_get_json(f"https://archive.org/metadata/{identifier}")
    files = meta.get("files", [])
    mp4s = [
        f for f in files
        if str(f.get("name", "")).lower().endswith(".mp4")
        and not str(f.get("name", "")).lower().endswith(".ia.mp4")
    ]
    if not mp4s:
        mp4s = [f for f in files if str(f.get("name", "")).lower().endswith((".mp4", ".ogv", ".mpeg"))]
    if not mp4s:
        raise RuntimeError(f"No playable video file found in Internet Archive item '{identifier}'")
    # Prefer medium-sized MP4 for fast HTTP range streaming
    mp4s.sort(key=lambda f: int(f.get("size") or 999999999))
    chosen = mp4s[0]
    remote_url = f"https://archive.org/download/{identifier}/{urllib.parse.quote(chosen['name'])}"

    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", asset_name or identifier)[:48].strip("_")
    out_dir = os.path.join(out_root, "archive_video")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, f"{slug}_{int(start_sec)}s_{int(dur_sec)}s.mp4")

    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        cmd = [
            "ffmpeg", "-y", "-v", "warning",
            "-ss", str(start_sec),
            "-i", remote_url,
            "-t", str(dur_sec),
            "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p",
            "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0",
            "-an",
            dest,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"FFmpeg Internet Archive clip fetch failed:\n{proc.stderr}")
        print(f"[saved clip] {dest}")
    else:
        print(f"[cache clip] {dest}")

    md = meta.get("metadata", {})
    lic = str(md.get("licenseurl") or md.get("rights") or "Internet Archive")
    creator = str(md.get("creator") or "Internet Archive")
    title = str(md.get("title") or identifier)
    attrib = {
        "source": "Internet Archive",
        "id": identifier,
        "title": title,
        "creator": creator,
        "license": lic,
        "commercial_ok": is_commercial_license(lic) or ("publicdomain" in lic.lower()),
        "source_url": f"https://archive.org/details/{identifier}",
        "attribution_text": f"{title} by {creator} ({lic}) via Internet Archive",
        "file": dest,
    }
    write_attribution(out_dir, attrib)
    return attrib


# ---------------- BATCH MANIFEST FETCHER WITH FALLBACKS ----------------
def batch_download(manifest_path: str, out_root: str):
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    os.makedirs(out_root, exist_ok=True)
    asset_index = {}
    attributions = []

    for item in manifest.get("assets", []):
        aid = item["asset_id"]
        src = item.get("source", "wikimedia")
        mtype = item.get("type", "image")
        queries = [item.get("query", "")] + list(item.get("fallback_queries", []))
        queries = [q for q in queries if q]
        item_id = item.get("id", "")
        success = False
        last_err = ""

        try:
            if src == "archive" and item_id:
                res = archive_download_clip(
                    item_id,
                    out_root,
                    start_sec=float(item.get("start_sec", 10.0)),
                    dur_sec=float(item.get("dur_sec", 8.0)),
                    asset_name=aid,
                )
                asset_index[aid] = res
                attributions.append(res)
                success = True
            elif src == "archive":
                for q in queries:
                    hits = _archive_query(q, 3)
                    for h in hits:
                        try:
                            res = archive_download_clip(
                                h["id"],
                                out_root,
                                start_sec=float(item.get("start_sec", 10.0)),
                                dur_sec=float(item.get("dur_sec", 8.0)),
                                asset_name=aid,
                            )
                            asset_index[aid] = res
                            attributions.append(res)
                            success = True
                            break
                        except Exception as e:
                            last_err = str(e)
                    if success:
                        break
            elif src == "wikimedia":
                for q in queries:
                    try:
                        res = wikimedia_download(mtype, q, int(item.get("index", 0)), out_root, asset_name=aid)
                        asset_index[aid] = res
                        attributions.append(res)
                        success = True
                        break
                    except Exception as e:
                        last_err = str(e)
            elif src == "openverse":
                for q in queries:
                    try:
                        openverse_download(mtype, q, int(item.get("index", 0)), item.get("license", "commercial"), out_root)
                        success = True
                        break
                    except Exception as e:
                        last_err = str(e)
        except Exception as e:
            last_err = str(e)

        if not success:
            print(f"[WARN] Asset '{aid}' failed all queries ({last_err})", file=sys.stderr)
            asset_index[aid] = {"status": "FAILED", "error": last_err}

    idx_path = os.path.join(out_root, "asset_index.json")
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(asset_index, f, indent=2, ensure_ascii=False)
    attr_path = os.path.join(out_root, "ATTRIBUTION_LEDGER.json")
    with open(attr_path, "w", encoding="utf-8") as f:
        json.dump(attributions, f, indent=2, ensure_ascii=False)
    print(f"BATCH_OK: {len(attributions)}/{len(manifest.get('assets', []))} assets ready -> {idx_path}")


def main():
    parser = argparse.ArgumentParser(description="Search and download free CC0/CC-BY assets for Video Studio v2.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search")
    p_search.add_argument("--source", choices=["polyhaven", "ambientcg", "openverse", "sketchfab", "wikimedia", "archive"], required=True)
    p_search.add_argument("--type", choices=["hdri", "material", "model", "image", "audio", "video"], default="material")
    p_search.add_argument("--query", default="")
    p_search.add_argument("--license", choices=["cc0", "commercial", "all"], default="commercial")
    p_search.add_argument("--limit", type=int, default=8)

    p_dl = sub.add_parser("download")
    p_dl.add_argument("--source", choices=["polyhaven", "ambientcg", "openverse", "sketchfab", "wikimedia", "archive"], required=True)
    p_dl.add_argument("--type", choices=["hdri", "material", "model", "image", "audio", "video"], default="material")
    p_dl.add_argument("--id", default="")
    p_dl.add_argument("--query", default="")
    p_dl.add_argument("--index", type=int, default=0)
    p_dl.add_argument("--res", default="2k")
    p_dl.add_argument("--start", type=float, default=10.0)
    p_dl.add_argument("--dur", type=float, default=8.0)
    p_dl.add_argument("--name", default="")
    p_dl.add_argument("--license", choices=["cc0", "commercial", "all"], default="commercial")
    p_dl.add_argument("--out", default=DEFAULT_CACHE)

    p_batch = sub.add_parser("batch")
    p_batch.add_argument("--manifest", required=True, help="Compiled asset_manifest.json path")
    p_batch.add_argument("--out", default=DEFAULT_CACHE)

    args = parser.parse_args()
    if args.cmd == "search":
        if args.source == "polyhaven":
            polyhaven_search(args.type, args.query, args.limit)
        elif args.source == "ambientcg":
            ambientcg_search(args.query, args.limit)
        elif args.source == "openverse":
            openverse_search(args.type, args.query, args.license, args.limit)
        elif args.source == "sketchfab":
            sketchfab_search(args.query, args.limit)
        elif args.source == "wikimedia":
            wikimedia_search(args.type, args.query, args.limit)
        elif args.source == "archive":
            archive_search(args.query, args.limit)
    elif args.cmd == "download":
        if args.source == "polyhaven":
            polyhaven_download(args.type, args.id, args.res, args.out)
        elif args.source == "ambientcg":
            ambientcg_download(args.id, args.res, args.out)
        elif args.source == "openverse":
            openverse_download(args.type, args.query, args.index, args.license, args.out)
        elif args.source == "sketchfab":
            sketchfab_download(args.id, args.out)
        elif args.source == "wikimedia":
            res = wikimedia_download(args.type, args.query, args.index, args.out, asset_name=args.name)
            print(json.dumps(res, indent=2))
        elif args.source == "archive":
            res = archive_download_clip(args.id, args.out, start_sec=args.start, dur_sec=args.dur, asset_name=args.name)
            print(json.dumps(res, indent=2))
    elif args.cmd == "batch":
        batch_download(args.manifest, args.out)


if __name__ == "__main__":
    main()
