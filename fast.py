import yt_dlp
import requests
import re
import os
from tqdm import tqdm

# -------- Time Parser --------
def parse_time(t):
    if ":" in t:
        parts = t.split(":")
        if len(parts) == 2:
            m, s = parts
            return int(m) * 60 + int(s)
        elif len(parts) == 3:
            h, m, s = parts
            return int(h) * 3600 + int(m) * 60 + int(s)
    return int(t)

# -------- Format Duration --------
def format_duration(sec):
    if not sec:
        return "Unknown"
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    if h:
        return f"{h}:{m:02}:{s:02}"
    return f"{m}:{s:02}"

# -------- Progress --------
pbar = None

def progress_hook(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        downloaded = d.get('downloaded_bytes', 0)
        if total:
            pbar.total = total
            pbar.update(downloaded - pbar.n)

# -------- List Formats --------
def list_formats(url):
    with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
        info = ydl.extract_info(url, download=False)

    print("\n🎬 Title:", info.get("title"))
    print("⏱ Duration:", format_duration(info.get("duration")))
    print("\n📺 Available Qualities:\n")

    formats = info["formats"]
    resolutions = {}

    for f in formats:
        if f.get("vcodec") == "none":
            continue
        height = f.get("height")
        if not height:
            continue
        tbr = f.get("tbr") or 0
        if height not in resolutions:
            resolutions[height] = f
        else:
            if tbr > (resolutions[height].get("tbr") or 0):
                resolutions[height] = f

    sorted_res = dict(sorted(resolutions.items()))

    for r in sorted_res:
        f = sorted_res[r]
        ext = f.get("ext")
        size = f.get("filesize") or f.get("filesize_approx")
        size_str = f"{round(size/1024/1024,2)} MB" if size else "Unknown"
        print(f"{r}p  |  {ext}  |  {size_str}")

    return sorted_res

# -------- Parse Time Range --------
def parse_range(text):
    parts = text.split(",")
    sections = []
    for p in parts:
        start, end = p.split("-")
        start = parse_time(start.strip())
        end = parse_time(end.strip())
        sections.append(f"*{start}-{end}")
    return sections

# -------- Download with yt_dlp --------
def download_video(url, height, formats_dict, sections=None):
    global pbar

    ydl_opts = {
        "format": f"bestvideo[height<={height}]+bestaudio/best[height<={height}]",
        "outtmpl": "%(title)s.%(ext)s",
        "quiet": True,
        "noplaylist": True,
        "progress_hooks": [progress_hook],
        "concurrent_fragment_downloads": 10,
        "retries": 20,
        "fragment_retries": 20,
        "skip_unavailable_fragments": True,
        "hls_prefer_native": True,
        "merge_output_format": "mp4"
    }

    if sections:
        ydl_opts["download_sections"] = sections

    pbar = tqdm(unit="B", unit_scale=True, desc="Downloading")

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    pbar.close()
    print("✅ Download finished!")

# -------- Extract Direct Video URL from Page --------
def extract_video_url_from_page(page_url):
    """
    صفحه HTML رو دانلود می‌کنه و دنبال تگ <source> یا <video> با src ویدیو می‌گرده
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36",
        "Referer": page_url,
    }

    print("🔍 Fetching page HTML...")
    resp = requests.get(page_url, headers=headers, timeout=15)
    resp.raise_for_status()
    html = resp.text

    # الگوهای مختلف برای پیدا کردن URL ویدیو
    patterns = [
        r'<source[^>]+src=["\']([^"\']+\.mp4[^"\']*)["\']',   # <source src="...mp4">
        r'<source[^>]+src=["\']([^"\']+\.m3u8[^"\']*)["\']',  # <source src="...m3u8"> (HLS)
        r'<video[^>]+src=["\']([^"\']+\.mp4[^"\']*)["\']',    # <video src="...mp4">
        r'"file"\s*:\s*["\']([^"\']+\.mp4[^"\']*)["\']',      # JSON: "file": "...mp4"
        r'"src"\s*:\s*["\']([^"\']+\.mp4[^"\']*)["\']',       # JSON: "src": "...mp4"
        r'https?://[^\s"\'<>]+\.mp4[^\s"\'<>]*',              # هر URL که .mp4 داشته باشه
    ]

    for pattern in patterns:
        matches = re.findall(pattern, html, re.IGNORECASE)
        if matches:
            print(f"✅ Found video URL via pattern!")
            return matches[0]  # اولین نتیجه

    return None

# -------- Direct Download --------
def direct_download(video_url, page_url, filename="video.mp4"):
    """
    مستقیم از URL ویدیو دانلود می‌کنه با Referer درست
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36",
        "Referer": page_url,
    }

    print(f"⬇️  Direct downloading from:\n{video_url}\n")

    resp = requests.get(video_url, headers=headers, stream=True, timeout=30)
    resp.raise_for_status()

    total = int(resp.headers.get("Content-Length", 0))

    with tqdm(total=total, unit="B", unit_scale=True, desc="Downloading") as bar:
        with open(filename, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 64):
                if chunk:
                    f.write(chunk)
                    bar.update(len(chunk))

    print(f"✅ Saved as: {filename}")

# -------- Smart Download: yt_dlp اول، fallback بعد --------
def smart_download(url):
    """
    اول yt_dlp رو امتحان می‌کنه.
    اگه سایت پشتیبانی نشه، از HTML صفحه URL ویدیو رو استخراج می‌کنه.
    """
    print("\n🚀 Trying yt_dlp first...")

    try:
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)

        # اگه موفق شد، جریان عادی
        formats_dict = list_formats(url)
        best = max(formats_dict.keys())
        res = input(f"\nSelect resolution (Enter = {best}p): ").strip()
        height = int(res) if res else best

        print("\n⏱ Optional time range (e.g. 7:00-10:00 or Enter to skip):")
        tr = input("Enter range: ").strip()
        sections = parse_range(tr) if tr else None

        download_video(url, height, formats_dict, sections)

    except yt_dlp.utils.DownloadError as e:
        print(f"\n⚠️  yt_dlp failed: {e}")
        print("🔄 Falling back to direct extraction...\n")

        video_url = extract_video_url_from_page(url)

        if video_url:
            # اگه URL relative بود، کاملش کن
            if video_url.startswith("//"):
                video_url = "https:" + video_url
            elif video_url.startswith("/"):
                from urllib.parse import urlparse
                parsed = urlparse(url)
                video_url = f"{parsed.scheme}://{parsed.netloc}{video_url}"

            print(f"🎯 Video URL found: {video_url}")
            filename = input("Save as (Enter = video.mp4): ").strip() or "video.mp4"
            direct_download(video_url, page_url=url, filename=filename)
        else:
            print("❌ Could not find video URL in page source.")
            print("💡 Try manually inspecting the page in browser DevTools (Network tab).")

# -------- Main --------
if __name__ == "__main__":
    url = input("Enter video URL: ").strip()
    smart_download(url)