# Cấu trúc dự án

```
dai_chien_robot/
├── main.py                  điểm khởi động
├── config.py                hằng số toàn game
├── core/                    khung xương: vòng lặp, scene, lưu game, dữ liệu, âm thanh
├── scenes/                  mỗi màn hình = 1 file (menu, chọn màn, shop, kho đồ, cài đặt, hướng dẫn, đang chơi)
├── tracking/                TOÀN BỘ phần pose tracking (camera, nhận diện, làm mượt, ánh xạ, luồng nền)
│   └── input_sources.py     gom bàn phím + camera về một dạng ControlState
├── entities/                robot người chơi, kẻ địch, trùm, đạn, bộ vẽ robot
├── characters/              5 nhân vật + skills/ (mỗi kỹ năng 1 file)
├── items/                   weapons/ (kiếm, súng), consumables/ (hồi máu)
├── levels/                  5 màn (level_01..05) + level_manager
├── ui/                      nút, HUD, font, hàm vẽ dùng chung, nền menu
├── data/                    DỮ LIỆU JSON: vũ khí, vật phẩm, nhân vật, kẻ địch, màn chơi, saves/
├── assets/                  hình ảnh, âm thanh, font
├── tools/pose_demo.py       thử pose tracking riêng
├── tests/                   test tự động
└── docs/                    ghi chú thiết kế, ảnh tham khảo
```

## Luồng dữ liệu

```
Camera/Bàn phím ─► tracking/input_sources ─► ControlState ─► entities/Robot ─► scenes/GameplayScene
                                                                    ▲
data/*.json ─► core/Database ──────────────────────────────────────┘
core/SaveManager  ◄── Shop / Kho đồ / kết thúc màn
```

## Quy tắc
1. Chỉ số, giá, đợt địch → sửa JSON trong `data/`, không sửa code.
2. Mọi thứ liên quan camera chỉ nằm trong `tracking/`; game chỉ nhận `ControlState`.
3. Mỗi nhân vật / kỹ năng / màn chơi một file riêng.
4. File quá 300–400 dòng thì tách ra.
