AX-07 • CẦU PLASMA
Cách 1. Phát full/00.png đến full/33.png một lần theo thời lượng ms trong animation.json. Ảnh 1680 × 608 px. Điểm neo chân (308,596). Nếu thu nhỏ, nhân kích thước và điểm neo theo cùng tỉ lệ.

Cách 2. Dùng các lớp riêng để thay đổi tốc độ và tầm bay. Vẽ robot trước, rồi từng ảnh trong layers từ trên xuống theo thứ tự liệt kê. x và y là độ lệch từ góc trái trên ảnh robot. w là chiều rộng, giữ tỉ lệ khi đổi kích thước. opacity từ 0 đến 1.
Các khung 01–13 là tụ lực, chưa sinh đạn. Khi bắt đầu khung 14 (1.070 giây), tạo duy nhất một quả cầu, tâm tại (752,272) theo góc trái trên của ảnh robot. Sau đó cập nhật vị trí của chính quả cầu này. Thay đổi hình trong qua_cau, lấy chỉ số (2 + thoi_gian_bay_ms // 40) % 4. Khi trúng đích, chuyển sang hiệu ứng nổ trong sang. Không phát ảnh full cùng các lớp rời.
