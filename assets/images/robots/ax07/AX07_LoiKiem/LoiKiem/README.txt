AX-07 • LÔI KIẾM
Phát 22 ảnh full/00.png đến full/21.png một lần theo frame_ms trong animation.json. Mỗi ảnh 1680 × 608 px. Đặt góc trái trên tại (x nhân vật - 308, y chân - 596). Nếu thu nhỏ, nhân cả điểm neo theo cùng tỉ lệ.
Cách ghép theo lớp
robot[i] là chỉ số ảnh robot ở khung i. set[i] gồm ba chỉ số ảnh hiệu ứng, -1 nghĩa là ẩn. Dùng ảnh trong thư mục set. Tâm ba vòng sáng có tọa độ ngang 660, 1040, 1420 so với cạnh trái ảnh robot. Trừ 220 px cho mỗi tọa độ để lấy góc trái của từng ảnh sét, giữ cùng y với góc trên ảnh robot. Không vẽ thêm full khi dùng các lớp riêng.
Có thể đổi mảng x để tùy chỉnh khoảng cách. Hai khung 3 và 4 trong thư mục set là lúc cột sét sáng mạnh nhất.
