ROBOT GATLING • PYGAME
Dùng 8 PNG trong frames theo thứ tự fire_00 đến fire_07 hoặc cắt gatling_doc.png từ trên xuống. Mỗi ô 768 × 608 px, 50 ms. Dừng bắn thì hiển thị fire_00.
Gốc tọa độ ở góc trên bên trái. Điểm neo chân (308, 596). Giữ nguyên khoảng trống trong ảnh để nhân vật không bị lệch khi có chớp sáng.
Ví dụ sau khi đã tạo cửa sổ Pygame, đặt thư mục Robot_Gatling cạnh file game.

from pathlib import Path
import pygame

folder = Path(__file__).resolve().parent / "Robot_Gatling" / "frames"
frames = [pygame.image.load(str(p)).convert_alpha() for p in sorted(folder.glob("fire_*.png"))]

def draw_robot(screen, x, ground_y, shooting, elapsed_ms):
    i = int(elapsed_ms // 50) % 8 if shooting else 0
    screen.blit(frames[i], (x - 308, ground_y - 596))

elapsed_ms là thời gian tính bằng mili giây từ lúc bắt đầu bắn. Khi đổi kích thước, nhân cả hai tọa độ điểm neo theo cùng tỉ lệ.
