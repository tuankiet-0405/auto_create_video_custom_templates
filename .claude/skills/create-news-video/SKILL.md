---
name: create-news-video
description: Tạo video 9:16 dài 2–3 phút (8–15 scene) từ URL bài báo, file .txt, hoặc bất kỳ chủ đề nào. Trigger khi user yêu cầu tạo video tin tức, làm short news, làm bản tin video, render tin thành video, làm TikTok tin tức. Output: video.mp4 + voice.mp3 + script.txt cho CapCut.
---

# Create News Video Skill

Generate a Vietnamese 9:16 motion-graphic news video from a URL or .txt file.

## Input

Single argument: a news article URL (starts with `http://` or `https://`) OR a path to a `.txt` file.

## Workflow (MUST follow these steps in order)

### Step 1: Detect input type

- Starts with `http://` or `https://` → **URL mode**
- Ends with `.txt` or is a file path → **File mode**
- Otherwise (free topic, keyword, question) → **Topic mode**

### Step 2: Fetch content

**URL mode:**
- Use `WebFetch` with prompt:
  ```
  Trích xuất từ trang này:
  - title (string): tiêu đề bài báo
  - content (string): nội dung chính, ~500-1500 từ
  - ogImage (string|null): URL ảnh og:image (meta og:image hoặc ảnh đầu bài)
  - domain (string): domain của URL (vd "vnexpress.net")
  Trả về JSON với 4 field trên.
  ```
- If WebFetch fails (paywall, JS-rendered, 4xx) → tell user to save content to a .txt file and pass that instead. Stop.

**File mode:**
- Use `Read` to read the .txt file
- Title = first non-empty line (strip whitespace, max 80 chars)
- Content = remaining lines joined
- ogImage = `null`
- domain = `"local"`
- `source.url` = `""` (empty — img-* scenes MUST provide `screenshotUrl` manually)

**Topic mode** *(user cho đề tài, không có URL):*

Bước 2a — **Tìm bài báo thật** bằng WebSearch:
```
Query: "<đề tài> <năm hiện tại> site:vnexpress.net OR tuoitre.vn OR baodautu.vn OR thanhnien.vn"
```
- Ưu tiên: bài mới nhất, có số liệu, từ báo uy tín (vnexpress > tuoitre > thanhnien)
- Chọn **1 bài phù hợp nhất** làm source chính
- Nếu WebSearch không có kết quả tốt → thử lại không giới hạn domain

Bước 2b — **Fetch bài đã chọn** (giống URL mode):
- Use `WebFetch` lấy title, content, ogImage, domain từ URL đó
- Nếu fetch thất bại → chọn bài thứ 2 từ kết quả search, retry

Bước 2c — **Tìm thêm URL phụ** cho img-* scenes (tùy số lượng img-* cần):
- Với mỗi img-* scene cần `screenshotUrl` riêng → WebSearch thêm URL liên quan
- Ví dụ: scene dẫn số liệu GDP → search "GDP Việt Nam 2025 site:gso.gov.vn"
- Lưu các URL phụ này để dùng làm `screenshotUrl` trong templateData

> **Lưu ý về chất lượng ảnh chụp — domain được tối ưu sẵn:**
> Pipeline tự chụp đúng vùng nội dung (không lẫn navbar/ads) cho các domain sau.
> Ưu tiên dùng URL từ các domain này khi search screenshotUrl:
>
> *Tin tức VN:* `vnexpress.net` · `tuoitre.vn` · `thanhnien.vn` · `dantri.com.vn` · `zingnews.vn` · `vietnamnet.vn` · `baodautu.vn` · `laodong.vn` · `nhandan.vn` · `tienphong.vn`
>
> *GitHub & code:* `github.com` (chụp README) · `npmjs.com` (package page) · `pypi.org` (project page)
>
> *AI / Research:* `huggingface.co` (model card) · `arxiv.org` (paper abstract)
>
> *Tech blogs:* `dev.to` · `medium.com` · `producthunt.com`
>
> *Quốc tế:* `theguardian.com` · `bbc.com` · `reuters.com`
>
> Domain khác → pipeline vẫn chụp được nhưng sẽ là full-page (có thể lẫn navbar).

**Chiến lược screenshotUrl theo loại tech content** (xem bảng đầy đủ trong phần Bước C bên dưới)

Quy tắc chung:
- Mỗi img-* scene phải dùng **URL khác nhau** (không lặp)
- Nếu không tìm được bài review → dùng sub-page của repo: `/releases`, `/issues`, `/graphs/contributors`
- GitHub sub-pages: `github.com/{repo}/releases` → changelog, `github.com/{repo}/discussions` → community

Sau bước 2a-2c, xử lý tiếp như URL mode bình thường với URL đã tìm được.



### Step 3: Create slug + output directory

- slug = lowercase ASCII (strip Vietnamese diacritics, đ→d), replace non-alphanumeric with `-`, trim dashes, max 40 chars
- timestamp = current local time as `YYYYMMDD-HHmm`
- outputDir = `output/<slug>-<timestamp>/`
- Use Bash: `mkdir -p <outputDir>`

### Step 4: Generate script.json

> **🚨 CRITICAL — READ BEFORE WRITING ANY JSON:**
> - **DO NOT include a `visual` field** in any scene. The `visual` block is **DEPRECATED** and will be ignored. Only `templateData` is used.
> - **ALWAYS prefer the new templates** (`breaking`, `split`, `magazine`, `timeline`, `quote`, `verdict`) over the old ones (`callout`, `stat-hero`, `feature-list`).
> - **NEVER use `callout` or `stat-hero` when `breaking`, `split`, or `magazine` is more appropriate.**

Use schema from `src/render/script-schema.ts`. Key rules:

**Script content (Vietnamese):**
- Total voiceText: **350–500 words** → 2–3 phút at speed 1.0
- Number of scenes: **8–15** (1 hook + 6–13 body + 1 outro)
- Each scene voiceText: 1–5 sentences, văn nói (spoken style); xem word budget bên dưới
- No emoji, no markdown in voiceText

**Word budget per scene position:**

| Vị trí | Loại scene | Số từ | Thời lượng |
|---|---|---|---|
| Scene 1 (Hook) | hook | 15–25 từ | 5–8s |
| Scene 2 (Sự kiện) | breaking | 35–50 từ | 12–17s |
| Scene 3–4 (Focal point) | split / callout | 40–55 từ | 13–18s |
| Scene 5–8 (Evidence) | magazine / timeline / breaking | 40–60 từ | 13–20s |
| Scene 9 (Quote) | quote | 20–35 từ | 7–12s |
| Scene 10 (Counterpoint) | callout / split | 30–45 từ | 10–15s |
| Scene 11 (Verdict) | verdict | 40–55 từ | 13–18s |
| Scene 12 (Đúc kết) | callout / quote | 20–30 từ | 7–10s |
| Scene cuối (Outro) | outro | 12–18 từ | 4–6s |

---

## CONTENT TYPE & 3-ACT STRUCTURE (BẮT BUỘC ĐỌC TRƯỚC KHI VIẾT)

### Bước A: Phân loại content type

Xác định loại nội dung để chọn cấu trúc phù hợp:

| Type | Đặc điểm | Ví dụ |
|---|---|---|
| **A — Breaking News** | Sự kiện mới xảy ra, fact-driven | Thiên tai, chính sách mới, kết quả bầu cử |
| **B — Explainer** | Giải thích tại sao/cách nào X hoạt động | React, AI, kinh tế lượng tử |
| **C — Listicle** | Top N điều, mẹo, lợi ích, sai lầm | "5 lý do...", "Top 10 ứng dụng..." |
| **D — Analysis** | X tốt hay xấu, ai thắng ai thua | Đánh giá chính sách, phân tích chiến lược |
| **E — Human Interest** | Câu chuyện người thật, case study | Startup thành công, nhân vật truyền cảm hứng |
| **F — Tech Deep-Dive** | GitHub repo, AI model, release notes, benchmark | Trending repo, model launch, version changelog |

> **Nhận diện Tech content (Type F):** Nếu topic/URL chứa `github.com`, `huggingface.co`, `arxiv.org`, "AI model", "release", "benchmark", "trending repo" → bắt buộc đọc mục "🖥️ Tech Templates" bên dưới trước khi viết script.

### Bước B: Cấu trúc 3 hồi chuẩn (12 scene)

**HỒI 1 — SETUP (2 scene, ~60 từ)**
> Mục tiêu: Gây tò mò mạnh. KHÔNG giải thích ngay. Tạo curiosity gap.

- **Scene 1** → hook variant (**type="hook"** — chọn 1 trong 3 dưới đây):
  - `hook-cinematic` — breaking news, drama, sự kiện lớn → eyebrow + headline ngắn + 1 câu shock mạnh
  - `hook-stat`      — số liệu kỷ lục, Top N, milestone → con số khổng lồ làm focal point
  - `hook-question`  — explainer, how-to, curiosity gap → câu hỏi gây tò mò + hint "câu trả lời ở dưới"
- **Scene 2** → `breaking` — Who/What/Where/When + 3 fact quan trọng nhất

**HỒI 2 — EVIDENCE (7–8 scene, ~280–360 từ)**
> Mục tiêu: Xây dựng luận điểm, dẫn chứng, chiều sâu. Đỉnh điểm ở scene 8–9.

- **Scene 3** → `img-anchor` *(ưu tiên nếu có URL nguồn)* hoặc `split` — Dẫn nguồn / con số focal point
- **Scene 4** → `magazine` — 3 nguyên nhân / hậu quả / điểm chính (đánh số 01/02/03)
- **Scene 5** → `img-evidence` *(ưu tiên nếu có URL số liệu)* hoặc `timeline` — Số liệu chính thống / diễn tiến
- **Scene 6** → `breaking` — Chi tiết kỹ thuật / cơ chế / chính sách / điều kiện áp dụng
- **Scene 7** → `img-witness` *(ưu tiên nếu có URL bài có hình ảnh mạnh)* hoặc `magazine` — Tác động / đối tượng
- **Scene 8** → `quote` — Chuyên gia / người trong cuộc nói gì (có tên + chức danh)
- **Scene 9** → `img-anchor` *(ưu tiên nếu có URL phụ khác)* hoặc `callout` — Góc khuất / bằng chứng bổ sung
- **Scene 10** → `verdict` — "Điều này có nghĩa gì với bạn?" Kết nối macro → cuộc sống viewer

**HỒI 3 — RESOLUTION (2 scene, ~70 từ)**
> Mục tiêu: Kết đanh — 1 câu đáng nhớ + CTA.

- **Scene 11** → `callout` hoặc `quote` — 1 câu ngắn, đáng nhớ, dễ share
- **Scene 12** → `outro` — CTA chuẩn

### Bước C: Quy tắc co giãn

```
Bài ngắn < 400 từ  →  8 scene: bỏ scene 5, 6, 9; ghép nội dung vào scene 4
Bài dài > 700 từ   →  14 scene: tách scene 4 thành 4a+4b, thêm split ở vị trí 6
Không có quote     →  Thay scene 8 bằng verdict thứ 2 hoặc callout với data
Không có timeline  →  Thay scene 5 bằng magazine thứ 2 (tiêu đề: "Tác động theo lĩnh vực")
Chủ đề công nghệ  →  Xem bảng chi tiết bên dưới
Chủ đề chiến sự   →  Scene 2 breaking bắt buộc; scene 5 timeline bắt buộc; thêm quote 2 phía
Chủ đề kinh tế    →  Thêm split về %; magazine so sánh trước/sau; verdict về tác động túi tiền
Có URL nguồn rõ   →  Scene 3 img-anchor (thay split); scene 5 img-evidence nếu có URL số liệu
Có URL bài drama  →  Scene 7 img-witness (thay magazine); tạo visual impact mạnh
```

**🖥️ Tech content — chiến lược img-* theo loại:**

| Loại tech content | Scene 3 img-anchor | Scene 5 img-evidence | Scene 7 img-witness |
|---|---|---|---|
| **GitHub repo mới** | `github.com/{owner}/{repo}` → README | `github.com/{repo}/releases` hoặc benchmark blog | Demo website nếu có, hoặc `github.com/{owner}` profile |
| **AI model launch** | `huggingface.co/{org}/{model}` → model card | `arxiv.org/abs/{id}` abstract hoặc benchmark page | Demo/Spaces URL nếu có |
| **npm/PyPI package** | `npmjs.com/package/{name}` hoặc `pypi.org/project/{name}` | GitHub repo của package | Bài review trên `dev.to` |
| **Tool / SaaS launch** | `producthunt.com/posts/{tool}` hoặc trang chủ | GitHub repo nếu open-source | Demo video hoặc landing page |
| **Tech news / release** | URL bài tin gốc (VnExpress, thanhnien...) | URL trang chính thức công bố | Bài phân tích trên `dev.to` hoặc `medium.com` |
| **Top N repos / list** | `github.com/trending` hoặc từng repo URL | Repo nổi bật nhất trong list | Demo của repo #1 |

**URL sub-page hữu ích khi thiếu nguồn:**
- `github.com/{repo}/releases` → changelog, version mới nhất
- `github.com/{repo}/issues` → community, số lượng users
- `github.com/{repo}/graphs/contributors` → team size, activity
- `huggingface.co/{model}/discussions` → community reactions
- `arxiv.org/abs/{id}` → paper abstract (chụp đẹp, có metadata)

### Bước D: Ma trận chọn template (decision tree)

```
[Ưu tiên img-* trước — kiểm tra điều kiện này đầu tiên]
Scene cần dẫn nguồn bài báo / cite URL cụ thể?        → img-anchor
Scene dẫn số liệu từ tổ chức chính thống (có URL)?    → img-evidence
Scene breaking drama, cần hình ảnh để tin (có URL)?    → img-witness

[🎬 Video / Spotlight — user cung cấp media]
Scene user cung cấp video clip để nhúng vào?           → video-showcase
Scene cần làm nổi bật 1 người / sản phẩm / dự án?     → spotlight

[🖥️ Tech content — kiểm tra TRƯỚC khi dùng template generic]
Scene là GitHub repo mới / trending?                   → tech-repo
Scene so sánh hiệu năng (req/s, latency, score...)?    → tech-benchmark
Scene là version release / changelog?                  → tech-release
Scene là AI model launch (GPT, Gemini, Claude...)?     → tech-model
Scene cần show command line / code snippet / install?  → terminal
Scene là how-to / hướng dẫn theo bước (2–4 bước)?     → steps

[Nếu không có template nào phù hợp ở trên]
Scene có số liệu lớn làm focal point?                  → split
Scene là tin khẩn, time-sensitive, cần 3 fact?         → breaking
Scene là danh sách chính xác 3 mục?                    → magazine
Scene theo thứ tự thời gian (2–3 mốc)?                 → timeline
Scene trích dẫn người cụ thể có tên?                   → quote
Scene là kết luận tổng thể / checklist?                → verdict
Scene là tuyên bố ngắn, táo bạo, counterpoint?         → callout
Scene cần giải thích dạng văn xuôi dài?                → narration  ← FALLBACK
Scene đầu tiên (breaking / drama)?              → hook-cinematic  (LOCKED)
Scene đầu tiên (số liệu / Top N / milestone)?    → hook-stat       (LOCKED)
Scene đầu tiên (explainer / how-to / curiosity)?  → hook-question   (LOCKED)
Scene cuối cùng?                                       → outro           (LOCKED)
```

> **Quy tắc vàng cho Tech content:**
> - Video về GitHub trending → **mỗi repo nên có 1 scene `tech-repo`** (hoặc `img-anchor` nếu chưa có đủ data)
> - Video về AI model → **scene giới thiệu model dùng `tech-model`**, scene benchmark dùng `tech-benchmark`
> - Video về release/update → **scene changelog dùng `tech-release`**
> - Có code/lệnh cần demo → **dùng `terminal`** thay vì nhét vào `callout`
> - `narration` là **last resort** — chỉ dùng khi không có template nào phù hợp hơn

---

**Available templates (choose the best fit per scene):**

**Universal templates:**

| Template | When to use | Required fields |
|---|---|---|
**🎬 Hook templates (scene type=hook, chọn đúng variant):**

| Template | When to use | Required fields |
|---|---|---|
| `hook-cinematic` | Breaking news · Drama · Sự kiện lớn · Scandal | `eyebrow` (max 40), `headline` (max 60), `subhead?` (max 80), `badgeLabel?`, `channelName?`, `tickerText?` (max 120) |
| `hook-stat`      | Số liệu kỷ lục · Top N · Milestone · GitHub Stars | `catLabel` (max 30), `statValue` (max 12), `statUnit` (max 60), `headline` (max 100), `catIcon?`, `ctxLabel?`, `statSup?`, `sourceText?`, `channelName?` |
| `hook-question`  | Explainer · How-to · "Bạn có biết...?" · Curiosity gap | `tagLabel` (max 30), `questionText` (max 100), `tagIcon?`, `questionLabel?`, `hintText?`, `channelName?` |
| `list` | Numbered list of top facts/tips | `tag`, `title`, `items[]` max 3×60 chars, `source?` |
| `headline` | Urgent news with key facts | `title` (max 80), `facts[]` max 3 `{label,value}`, `ticker?` |
| `timeline` | Chronological events / milestones | `tag`, `title`, `events[]` min 2 max 3 `{date,event,subtext?}` |
| `quote` | Notable quote from a person | `quote` (max 120), `author`, `role?`, `context?` |
| `verdict` | Conclusion / summary with checklist | `verdictLabel`, `title`, `points[]` max 3×60, `icon?` |
| `story` | Narrative text block / case study | `tag`, `title`, `body` (max 200), `source?` |
| `comparison` | Two sides compared with spec bars & scores | `headline` (max 40), `eyebrow?` (max 30, e.g. "ĐỐI ĐẦU TRỰC TIẾP"), `left {label,value,color,specs?[],totalScore?}`, `right {label,value,color,winner?,specs?[],totalScore?}` · `specs[]`: mảng `{name: string max 12, score: number 0–10}`, 2–4 mục (Chip, Camera, Pin, Giá…) · `totalScore`: tự tính nếu bỏ trống |
| `callout` | Bold single statement | `statement` (max 80), `tag?` |
| `outro` | Last scene ALWAYS | `ctaTop`, `channelName`, `source` |
| `close` | Minimal alternative to outro | `ctaTop`, `channelName`, `source` |

**🖥️ Tech-specific templates (ưu tiên cao hơn generic khi content phù hợp):**

| Template | When to use | Required fields |
|---|---|---|
| `tech-repo` | GitHub repo mới / trending / showcase | `repoOwner`, `repoName`, `headline` (max 80), `stars`, `forks`, `language`, `desc?` (max 120), `languageColor?` (hex), `screenshotUrl?` |
| `tech-benchmark` | So sánh hiệu năng: req/s, ms latency, accuracy | `tag`, `headline`, `metric` ("Req/sec · Higher = better"), `items[]` min 2 max 6 `{label, value 0-100, displayValue, winner?, color?}`, `screenshotUrl?` |
| `tech-release` | Version changelog / release notes | `packageName`, `version`, `items[]` min 1 max 5 `{type: feat/fix/perf/break, text}`, `versionName?`, `releaseDate?`, `screenshotUrl?` |
| `tech-model` | AI model launch / announcement | `org`, `modelName`, `tagline` (max 120), `chips[]` max 5 (ctx size, type, license...), `scores[]` min 2 max 4 `{bench, score, context?, isTop?}`, `screenshotUrl?` |

**🎬 Video & Spotlight templates (user-supplied media):**

| Template | When to use | Required fields |
|---|---|---|
| `video-showcase-b2` | Nhúng video clip user cung cấp vào scene | `tag` (max 40), `title` (max 100), `videoFile` (đường dẫn tuyệt đối đến file .mp4/.webm/.mov), `caption?` (max 150), `sourceUrl?` (max 80), `ctaLabel?` (max 50), `duration?` (max 10, vd "2:14") |
| `spotlight` | Làm nổi bật 1 nhân vật / sản phẩm / dự án với stats & tags | `eyebrow` (max 40), `icon` (emoji), `title` (max 80), `body` (max 200), `stats[]` `{value, label}` max **3**, `tags[]` max **4** (max **25** chars each) |

> **🎬 video-showcase — Quy tắc `videoFile`:**
> - Phải là **đường dẫn tuyệt đối** đến file trên máy, ví dụ:
>   - Windows: `"C:/Users/Kiet/Videos/demo-clip.mp4"`
>   - Linux/Mac: `"/home/user/clips/clip.mp4"`
> - Pipeline tự động copy file vào `<outputDir>/clips/` khi chạy
>
> **🚨 CRITICAL RULE 1 — DURATION MATCH (video không được bị cắt):**
> - Bạn **BẮT BUỘC PHẢI** chạy lệnh sau trước khi viết `voiceText`:
>   ```
>   ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "đường/dẫn/video.mp4"
>   ```
> - Sau khi có thời lượng, tính: **Số chữ tối thiểu = Thời lượng (giây) × 3.5**
> - *Ví dụ:* video 63 giây → `voiceText` PHẢI ≥ **221 từ**. Viết thiếu = video bị CẮT NGANG = lỗi KHÔNG THỂ CHẤP NHẬN.
>
> **🚨 CRITICAL RULE 2 — NỘI DUNG PHẢI SÁT THỰC TẾ (không bịa):**
> - Bạn **BẮT BUỘC PHẢI** xem nội dung video trước khi viết `voiceText`. Dùng ffmpeg trích xuất frames:
>   ```
>   ffmpeg -y -i "đường/dẫn/video.mp4" -vf fps=1/10 scratch/frames/frame_%03d.jpg
>   ```
> - Sau đó dùng tool đọc file ảnh để xem từng frame và **mô tả ĐÚNG những gì hiển thị trên màn hình** (UI nào, bước nào, hành động nào).
> - **TUYỆT ĐỐI KHÔNG** được tự bịa kịch bản (như "lập trình viên đang đi dạo", "mở laptop", "diff Python"...) nếu video không có cảnh đó. `voiceText` phải là bình luận trực tiếp về những gì viewer đang thấy.
> - **Idempotent**: file đã copy rồi thì không copy lại
> - Định dạng hỗ trợ: `.mp4` `.webm` `.mov` `.mkv`

**🟡 Fallback templates (dùng khi không có template nào phù hợp hơn):**

| Template | When to use | Required fields |
|---|---|---|
| `narration` | Giải thích văn xuôi dài, không có data cụ thể | `tag`, `text` (max 300), `highlight?` (max 120 — câu quan trọng nhất), `source?` |
| `steps` | Hướng dẫn theo bước (2–4 bước), how-to, tutorial | `tag`, `title`, `steps[]` min 2 max 4 `{action, desc?, badge?}`, `activeStep?` (0-indexed) |
| `terminal` | Show lệnh CLI, code snippet, install command | `tag`, `headline`, `lines[]` min 1 max 12 `{type: cmd/out-success/out-info/out-warn/out-error/out-dim/blank, text?}`, `sub?`, `callout?` (kết quả/impact) |

**⚠️ Content limits (MUST NOT exceed — prevents overflow):**
- `magazine.items`: max 3 items, each max 60 chars
- `breaking.facts`: max 3 facts
- `timeline.events`: max 3 events, each max 60 chars
- `verdict.points`: max 3 points, each max 60 chars
- `feature-list.bullets`: max 4 bullets, each max 50 chars
- `quote.quote`: max 120 chars (1–2 short sentences)
- `tech-benchmark.items`: min 2, max 6; `value` là 0–100 (% relative so với winner)
- `tech-release.items`: max 5 changelog items
- `tech-model.scores`: min 2, max 4 eval scores; `isTop: true` cho score cao nhất
- `terminal.lines`: max 12 lines; dùng `{type:"blank"}` để tạo khoảng trống
- `narration.text`: max 300 chars; `highlight` max 120 chars
- `steps.steps`: min 2, max 4; `activeStep` là 0-indexed (0 = bước 1)
- If content needs more items → **split into 2 separate scenes**

**Template selection guidance:**
- Use `headline` for urgent/time-sensitive news (accidents, announcements)
- Use `list` for listicle content (top 3 reasons, 3 tips)
- Use `timeline` for stories with chronological progression
- Use `quote` when an important person said something notable
- Use `verdict` for the body's conclusion before outro
- Use `callout` for a bold contrarian/surprising claim

---

## 📸 IMG-* SCREENSHOT TEMPLATES (QUAN TRỌNG)

### Khi nào dùng — nguyên tắc "cần thiết"

**Không có số lượng tối thiểu hay tối đa.** Dùng img-* khi và chỉ khi nội dung **thực sự cần** visual evidence tại thời điểm đó.

**Tự hỏi trước mỗi scene img-*:**
> *"Nếu không có ảnh này, viewer có thiếu bằng chứng quan trọng không?"*
> - CÓ → dùng img-*
> - KHÔNG → dùng template khác (quote, list...)

**Những lúc dùng img-* là có lý:**
- ✅ Dẫn nguồn cụ thể một claim quan trọng ("theo VnExpress ngày X...")
- ✅ Hiển thị số liệu từ tổ chức có thẩm quyền (bộ ngành, cơ quan chính thống)
- ✅ Breaking news / sự kiện cần hình ảnh để tin (thiên tai, tai nạn, sự kiện lớn)
- ✅ Giới thiệu tool/repo cần thấy README/demo để hiểu sản phẩm
- ✅ Top N showcase — muốn show từng item bằng ảnh thực (1 img-* per item)

**Những lúc KHÔNG nên dùng img-*:**
- ❌ Chỉ để "có ảnh cho đủ số" — thiếu URL thực, hoặc screenshot không thêm thông tin
- ❌ Nội dung tự giải thích tốt qua text (magazine, feature-list đủ dùng)
- ❌ Không có screenshotUrl phù hợp, phải dùng trùng URL với scene trước

**Pivot point tốt để đặt img-* (nếu cần):**
- Sau claim chính (scene 2–3): `img-anchor` → setup credibility
- Đỉnh bằng chứng (scene 5–7): `img-evidence` → số liệu có nguồn
- Drama/visual punch (scene 7–9): `img-witness` → gây ấn tượng


### 3 loại template và cách chọn

| Template | Layout | Dùng khi | screenshotUrl nên là |
|---|---|---|---|
| `img-anchor` | Text ngắn + screenshot card lớn + citation strip | Trích dẫn bài báo gốc, cite nguồn | URL bài báo chính (`script.metadata.source.url`) |
| `img-evidence` | Screenshot nhỏ trên + số liệu + phân tích bên dưới | Dẫn số liệu, thống kê từ nguồn cụ thể | URL trang chứa số liệu đó (bộ/ngành/cơ quan) |
| `img-witness` | Screenshot full-bleed background + text overlay | Breaking news, sự kiện drama, hình ảnh gây ấn tượng | URL trang tin có ảnh đẹp / báo chính thống |

### screenshotUrl — quy tắc chọn URL

```
Mỗi img-* scene CÓ THỂ dùng URL riêng qua field screenshotUrl.
Nếu KHÔNG có screenshotUrl → pipeline dùng script.metadata.source.url.

Khi nào nên thêm screenshotUrl riêng:
  ✅ Scene dẫn số liệu từ bộ ngành/tổ chức khác → URL báo cáo đó
  ✅ Scene trích dẫn nghiên cứu/khảo sát → URL nghiên cứu
  ✅ Muốn hiển thị trang web khác nguồn chính → URL đó

Khi nào KHÔNG cần screenshotUrl (để pipeline dùng source.url):
  ✅ Scene cite bài báo gốc đang làm video
  ✅ Không biết URL phụ cụ thể
  ✅ Muốn nhất quán
```

**Cách lấy domain từ screenshotUrl cho chip/label:**
- `https://gso.gov.vn/...` → domain = `"gso.gov.vn"`, chip = `"GSO"`
- `https://theguardian.com/...` → domain = `"theguardian.com"`, chip = `"Guardian"`
- `https://vnexpress.net/...` → domain = `"vnexpress.net"`, chip = `"VnExpress"`

### Field limits cho img-* templates

| Template | Field | Giới hạn |
|---|---|---|
| `img-anchor` | `tag` | max 30 chars |
| `img-anchor` | `headline` | max 80 chars |
| `img-anchor` | `chips[]` | 1–4 chips, mỗi chip max 25 chars |
| `img-evidence` | `tag` | max 30 chars |
| `img-evidence` | `headline` | max 80 chars |
| `img-evidence` | `statValue` | max 20 chars (số to hiển thị) |
| `img-evidence` | `statUnit` | max 40 chars (đơn vị) |
| `img-evidence` | `body` | max 100 chars (optional) |
| `img-witness` | `eyebrow` | max 30 chars |
| `img-witness` | `headline` | max 100 chars |
| `img-witness` | `body` | max 120 chars (optional) |

### Ví dụ JSON cho cả 3 loại

**img-anchor** (trích dẫn bài báo gốc):
```json
{
  "id": "body-3", "type": "body",
  "voiceText": "Theo VnExpress, doanh số bán hàng tăng mạnh sau khi chính sách được ban hành.",
  "templateData": {
    "template": "img-anchor",
    "tag": "DẪN NGUỒN",
    "headline": "Doanh số tăng mạnh sau chính sách mới",
    "chips": ["VnExpress", "T5/2025", "Xác nhận"],
    "screenshotUrl": "https://vnexpress.net/doan-so-tang-manh"
  }
}
```

**img-evidence** (dẫn số liệu từ nguồn khác):
```json
{
  "id": "body-5", "type": "body",
  "voiceText": "Theo Tổng cục Thống kê, GDP quý một tăng bảy phẩy hai phần trăm so với cùng kỳ.",
  "templateData": {
    "template": "img-evidence",
    "tag": "SỐ LIỆU CHÍNH THỨC",
    "headline": "GDP tăng cao nhất 3 năm gần đây",
    "statValue": "7.2%",
    "statUnit": "TĂNG TRƯỞNG GDP Q1",
    "body": "Nguồn: Tổng cục Thống kê Việt Nam",
    "screenshotUrl": "https://gso.gov.vn/bai-viet-gdp-q1"
  }
}
```

**img-witness** (bằng chứng hình ảnh, breaking):
```json
{
  "id": "body-7", "type": "body",
  "voiceText": "Hình ảnh vệ tinh và báo cáo thực địa cho thấy mức độ thiệt hại nghiêm trọng.",
  "templateData": {
    "template": "img-witness",
    "eyebrow": "CHỨNG CỨ THỰC TẾ",
    "headline": "Hình ảnh vệ tinh ghi nhận thiệt hại",
    "body": "Khu vực rộng hơn 500km² bị ảnh hưởng theo Reuters"
  }
}
```

### SFX mặc định cho img-* templates

| Template | SFX mặc định |
|---|---|
| `img-anchor` | `emphasis/ding` |
| `img-evidence` | `success/applepay` |
| `img-witness` | `cinematic/impact` |

---


**Outro (always fixed format):**
```json
{
  "id": "outro",
  "type": "outro",
  "voiceText": "Theo dõi kênh để xem bản tin mới mỗi ngày.",
  "templateData": {
    "template": "outro",
    "ctaTop": "Xem bản tin mới mỗi ngày",
    "channelName": "Công nghệ 24h",
    "source": "<DOMAIN>"
  }
}
```

### Step 5: Self-validate before writing

Check:
- Total voiceText word count **350–500** (minimum 350 để đạt 2 phút)
- **8–15 scenes** total (minimum 8)
- scenes[0].template ∈ {"hook-cinematic", "hook-stat", "hook-question"} && scenes[0].type === "hook"
- Last scene template === "outro"
- Has ≥1 `quote` scene AND ≥1 `verdict` scene
- Has ≥1 `split` OR ≥1 `magazine` scene
- list.items ≤ 3, headline.facts ≤ 3, timeline.events ≤ 3, verdict.points ≤ 3
- No field exceeds its max char limit
- NO `visual` field anywhere in the JSON
- **img-* templates** — chỉ check chất lượng, không check số lượng:
  - File mode (`source.url = ""`): MỌI img-* scene phải có `screenshotUrl` riêng
  - Không có 2 img-* scene dùng cùng `screenshotUrl` (ngoại trừ source.url)
  - img-* KHÔNG ở scene đầu (hook) hoặc scene cuối (outro)
  - Mỗi img-* scene phải có URL chụp ảnh hợp lệ (http/https)

If invalid, fix silently (up to 2 passes). Then write anyway — Zod will give precise errors.



### ⚠️ CRITICAL: Vietnamese TTS Phonetic Rules

The `voiceText` field is read aloud by LucyLab/ElevenLabs Vietnamese TTS. **Numbers and symbols are read literally** — if you write "5.5", TTS may say "năm rưỡi" (five and a half — WRONG for version numbers). **Always spell out numbers in Vietnamese phonetic form** in `voiceText`. The `templateData` fields (visual text on screen) can keep the original "5.5" / "82.7%" formatting.

**Mandatory rules for `voiceText`:**

| Number form | WRONG (TTS misreads) | RIGHT (spell out in Vietnamese) |
|---|---|---|
| Decimal version | `GPT 5.5` → "năm rưỡi" ❌ | `GPT năm chấm năm` ✅ |
| Decimal stat | `82.7%` | `tám mươi hai phẩy bảy phần trăm` |
| Version | `iPhone 17` | `iPhone mười bảy` (or `iPhone 17` works for whole numbers) |
| Version with point | `iOS 18.2` | `iOS mười tám chấm hai` |
| Tech spec | `200MP` | `hai trăm megapixel` |
| Battery | `5000mAh` | `năm nghìn miliampe giờ` |
| Tokens | `1M tokens` / `1000000 tokens` | `một triệu token` |
| Price VND | `21 triệu đồng` | `hai mươi mốt triệu đồng` |
| Price USD | `$5` | `năm đô la` (or `năm đô`) |
| Multiplier | `2x` | `gấp đôi` (more natural than "hai lần") |
| Year | `2026` | `hai nghìn không trăm hai mươi sáu` (or just `năm 2026` reads OK) |
| Percentage with decimal | `30%` | `ba mươi phần trăm` |
| Time | `60 giây` | `sáu mươi giây` |
| Frequency | `5G` | `năm gờ` (be careful — TTS often says "năm-gờ") |

**Notation choices:**
- For decimal point use `chấm` (more spoken/natural) or `phẩy` (formal). Both work; pick consistent.
- For comma separator, use `phẩy` (e.g. "1,000" → "một nghìn")
- For ratio "3:1" → say `ba trên một` or `ba so với một`

**English brand names and words — Keep them in original English:**
If an English word is common (e.g., Apple, Google, Microsoft, TikTok, YouTube), keep the original English spelling (`Apple`, `Google`). The TTS engine will pronounce them correctly.

**Khắc phục lỗi đọc tiếng Anh (QUAN TRỌNG):**
Nếu một từ viết tắt hoặc từ tiếng Anh khó đọc và bạn lo lắng TTS sẽ đọc sai (hoặc đọc thành tiếng Việt), hãy sử dụng cú pháp đặc biệt: `[TừChuẩn|PhiênÂm]`.
Hệ thống sẽ tự động gửi `PhiênÂm` cho TTS đọc, nhưng sẽ hiển thị `TừChuẩn` lên phụ đề màn hình.
- Ví dụ: `[OpenAI|ô pen ây ai]`
- Ví dụ: `[ChatGPT|chát giê pê tê]`
- Ví dụ: `[API|ây pi ai]`
- Ví dụ: `[iOS|ai ô ét]`
**Tuyệt đối KHÔNG viết phiên âm trần trụi (như "ô pen ây ai") vào thẳng câu văn, bắt buộc phải bọc trong cú pháp `[HiểnThị|PhiênÂm]`.**

**Intonation and Pacing (Nhấn nhá):**
The TTS engine sounds robotic if the sentence is too long. You MUST force pauses and intonation:
- Use commas `,` frequently to force a slight pause between clauses or items in a list.
- Use ellipses `...` for a longer, dramatic pause before a revelation or key fact.
- Use exclamation marks `!` at the end of strong statements to raise the pitch.
- Use question marks `?` for a rising intonation at the end of hooks or questions.
- Break long sentences into multiple shorter sentences.

**Symbols to AVOID in voiceText:**
- `→` `&` `%` `$` `#` `+` `=` (TTS may say literal name or skip)
- Emoji: NEVER (TTS pronounces or skips inconsistently)
- URLs: NEVER (TTS reads dot/slash literally)

**End each `voiceText` sentence with `.`, `!`, or `?`** for natural pause/intonation.

**Examples — full scene:**

WRONG (will sound bad):
```json
{ "voiceText": "GPT 5.5 đạt 82.7% trên Terminal-Bench, vượt GPT 5.4 (75.1%)." }
```
→ TTS reads: "GPT năm rưỡi đạt tám mươi hai chấm bảy phần trăm trên Terminal-Bench..."

RIGHT (natural):
```json
{ "voiceText": "GPT năm chấm năm đạt tám mươi hai phẩy bảy phần trăm trên Terminal Bench, vượt phiên bản năm chấm bốn ở mức bảy mươi lăm phẩy một." }
```

**Note**: `templateData` (text on screen) CAN use original formatting — the visual is separate from spoken:
```json
{
  "voiceText": "GPT năm chấm năm đạt tám mươi hai phẩy bảy phần trăm.",
  "templateData": {
    "template": "callout",
        "statement": "82.7%",
        "tag": "Terminal-Bench"
  }
}
```

**Hook (most important — gets first 3 seconds of viewer attention):**
- Must contain a claim, statistic, or curious question
- NEVER generic ("Hôm nay chúng ta sẽ nói về..." is wrong)
- ALWAYS include at least 1 effect: `flash-white-3f` or `particle-burst`

**Visual rules:**
- For image scenes: `background.src = "$source.image"` (literal — CLI substitutes)
- Vary `kenBurns` across scenes (don't use `zoom-in` for every scene)
- Vary text `animation` (don't use `slide-up` for every line)
- Each line ≤ 25 characters
- Each scene 1-3 lines

**Outro (always fixed format):**
```json
{
  "id": "outro",
  "type": "outro",
  "voiceText": "Theo dõi Công nghệ 24h để xem bản tin mới mỗi ngày.",
  "visual": {
    "background": { "type": "gradient", "preset": "outro-purple" },
    "text": {
      "position": "center",
      "style": "outro-card",
      "lines": [
        { "content": "Xem bản tin mới mỗi ngày", "emphasis": "primary", "animation": "fade-in" },
        { "content": "Công nghệ 24h",            "emphasis": "channel", "animation": "scale-pop" },
        { "content": "Nguồn: <DOMAIN>",          "emphasis": "muted",   "animation": "fade-in-late" }
      ]
    }
  }
}
```
Replace `<DOMAIN>` with the actual domain string. Note: outro line 1 is shortened to fit 25-char schema rule (full CTA "Theo dõi để xem bản tin mới mỗi ngày" is 36 chars).



### Step 6: Write script.json

Use the Write tool (not Bash) to write the validated JSON to `<outputDir>/script.json`.

### Step 7: Run the pipeline

Use Bash, **foreground** (not background), stream output:

```bash
npm run pipeline -- <outputDir>/script.json
```

If exit code != 0:
- Report the error message clearly
- Tell user the output dir path so they can inspect intermediate files

### Step 8: Report success

If successful, report to user with markdown links:

```markdown
✓ Video:  [video.mp4](output/<slug>-<timestamp>/video.mp4)
✓ Audio:  [voice.mp3](output/<slug>-<timestamp>/voice.mp3) — for CapCut
✓ Script: [script.txt](output/<slug>-<timestamp>/script.txt) — for CapCut auto-caption
Tổng thời lượng: XX.Xs
```

## Examples

### Example 1: URL with image (vnexpress)

User: `/create-news-video https://vnexpress.net/iphone-17-200mp`

Generated `script.json` (excerpt):
```json
{
  "version": "1.0",
  "metadata": {
    "title": "Apple ra mắt iPhone 17 với camera 200MP",
    "source": {
      "url": "https://vnexpress.net/iphone-17-200mp",
      "domain": "vnexpress.net",
      "image": "https://i1-vnexpress.vnecdn.net/iphone17.jpg"
    },
    "channel": "Công nghệ 24h"
  },
  "voice": { "provider": "lucylab", "voiceId": "${VIETNAMESE_VOICEID}", "speed": 1.0 },
  "scenes": [
    {
      "id": "hook", "type": "hook",
      "voiceText": "Apple vừa ra mắt iPhone 17 với camera hai trăm megapixel — con số chưa từng có trên bất kỳ chiếc iPhone nào.",
      "templateData": {
        "template": "hook-stat",
        "catIcon": "📷",
        "catLabel": "Ra mắt hôm nay",
        "ctxLabel": "Apple Event · 2026",
        "statValue": "200",
        "statSup": "MP",
        "statUnit": "📸 Độ phân giải camera",
        "headline": "Con số chưa từng có trong lịch sử iPhone",
        "sourceText": "vnexpress.net · hôm nay",
        "channelName": "Công nghệ 24h"
      }
    },
    {
      "id": "body-1", "type": "body",
      "voiceText": "Đây là lần đầu tiên Apple tích hợp cảm biến hai trăm megapixel vào dòng iPhone.",
      "templateData": {
        "template": "callout",
        "tag": "200MP",
        "statement": "Camera lớn nhất lịch sử iPhone"
      }
    },
    {
      "id": "body-2", "type": "body",
      "voiceText": "Bộ ba tính năng nổi bật của iPhone 17 gồm có quay phim bốn K sáu mươi khung hình, pin lớn hơn ba mươi phần trăm và chip A19 nhanh hơn.",
      "templateData": {
        "template": "list",
        "tag": "TOP 3 TÍNH NĂNG",
        "title": "Nâng cấp đáng giá nhất",
        "items": [
          "Quay 4K60fps — đỉnh nhất phân khúc",
          "Pin tăng 30% so với iPhone 16",
          "Chip A19 nhanh hơn thế hệ cũ"
        ],
        "source": "vnexpress.net"
      }
    },
    {
      "id": "outro", "type": "outro",
      "voiceText": "Theo dõi kênh để xem bản tin mới mỗi ngày.",
      "templateData": {
        "template": "outro",
        "ctaTop": "Xem bản tin mới mỗi ngày",
        "channelName": "Công nghệ 24h",
        "source": "vnexpress.net"
      }
    }
  ]
}
```

### Example 2: Breaking war news (no image, use new templates)

User: `/create-news-video https://vnexpress.net/chien-su-kharkiv`

Generated `script.json` (6 scenes using **new templates only**):
```json
{
  "version": "1.0",
  "metadata": {
    "title": "Nga mở mặt trận mới tại Kharkiv",
    "source": { "url": "https://vnexpress.net/chien-su-kharkiv", "domain": "vnexpress.net", "image": null },
    "channel": "Tin Chiến Sự 24h"
  },
  "voice": { "provider": "lucylab", "voiceId": "v2-lucy", "speed": 1.0 },
  "scenes": [
    {
      "id": "hook", "type": "hook",
      "voiceText": "Nga bất ngờ mở mặt trận mới tại Kharkiv, đẩy Ukraine vào thế nguy cấp.",
      "templateData": {
        "template": "hook-cinematic",
        "eyebrow": "Tin chiến sự hôm nay",
        "headline": "Nga tấn công\nKharkiv",
        "subhead": "Mặt trận mới bùng phát từ sáng sớm, Ukraine đang ứng phó khẩn cấp.",
        "badgeLabel": "BREAKING",
        "channelName": "Tin Chiến Sự 24h",
        "tickerText": "CẬP NHẬT LIÊN TỤC · Diễn biến Kharkiv đang thay đổi từng giờ · Theo dõi để cập nhật mới nhất ·"
      }
    },
    {
      "id": "body-1", "type": "body",
      "voiceText": "Nga đã vượt biên giới từ sáng sớm, tấn công nhiều làng ở phía bắc Kharkiv.",
      "templateData": {
        "template": "headline",
        "title": "Nga tấn công bất ngờ vùng Kharkiv",
        "facts": [
          { "label": "Thời điểm", "value": "12/05/2025 · 04:00 SA" },
          { "label": "Khu vực", "value": "Phía bắc Kharkiv" },
          { "label": "Quy mô", "value": "Nhiều tiểu đoàn bộ binh" }
        ],
        "ticker": "CẬP NHẬT LIÊN TỤC · vnexpress.net"
      }
    },
    {
      "id": "body-2", "type": "body",
      "voiceText": "Hàng nghìn người dân phải sơ tán. Ukraine điều quân dự bị tinh nhuệ để chặn đà tiến.",
      "templateData": {
        "template": "list",
        "tag": "DIỄN BIẾN CHÍNH",
        "title": "Phản ứng của hai phía",
        "items": [
          "Hàng nghìn dân sơ tán khẩn cấp",
          "Ukraine điều quân dự bị tinh nhuệ",
          "NATO họp khẩn về tình hình Kharkiv"
        ],
        "source": "vnexpress.net"
      }
    },
    {
      "id": "body-3", "type": "body",
      "voiceText": "Nga muốn buộc Ukraine phân tán lực lượng, làm suy yếu mặt trận Donbas đang căng thẳng.",
      "templateData": {
        "template": "quote",
        "quote": "Đây là chiến thuật nghi binh — Nga muốn kéo giãn phòng tuyến Ukraine đến mức vỡ.",
        "author": "Tướng Mark Milley",
        "role": "Cựu Tổng tham mưu trưởng Mỹ",
        "context": "Bình luận trên CNN · 12/05/2025"
      }
    },
    {
      "id": "body-4", "type": "body",
      "voiceText": "Đây không phải lần đầu Nga thử tấn công Kharkiv. Những lần trước đều bị đẩy lui.",
      "templateData": {
        "template": "timeline",
        "tag": "📅 Lịch sử Kharkiv",
        "title": "Các lần Nga tấn công vùng này",
        "events": [
          { "date": "T5/2022", "event": "Nga chiếm Kharkiv, bị đẩy lui sau 3 tháng" },
          { "date": "T9/2022", "event": "Ukraine phản công, giải phóng hầu hết tỉnh" },
          { "date": "T5/2025", "event": "Nga mở mặt trận mới từ biên giới phía bắc", "subtext": "Tình hình đang diễn ra" }
        ]
      }
    },
    {
      "id": "outro", "type": "outro",
      "voiceText": "Theo dõi kênh để cập nhật diễn biến chiến sự mới nhất.",
      "templateData": {
        "template": "outro",
        "ctaTop": "Cập nhật chiến sự mới nhất",
        "channelName": "Tin Chiến Sự 24h",
        "source": "vnexpress.net"
      }
    }
  ]
}
```


### Example 3: Tech content — GitHub Trending (Type F)

User: `top 5 github trending hôm nay`

**Nhận diện:** Topic chứa \"github\" → Type F, phải dùng tech templates.

Generated `script.json` (6 scenes, **dùng đúng tech templates**):
```json
{
  "version": "1.0",
  "metadata": {
    "title": "Top 5 GitHub Trending hôm nay",
    "source": { "url": "https://github.com/trending", "domain": "github.com", "image": null },
    "channel": "Thế Giới Mã Nguồn"
  },
  "voice": { "provider": "lucylab", "voiceId": "v2-lucy", "speed": 1.0 },
  "scenes": [
    {
      "id": "hook", "type": "hook",
      "voiceText": "Năm dự án mã nguồn mở này đang làm mưa làm gió trên GitHub hôm nay. Bạn có biết dự án nào đang dẫn đầu không?",
      "templateData": {
        "template": "hook-question",
        "tagIcon": "💻",
        "tagLabel": "GitHub Trending",
        "questionLabel": "Câu hỏi hôm nay",
        "questionText": "Dự án nào đang\nthống trị\nGitHub hôm nay?",
        "hintText": "Top 5 sẽ được tiết lộ ngay sau đây",
        "channelName": "Thế Giới Mã Nguồn"
      }
    },
    {
      "id": "body-1", "type": "body",
      "voiceText": "Dẫn đầu là Gemini CLI, giao diện dòng lệnh miễn phí cho Gemini hai điểm không từ Google, đã nhận được hơn mười hai nghìn sao chỉ trong vài ngày.",
      "templateData": {
        "template": "tech-repo",
        "repoOwner": "google-gemini",
        "repoName": "gemini-cli",
        "headline": "Terminal AI miễn phí từ Google",
        "desc": "Giao diện dòng lệnh mạnh mẽ cho Gemini 2.0, hỗ trợ cả code lẫn file",
        "stars": "12.4k",
        "forks": "831",
        "language": "TypeScript",
        "languageColor": "#3178c6",
        "screenshotUrl": "https://github.com/google-gemini/gemini-cli"
      }
    },
    {
      "id": "body-2", "type": "body",
      "voiceText": "Để hiểu sức mạnh của Gemini CLI, hãy xem so sánh tốc độ xử lý với các công cụ tương tự.",
      "templateData": {
        "template": "tech-benchmark",
        "tag": "HIỆU NĂNG",
        "headline": "Gemini CLI vs đối thủ",
        "metric": "Tốc độ phản hồi · ms thấp hơn = tốt hơn",
        "items": [
          { "label": "Gemini CLI", "value": 100, "displayValue": "320ms", "winner": true, "color": "green" },
          { "label": "Claude CLI", "value": 75, "displayValue": "428ms", "color": "indigo" },
          { "label": "GPT-4o CLI", "value": 60, "displayValue": "530ms", "color": "amber" }
        ]
      }
    },
    {
      "id": "body-3", "type": "body",
      "voiceText": "Cài đặt Gemini CLI chỉ cần một lệnh duy nhất. Sau đó xác thực tài khoản Google là có thể sử dụng ngay.",
      "templateData": {
        "template": "terminal",
        "tag": "CÀI ĐẶT",
        "headline": "Bắt đầu trong 30 giây",
        "lines": [
          { "type": "cmd", "text": "npm install -g @google/gemini-cli" },
          { "type": "out-success", "text": "✓ gemini-cli@2.0.1 installed" },
          { "type": "blank" },
          { "type": "cmd", "text": "gemini auth login" },
          { "type": "out-info", "text": "Opening browser for Google sign-in..." },
          { "type": "out-success", "text": "✓ Authenticated as user@gmail.com" }
        ],
        "callout": "Miễn phí 1000 requests/ngày với tài khoản Google thường"
      }
    },
    {
      "id": "body-4", "type": "body",
      "voiceText": "Sự xuất hiện của Gemini CLI cho thấy cuộc đua AI đang dịch chuyển sang terminal. Các nhà phát triển không còn cần rời khỏi cửa sổ lệnh để tận dụng sức mạnh của mô hình ngôn ngữ lớn.",
      "templateData": {
        "template": "narration",
        "tag": "PHÂN TÍCH",
        "text": "Cuộc đua AI đang dịch chuyển từ chatbot sang terminal. Nhà phát triển là đối tượng được tranh giành nhất.",
        "highlight": "Developer tool = mặt trận mới của các Big Tech",
        "source": "github.com/trending"
      }
    },
    {
      "id": "outro", "type": "outro",
      "voiceText": "Đừng quên theo dõi kênh để cập nhật trending mỗi ngày nhé.",
      "templateData": { "template": "outro", "ctaTop": "GitHub Trending mỗi ngày", "channelName": "Thế Giới Mã Nguồn", "source": "github.com" }
    }
  ]
}
```


## Sound Effects (SFX)


**You almost never need to set the `sfx` field.** The pipeline has a smart 3-tier selector that picks the right SFX for each scene automatically:

1. **If `scene.sfx` is set** → use exactly that (override).
2. **Else, scan `voiceText` for semantic keywords**:
   - `cảnh báo / rủi ro / nguy hiểm / warning` → `alert/`
   - `kỷ lục / vượt / xuất sắc / breakthrough / success` → `success/`
   - `thất bại / sai / lỗi / fail / wrong` → `fail/`
   - `ra mắt / công bố / lần đầu / launch / unveil` → `reveal/`
   - `đếm ngược / tích tắc / countdown` → `countdown/`
   - `hùng vĩ / hoành tráng / cinematic / epic` → `cinematic/`
   - `hồi hộp / chờ đợi / drumroll / suspense` → `drumroll/`
3. **Else, fall back to template default category**:
   - `hook` → `transition/` or `cinematic/`
   - `comparison` → `transition/` or `emphasis/`
         - `callout` → `alert/` or `drumroll/`
   - `outro` → `outro/` or `success/`

Within a category, the actual file is picked **deterministically** by hashing the scene id — same script gives same SFX (idempotent), but different scenes in the same video get different files (variety).

**This means:** in 95% of cases you should OMIT the `sfx` field entirely. Just write good Vietnamese voiceText with natural keywords (warning, breakthrough, launch, etc.) and the pipeline will pick the right sound.

### When to add explicit `sfx` override

Only when you want to FORCE a specific sound that the keyword matcher won't infer:
- Scene needs a particular signature sound (e.g., always a gong on important scenes)
- Disable SFX for a particular scene: `"sfx": { "name": "none" }`
- Use a specific file: `"sfx": { "name": "transition/whoosh-sfx", "volume": 0.4 }`

Example (rarely needed):
```json
{
  "id": "body-3",
  "voiceText": "...",
  "templateData": { ... },
  "sfx": { "name": "drumroll/snare-roll", "volume": 0.5, "startOffsetSec": 0.2 }
}
```

The pipeline auto-selects SFX for each template:

| Template | Default SFX |
|---|---|
| `hook` | `transition/whoosh-soft` |
| `list` | `transition/pop` |
| `headline` | `alert/notification` |
| `timeline` | `transition/swoosh` |
| `quote` | `emphasis/chime` |
| `verdict` | `success/applepay` |
| `comparison` | `transition/swoosh` |
| `callout` | `alert/notification` |
| `outro` | `outro/tada` |
| `tech-repo` | `success/achievement` |
| `tech-benchmark` | `emphasis/ding` |
| `tech-release` | `reveal/magic-fairy` |
| `tech-model` | `success/applepay` |
| `narration` | `transition/swoosh` |
| `steps` | `transition/pop` |
| `terminal` | `emphasis/tick` |
| `video-showcase-b2` | `cinematic/rise` |
| `spotlight` | `reveal/magic-fairy` |

**You usually do NOT need to add a `sfx` field** — defaults work for 95% of cases.

**ONLY add an explicit `sfx` override when content STRONGLY suggests a different mood:**

| Content cue (in voiceText) | Override |
|---|---|
| "cảnh báo", "rủi ro", "đáng lo", "nguy hiểm" | `{ "name": "alert/notification", "volume": 0.4 }` |
| "vượt", "kỷ lục", "xuất sắc", "tăng mạnh" (positive stat) | `{ "name": "emphasis/chime", "volume": 0.35 }` |
| Want to disable SFX for this scene | `{ "name": "none" }` |

Place `sfx` at the same level as `voiceText` and `templateData`:

```json
{
  "id": "body-3",
  "type": "body",
  "voiceText": "Cảnh báo: AI tự chủ có thể đặt ra rủi ro về an ninh mạng.",
  "templateData": { "template": "callout", ... },
  "sfx": { "name": "alert/notification", "volume": 0.4 }
}
```

Available SFX categories (any `<name>` subfolder in `assets/sfx/<category>/<name>.mp3`):
- `transition/` — whoosh, swoosh, swish, pop, punch, page-flip, slide, riser
- `emphasis/` — ding, tick, chime, ping, bong, pop, punch
- `alert/` — notification, alert, alarm, warning
- `success/` — applepay, achievement, win, xbox, steam, jet-set
- `fail/` — wrong-answer-buzzer, incorrect, error, dank-meme
- `outro/` — tada, win31, noooo
- `reveal/` — magic-fairy, anime-girl, hey-female-voice
- `drumroll/` — snare, drum-roll, boom
- `countdown/` — beep, timer
- `cinematic/` — rise, impact

Browse `assets/sfx/<category>/` to see exact filenames. Reference WITHOUT the `.mp3` extension. Example:
```json
{ "sfx": { "name": "success/xbox-360-achievement-sound", "volume": 0.4 } }
```

## Edge cases

| Situation | Action |
|---|---|
| URL paywall / JS-rendered → WebFetch returns no content | Tell user: "Không đọc được URL (có thể do paywall hoặc JS). Hãy lưu nội dung vào file .txt rồi gọi lại." Stop. |
| URL content < 200 words | Warn "Tin gốc ngắn, video có thể không đủ chất liệu", continue anyway |
| URL content > 2000 words | Summarize to key points, fit ~150-200 words script |
| File mode + file empty/missing | Error message, don't create output dir |
| Pipeline fails | Report error message + output dir path; user can re-try `npm run pipeline -- <path>` after fixing |
