# 🎬 Smart Video Downloader CLI

A smart and powerful command-line tool for downloading videos from various websites.

---

## 🇬🇧 English

### ✨ Features

* 🎯 Smart download (yt-dlp + fallback)
* 📺 List available video qualities
* ⏱ Download specific time ranges
* ⚡ Fast multi-connection downloading
* 📊 Progress bar display
* 🌐 Works even on unsupported sites (HTML extraction)

---

### 📦 Requirements

* Python 3.8+
* yt-dlp
* requests
* tqdm

Install dependencies:

```bash
pip install yt-dlp requests tqdm
```

---

### 🚀 Usage (Step-by-step)

Run the script:

```bash
python fast.py
```

---

#### 1. Enter Video URL

```text
Enter video URL:
```

Paste your video link.

---

#### 2. Select Quality

The program shows available resolutions like:

```text
720p | mp4 | 50 MB
1080p | mp4 | 120 MB
```

Then choose:

```text
Select resolution (Enter = best):
```

Press Enter for best quality or type a resolution (e.g. `720`).

---

#### 3. (Optional) Time Range

You can download only part of the video:

```text
Enter range:
```

Examples:

```
7:00-10:00
00:01:30-00:02:45
```

Leave empty to download full video.

---

### 🧠 How It Works

1. First tries `yt-dlp`
2. If supported:

   * Shows qualities
   * Downloads normally
3. If not supported:

   * Fetches page HTML
   * Extracts video URL using regex
   * Downloads directly

---

### ⚠️ Notes

* Some sites may block direct download
* Extraction depends on page structure
* Use responsibly and respect copyright laws

---

---

## 🇮🇷 فارسی

### ✨ ویژگی‌ها

* 🎯 دانلود هوشمند (yt-dlp + حالت جایگزین)
* 📺 نمایش کیفیت‌های مختلف
* ⏱ دانلود بخشی از ویدیو
* ⚡ دانلود سریع
* 📊 نمایش نوار پیشرفت
* 🌐 پشتیبانی از سایت‌های ناشناخته با استخراج HTML

---

### 📦 پیش‌نیازها

* Python 3.8+
* yt-dlp
* requests
* tqdm

نصب:

```bash
pip install yt-dlp requests tqdm
```

---

### 🚀 نحوه استفاده (مرحله به مرحله)

اجرای برنامه:

```bash
python fast.py
```

---

#### 1. وارد کردن لینک ویدیو

```text
Enter video URL:
```

لینک ویدیو را وارد کنید.

---

#### 2. انتخاب کیفیت

برنامه کیفیت‌ها را نمایش می‌دهد:

```text
720p | mp4 | 50 MB
1080p | mp4 | 120 MB
```

سپس:

```text
Select resolution:
```

اگر چیزی وارد نکنید، بهترین کیفیت انتخاب می‌شود.

---

#### 3. (اختیاری) انتخاب بازه زمانی

برای دانلود بخشی از ویدیو:

```text
Enter range:
```

مثال:

```
7:00-10:00
00:01:30-00:02:45
```

اگر خالی بگذارید، کل ویدیو دانلود می‌شود.

---

### 🧠 نحوه کار

1. ابتدا با `yt-dlp` تست می‌کند
2. اگر پشتیبانی شود:

   * کیفیت‌ها نمایش داده می‌شود
   * دانلود انجام می‌شود
3. اگر پشتیبانی نشود:

   * سورس HTML صفحه گرفته می‌شود
   * لینک ویدیو استخراج می‌شود
   * دانلود مستقیم انجام می‌شود

---

### ⚠️ نکات

* بعضی سایت‌ها ممکن است محدودیت داشته باشند
* استخراج لینک به ساختار سایت وابسته است
* مسئولیت استفاده بر عهده کاربر است

---

## 🛠 Author

seyedhamid vahabzad
