# Đại Chiến Robot – Bảo Vệ Trái Đất

Game 2D bằng **Python + Pygame**, điều khiển bằng bàn phím hoặc **toàn thân qua camera (Full-body Pose Tracking)**.

## 1. Cài đặt (VS Code)

```powershell
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py                     # hoặc bấm F5 trong VS Code
```

Chọn interpreter `.venv`: `Ctrl+Shift+P` → **Python: Select Interpreter**.

### Điều khiển bằng cử chỉ tay (camera)
Cần **Python 3.9 – 3.12**:
```powershell
pip install -r requirements-tracking.txt
python main.py                     # camera tự bật ngay khi mở game
```
Lưu ý: phải đúng `mediapipe==0.10.21` (bản 0.10.30 trở lên không dùng được).
Khung camera (có vẽ khung xương bàn tay) hiện ở mọi màn hình; phím **C** đổi cỡ khung (nhỏ / lớn / ẩn).
Muốn tắt camera: **Cài đặt → Điều khiển bằng camera → TẮT**. Bàn phím vẫn dùng song song được.
Không có camera / chưa cài thư viện: game vẫn chạy bằng bàn phím, khung camera sẽ báo lý do.

## 2. Điều khiển

Khi mở game, phần cốt truyện mở đầu sẽ xuất hiện trước menu chính. Sau khi chọn màn (hoặc chọn màn tiếp), một đoạn dẫn truyện riêng sẽ xuất hiện trước khi bắt đầu màn đó. Nhấn **Space / Enter** hoặc nhấp chuột để xem tiếp; nhấn **Esc** hoặc chọn **BỎ QUA** để bỏ qua và vào menu hoặc màn chơi tương ứng.

| Bàn phím | Cử chỉ tay (camera) |
|---|---|
| A / D hoặc ← / → để đi trái / phải | Duỗi trỏ và giữa để đi trái, chỉ duỗi trỏ để đi phải |
| J hoặc Space để tấn công | Giơ ngón cái, có thể kết hợp với di chuyển |
| W hoặc ↑ để nhảy, kết hợp J để tấn công | Giơ cả hai ngón cái để vừa nhảy vừa đánh |
| K / L dùng kỹ năng theo ô của nhân vật | Khép hoặc nắm một tay để bật khiên nếu nhân vật có khiên |
| U dùng chiêu 1 | Giơ hai ngón cái, hai ngón trỏ hướng vào nhau |
| I dùng chiêu 2 | Giơ hai ngón cái, trỏ và giữa tạo hai chữ V đối diện |
| O dùng chiêu 3 | Khum hai tay thành vòng tròn |
| H dùng bình hồi máu | Chụm ngón cái với ngón trỏ trên mỗi tay |
| T đổi dạng đấm → súng → kiếm | Ghép hai tay thành tam giác |
| Esc tạm dừng, C thay đổi khung camera | Trỏ vào nút và chụm cái với trỏ để bấm trong menu |

Giữ U, I, O hoặc cử chỉ tương ứng để lặp chiêu khi hoạt ảnh kết thúc. AX-07 dạng kiếm dùng cả ba chiêu, dạng đấm và súng dùng chiêu 1.

Ngưỡng nhận diện cử chỉ chỉnh ở đầu file `tracking/hand_gestures.py`.

## 3. Muốn sửa gì thì vào đâu?

| Việc cần làm | File |
|---|---|
| Đổi kích thước cửa sổ, FPS, trọng lực | `config.py` |
| Thêm/sửa **vũ khí**, giá, sát thương | `data/weapons.json` |
| Thêm/sửa **bình hồi máu** | `data/items.json` |
| Thêm/sửa **nhân vật** (máu, tốc độ, kỹ năng, giá) | `data/characters.json` (+ `characters/`) |
| Thêm **kỹ năng** mới | `characters/skills/` rồi đăng ký trong `__init__.py` |
| Chỉnh **kẻ địch** | `data/enemies.json`, `entities/enemy.py`, `entities/boss.py` |
| Chỉnh **5 màn chơi** (đợt địch, thưởng) | `data/levels.json` |
| Đổi **hình nền / parallax** từng màn | `levels/level_01.py` … `level_05.py` |
| Giao diện **trang chủ** | `scenes/main_menu.py` |
| **Shop** / **Kho đồ** | `scenes/shop_scene.py`, `scenes/inventory_scene.py` |
| Luật chơi khi đang đánh (va chạm, thắng/thua) | `scenes/gameplay_scene.py` |
| Cách robot đánh, nhảy, nhận sát thương | `entities/robot.py` |
| Hiệu ứng pixel khi robot/quái nhận sát thương | `entities/pixel_frost_effect.py`, `scenes/gameplay_scene.py` |
| Cách **vẽ robot** | `entities/robot_renderer.py` |
| Thanh máu, HUD | `ui/hud.py` |
| **Cử chỉ tay**: nhận diện / camera / ánh xạ hành động | `tracking/hand_gestures.py`, `hand_controller.py`, `input_sources.py` |
| Lưu game | `core/save_manager.py` (file lưu: `data/saves/save.json`) |

## 4. Thêm tài nguyên (không bắt buộc)

- Ảnh nền menu: đặt `assets/images/ui/menu_bg.png` (tự dùng thay nền mặc định).
- Ảnh nền chọn màn và cài đặt: `assets/images/ui/Chon_Man_Choi.png` và `assets/images/ui/Cai_Dat.png`.
- Hình nền màn 1 dùng các lớp PNG trong `assets/images/backgrounds/Lv1/`; camera cuộn theo nhân vật và mỗi lớp parallax có tốc độ riêng.
- Quái vật màn 1 dùng GIF động `assets/images/enemies/Lv1/Quai_Vat.gif`.
- AX-07 dùng ảnh chạy/nhảy Gatling, hoạt ảnh chạy bắn, loạt 6 viên đạn và tiếng chạy `assets/audio/sfx/Robot_Run.wav`.
- Font riêng: `assets/fonts/main.ttf`.
- Nhạc nền: `assets/audio/music/Nhac_Nen.mp3`; hiệu ứng hỗ trợ `.mp3` và `.wav` (Gatling: `assets/audio/sfx/gatling_6_vien.mp3`).
- Ảnh tham khảo giao diện: `docs/main_menu_reference.png`.

## 5. Kiểm thử

```powershell
python -m unittest discover tests -v
```
Bộ test chạy không cần màn hình: mở mọi scene, thử mua đồ, tự chơi hết 5 màn và kiểm tra logic pose tracking.

## 6. Git

```powershell
git init
git add .
git commit -m "Khởi tạo dự án Đại Chiến Robot"
```
Mỗi tính năng một nhánh: `feature/shop`, `fix/hud-bug`…
