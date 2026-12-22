# Noel ASCII

Bốn bản dọc Full HD 1080 × 1920, 60 hình/giây, H.264 và AAC stereo. Chỉ có hình ký tự và nhạc không lời.

| Bản | Cảnh | Nhạc phối bằng mã | Thời lượng |
| --- | --- | --- | --- |
| 1 | Đại sảnh cổ tích | Deck the Halls | 30 giây |
| 2 | Làng Giáng sinh | Jingle Bells | 28 giây |
| 3 | Đêm cực quang | Silent Night | 36 giây |
| 4 | Quả cầu tuyết | We Wish You a Merry Christmas | 32 giây |

Mã nguồn chính nằm trong art.py, film.py, display.py và music.py. Font Script MT Bold làm khuôn chữ, dấu hỏi trên chữ “ẻ” được ghép riêng. Shader thay nét và màu bằng lưới ký tự. Nhạc được tổng hợp cục bộ bằng sóng hài.

## Dựng lại

Dùng Windows, Python 3.11, NumPy, Pillow, OpenCV, ModernGL, imageio-ffmpeg và font Consolas Bold, Script MT Bold, Times New Roman Bold Italic. Chạy trong thư mục film/Noel. Các lệnh ghi đè bản xuất cùng tên.

    py -3.11 music.py
    py -3.11 film.py 1 2 3 4
    py -3.11 verify.py

verify.py giải mã từng video, kiểm tra số khung hình, âm thanh, kích thước và tạo preview.jpg. Dùng một số sau film.py để chỉ dựng lại cảnh tương ứng.
