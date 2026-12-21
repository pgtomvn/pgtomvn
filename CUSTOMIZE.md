# 🎮 Hướng dẫn tùy biến Pixel RPG Profile (theme Đồng cỏ xanh)

## 0. Cấu trúc

```
README.md                         ← trang profile (sửa trực tiếp link, thứ tự các mục)
profile.json                      ← DỮ LIỆU NHÂN VẬT, QUEST, SKILL TREE, BẢNG MÀU → sinh toàn bộ SVG
tools/build_assets.py             ← bộ vẽ pixel: font 5x7, sprite, khung, animation
data/github-stats.json            ← số liệu GitHub (workflow tự cập nhật mỗi ngày)
assets/*.svg, assets/headers/, assets/quests/  ← ẢNH ĐƯỢC SINH RA – đừng sửa tay
assets/avatar.png                 ← avatar mèo pixel 512×512 để đặt làm ảnh đại diện GitHub
.github/workflows/update-exp.yml  ← “Update stats”: lấy số liệu + vẽ lại mọi SVG (07:30 giờ VN)
```

**Repo phải để public**: GitHub chỉ hiện README lên trang cá nhân khi repo trùng tên username là public.

## 1. Lệnh

```powershell
python tools/build_assets.py
```

Vẽ lại mọi SVG từ `profile.json` và `data/github-stats.json`. Muốn lấy số liệu mới ngay trên máy (cần đã đăng nhập `gh`):

```powershell
$env:GH_TOKEN = (gh auth token); python tools/build_assets.py --fetch
```

Hoặc vào tab **Actions → Update stats → Run workflow**.

## 2. Các phần trong `profile.json`

| Trường | Ý nghĩa |
|---|---|
| `display_name`, `class`, `level`, `location` | Chữ trên banner và bảng trạng thái |
| `bars` | HP/MP/EXP. `EXP` = số contribution 12 tháng qua, tự cập nhật; `max: "auto"` làm tròn lên bội 500 |
| `stats` | STR/INT/DEX/CHA, thang 0–20; `color` là tên một màu trong `palette` |
| `banner_dialog` (≤ 37 ký tự/dòng), `bio_dialog` (≤ 48 ký tự/dòng; khung tự cao theo số dòng) | Lời thoại gõ chữ |
| `interests` | Skill tree: `ai` nối tới các nhánh `ai_children` (CV, NLP, & MORE), và `hci` nối với AI bằng dấu &. `icon` là `brain`, `eye`, `bubble`, `hand` hoặc `bulb`; `tagline` có thể là một dòng hoặc danh sách nhiều dòng |
| `inventory` | Ba túi đồ (WEAPONS / ARMOR / POTIONS). Mỗi món: `name`, `abbr` (≤ 3 ký tự hiện trong ô), `bg` (màu ô), `fg` (màu chữ). `icon` của túi là `sword`, `shield` hoặc `potion` |
| `quests` | Thẻ Quest Log. Mỗi quest có `slug` (tên file SVG), `tag`, `tag_color` (tùy chọn, tên màu trong `palette`), `title`, `desc` (2 dòng, ≤ 47 ký tự), `loot`, `difficulty` (1–5, hoặc `null` để hiện `?????`), `status` (`COMPLETED` / `IN PROGRESS`), `url` (hoặc `null` → nút “LOCKED · SOON”), `icon` (`film`, `book`, `chest`), `mystery: true` để làm thẻ bí ẩn |

Thêm quest mới: thêm một mục vào `quests`, chạy lệnh vẽ, rồi trong README thêm một dòng `<a href="..."><img src="assets/quests/<slug>.svg" width="100%"></a>`. Khi DataMate công khai: đổi `title`, `desc`, `loot`, `difficulty`, `url`, bỏ `mystery`, rồi bọc ảnh trong README bằng thẻ `<a>`.

Font pixel chỉ có **CHỮ HOA không dấu**, số và `. , ! ? : ; - _ + = / | ' " * & % # @ < > [ ] ( ) ~` cùng `► ◄ ▼ ♥ ★ ◆ ·`. Ký tự khác hiện thành `?`.

## 3. World Map & Battle Stats

- **World Map**: lịch contribution 1 năm vẽ thành ô đồng cỏ (đất → mầm → hoa → bụi hoa → cây). Một chú sâu pixel bò qua từng cột ăn hoa, sau vài giây hoa mọc lại.
- **Battle Stats**: sao, commit, PR, issue, số repo public, số repo đã đóng góp, thanh “Spell Affinity” (tỉ lệ ngôn ngữ của các repo public, không tính repo profile này), contribution 1 năm, chuỗi ngày hiện tại và dài nhất.
- Workflow dùng `GITHUB_TOKEN`, nên số liệu chỉ tính phần **công khai**. Muốn tính cả contribution riêng tư: tạo Personal Access Token (quyền `read:user`), lưu thành secret `STATS_TOKEN`, đổi `GH_TOKEN: ${{ github.token }}` thành `GH_TOKEN: ${{ secrets.STATS_TOKEN }}` trong workflow, và bật “Include private contributions” trong cài đặt profile.

## 4. Đổi bảng màu

Mọi màu nằm trong `profile.json → palette`; chạy lại lệnh vẽ sau khi sửa. Màu badge trong README nằm trong URL (`1f4f3a`, `d9482b`…). Màu ô bản đồ nằm ở `TILE_BG` trong `tools/build_assets.py`.

## 5. Avatar mèo pixel

- Sprite mèo là lưới 32×32 ký tự `CAT_HEAD` trong `tools/build_assets.py` (mỗi ký tự một pixel, `.` là trong suốt), màu ở `cat_colors()`. Thân và quyển sách trên banner là `CAT_BODY`.
- `assets/avatar.png` dùng làm ảnh đại diện: GitHub → **Settings → Public profile → Profile picture → Upload a photo**.
- Công cụ vẽ pixel miễn phí: [Piskel](https://www.piskelapp.com), [Lospec Pixel Editor](https://lospec.com/pixel-editor), [LibreSprite](https://libresprite.github.io).

## 6. Ghi chú kỹ thuật

- GitHub không chạy JavaScript trong README; mọi chuyển động là **CSS animation bên trong SVG**.
- Chữ trong SVG được vẽ bằng path pixel nên không phụ thuộc font của máy người xem.
- Người dùng bật “giảm chuyển động” (prefers-reduced-motion) sẽ thấy bản tĩnh, chữ hiện đầy đủ.
