THIÊN LONG TRẢM • AX-07
Dùng full/00.png đến full/38.png để phát một lần toàn bộ chiêu, theo thời lượng ms trong animation.json. Mỗi khung 1680 × 608, điểm neo chân (308,596).
Để rồng tự di chuyển trong Pygame, dùng riêng rong/00.png đến rong/19.png, kích thước 1024 × 512. Tạo một con rồng khi tới khung 06 của chiêu. Cập nhật tọa độ ngang theo tốc độ game. Dùng chỉ số (thoi_gian_bay_ms // 40) % 20. Giữ tâm ảnh ở cùng độ cao vì thân rồng đã tự uốn. Không cắt lề trong suốt riêng từng khung.
Nếu ghép lớp theo JSON, vẽ robot theo chỉ số robot rồi vẽ các ảnh trong layers theo thứ tự. x, y tính từ góc trái trên khung robot. w, h là kích thước hiển thị, alpha là độ hiện từ 0 đến 1. Không dùng đồng thời với full.
