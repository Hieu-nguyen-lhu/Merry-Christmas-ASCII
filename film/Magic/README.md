# Noel Magic

Các video dọc 1080 × 1920, 60 FPS với nhạc không lời và hiệu ứng âm thanh. Tất cả các thời điểm bên dưới tính bằng giây.

| Cảnh | Đoạn chuyển động nên xem |
| --- | --- |
| Đại sảnh | Rèm mở ngay đầu phim. Đèn chùm hạ xuống, cành thông bung ra từ 5,62. Quà rơi và nảy trên thảm từ 11,64. |
| Ngôi làng | Bay qua tuyết, nhà và mái lắp ráp từ 2,27. Đồng hồ chạm 12 giờ lúc 13,8. Xe tuần lộc và pháo hoa nối tiếp. |
| Cực quang | Sao băng ở đầu phim, gợn nước và hạt sáng từ 4,51. Tuyết rơi khỏi cây. |
| Quả cầu | Vòng tuyết đầu phim, camera lùi từ 12,1. Kính ghép quanh cảnh từ 17,4. Quả cầu rung ở giây 21. |

## Dựng lại
Giữ các tệp trong film/Magic. Dùng Python 3.11 với OpenGL 3.3, NumPy, SciPy, Pillow, OpenCV, ModernGL, imageio-ffmpeg, font Consolas Bold, Script MT Bold và Times New Roman Bold Italic.

    py -3.11 music.py
    py -3.11 effects.py
    py -3.11 film.py 1 2 3 4
    py -3.11 verify.py
    py -3.11 highlight.py

Lệnh xuất ghi đè các video Magic cùng tên. film.py chứa trình tự chuyển động, art.py chứa hình học, display.py kết xuất lưới ký tự. Các tệp build.py, polish.py và .inc là bản trung gian. Sửa trực tiếp film.py khi chỉnh phim.
