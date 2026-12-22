AX-07 • BÃO KIẾM
Dùng full/00.png đến full/17.png theo thứ tự, mỗi ảnh 1680 × 608 px. Đặt góc trên trái tại (x - 308, y_chân - 596). Khi đổi kích thước, nhân cả điểm neo theo cùng tỉ lệ. Thời lượng từng khung tính bằng mili giây trong frame_ms của animation.json.
Nếu muốn tự điều khiển sóng, chỉ dùng robot (768 × 608) và song (544 × 600). Trong animation.json, robot và song là số thứ tự ảnh trong mỗi thư mục, -1 nghĩa là không vẽ sóng. Vẽ sóng lên trên robot tại vị trí lệch (x[i], 4) so với góc trên trái ảnh robot. Không cần vẽ thêm ảnh full khi dùng cách này.
