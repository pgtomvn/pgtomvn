# 🎮 Hướng dẫn tùy biến Pixel RPG Profile (theme Đồng cỏ xanh)

## 0. Cấu trúc

```
README.md                         ← trang profile (sửa trực tiếp chữ, badge, quest, link)
profile.json                      ← DỮ LIỆU NHÂN VẬT + BẢNG MÀU → sinh toàn bộ SVG
tools/build_assets.py             ← bộ vẽ pixel: font 5x7, sprite, khung, animation
tools/boss_battle.py              ← mini-game Boss Raid
game/boss.json                    ← máu boss, nhật ký trận, bảng xếp hạng
assets/*.svg, assets/headers/     ← ẢNH ĐƯỢC SINH RA – đừng sửa tay
assets/avatar.png                 ← avatar mèo pixel 512×512 để đặt làm ảnh đại diện GitHub
.github/workflows/snake.yml       ← rắn ăn commit (mỗi ngày)
.github/workflows/update-exp.yml  ← cập nhật thanh EXP + vẽ lại SVG (mỗi ngày)
.github/workflows/boss-battle.yml ← xử lý lượt đánh boss khi có issue mới
```

Bảng màu lấy từ theme **Meadow / Đồng cỏ xanh** của StudioUS: trời `#2f6fbd → #b6e0f5`, núi `#a9dcc6 / #58b274`, đồi `#b9ea6a / #7fcb4e`, thông `#3d9058`, đường đất `#e0b05a`, panel giấy `#f6e7c1` viền mực `#3a2414`, nhấn đỏ `#d9482b`, vàng `#f6d365`.

## 1. Banner có gì

- Chu kỳ 40 giây: **ngày → hoàng hôn → đêm sao → bình minh**. Mặt trời lặn sau núi, trăng khuyết mọc, sao lấp lánh, đom đóm bay.
- Mây trôi 2 lớp (parallax), đàn chim bay, bướm vỗ cánh, cánh hoa bay theo gió, cỏ lay, thỏ nhảy qua đồng cỏ.
- Mèo pixel ngồi đọc sách: thở nhẹ, chớp mắt, lật trang. Bong bóng suy nghĩ đổi lần lượt `? → 💡 → </> → λ → !`.
- Chữ tiêu đề lượn sóng từng chữ, hộp thoại gõ chữ, nút PRESS START tự “bấm”.

## 2. Đổi thông tin nhân vật

Sửa `profile.json`, rồi chạy:

```powershell
python tools/build_assets.py
```

| Trường | Ý nghĩa |
|---|---|
| `display_name`, `class`, `level`, `location`, `status` | Chữ trên banner và bảng trạng thái |
| `bars` | HP/MP/EXP. `EXP` tự lấy số contribution 12 tháng qua mỗi ngày; `max: "auto"` làm tròn lên bội 500 |
| `stats` | STR/INT/DEX/CHA, thang 0–20; `color` là tên một màu trong `palette` |
| `banner_dialog` (≤ 37 ký tự/dòng), `bio_dialog` (≤ 39 ký tự/dòng) | Lời thoại gõ chữ |

Font pixel chỉ có **CHỮ HOA không dấu**, số và `. , ! ? : ; - _ + = / | ' " * & % # @ < > [ ] ( ) ~` cùng `► ◄ ▼ ♥ ★ ◆ ·`. Ký tự khác hiện thành `?`; muốn thêm thì thêm một mẫu 5×7 vào `FONT` trong `tools/build_assets.py`.

Phần chữ thường trong README (bio văn bản, Skill Mastery, Quest Log, link) sửa thẳng trong `README.md`. Quest `🔒 ??? Research Quest` là chỗ giữ: chép một khối `<tr>` của quest khác để thay. Trong khối `SKILL MASTERY`, mỗi ô `█` = 10%; giữ nguyên độ dài dòng để khung thẳng.

## 3. Đổi bảng màu

Mọi màu nằm trong `profile.json → palette`; chạy lại `python tools/build_assets.py` sau khi sửa. Trong README, các màu nằm trong URL badge và thẻ thống kê (`bg_color=f6e7c1`, `title_color=c2401f`, `1f4f3a`…). Màu rắn nằm trong `.github/workflows/snake.yml` (`color_snake`, `color_dots` – 5 màu từ ô trống tới ô nhiều commit nhất).

## 4. Avatar mèo pixel

- Sprite mèo là lưới 32×32 ký tự `CAT_HEAD` trong `tools/build_assets.py` (mỗi ký tự là một pixel, `.` là trong suốt). Bảng màu nằm ở `cat_colors()`. Thân và quyển sách trên banner là `CAT_BODY`.
- `assets/avatar.png` (512×512) dùng làm ảnh đại diện: GitHub → **Settings → Public profile → Profile picture → Upload a photo**. API của GitHub không cho đổi avatar, nên bước này bạn tự làm.
- Muốn vẽ lại bằng công cụ: [Piskel](https://www.piskelapp.com), [Lospec Pixel Editor](https://lospec.com/pixel-editor), [LibreSprite](https://libresprite.github.io). Vẽ ở 32×32 rồi chép từng hàng thành chuỗi ký tự.

## 5. Mini-game Boss Raid

Người xem bấm **SLASH / FIREBALL / DEBUG** → GitHub mở trang tạo issue có sẵn tiêu đề `boss|attack|slash` → họ bấm *Submit* → workflow `boss-battle.yml` tính sát thương (có chí mạng, đánh hụt), cập nhật máu boss, nhật ký 6 lượt gần nhất, top 5 người chơi và Hall of Fame trong README, rồi trả lời và đóng issue. Hạ boss thì boss mới xuất hiện, cấp cao hơn, máu nhiều hơn.

Chỉnh luật chơi trong `tools/boss_battle.py`: `MOVES`, `BOSSES`, `max_hp()`. Reset trận: xóa `game/boss.json` rồi chạy `python tools/boss_battle.py --render`.

Mỗi lượt là một commit vào repo. Nếu bị spam, tắt workflow trong tab Actions. Khi nhiều người đánh cùng lúc, GitHub chỉ giữ một lượt chờ; các lượt chờ cũ hơn có thể bị hủy (issue vẫn còn mở).

## 6. Thẻ thống kê

- `github-readme-stats.vercel.app` là máy chủ công cộng, đôi khi bị giới hạn lượt gọi và hiện lỗi. Ổn định nhất là tự triển khai bản riêng miễn phí trên Vercel theo [anuraghazra/github-readme-stats](https://github.com/anuraghazra/github-readme-stats), rồi thay tên miền trong README.
- EXP chỉ đếm contribution **công khai** vì workflow dùng `GITHUB_TOKEN`. Muốn tính cả repo riêng tư: tạo Personal Access Token (quyền `read:user`), lưu thành secret `EXP_TOKEN`, đổi `GH_TOKEN: ${{ github.token }}` thành `GH_TOKEN: ${{ secrets.EXP_TOKEN }}` trong `update-exp.yml`, và bật “Include private contributions” trong cài đặt profile.

## 7. Ghi chú kỹ thuật

- GitHub không chạy JavaScript trong README; mọi chuyển động là **CSS animation bên trong SVG** (chạy được vì GitHub hiển thị SVG qua thẻ `<img>`).
- Chữ trong SVG được vẽ bằng path pixel nên không phụ thuộc font của máy người xem.
- Người dùng bật “giảm chuyển động” (prefers-reduced-motion) sẽ thấy bản tĩnh, chữ hiện đầy đủ.
