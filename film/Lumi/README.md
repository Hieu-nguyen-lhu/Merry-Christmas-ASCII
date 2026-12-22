# Noel Lumi

Bốn phim ASCII dọc, 1080 × 1920, 60 FPS. Mỗi phim có nhạc và hiệu ứng riêng. Bản Xem-nhanh ghép ba đoạn để so sánh hình, dùng chung 14,6 giây nhạc từ bản đại sảnh.

| Cảnh | Lời chúc bắt đầu khoảng | Tổng thời lượng |
| --- | --- | --- |
| Đại sảnh cổ tích | 19,8 s | 34 s |
| Làng Giáng sinh | 20,35 s | 32 s |
| Đêm cực quang | 21,6 s | 40 s |
| Quả cầu tuyết | 24,9 s | 36 s |

Hàm timeline trong film.py chạy ở tốc độ 60% trong 8 giây đầu, tăng đều trong 4 giây sau. Từ giây 12, mốc cảnh chậm hơn thời gian phát 4 giây. effects.py quy đổi ngược các mốc này để canh tiếng và hình.

Trong display.py, từng ký tự được đặt riêng. Độ trễ, nhịp nảy và chuyển động lên xuống nằm trong Letters.paint. Các điểm ảnh trên nét chữ cũng là vị trí bắt đầu của hạt sáng lúc kết thúc.

## Dựng lại trong PowerShell

Giữ thư mục film/Lumi trong dự án. Dùng môi trường Python 3.11 của Noel Magic với OpenGL 3.3 và các phông chữ Windows tương tự. Các lệnh sau ghi đè tệp cùng tên thuộc bản Lumi.

    py -3.11 music.py
    py -3.11 effects.py
    py -3.11 film.py 1 2 3 4
    py -3.11 verify.py
    py -3.11 sample.py

Mã nguồn dùng trực tiếp là film.py, art.py, display.py, music.py, effects.py. Các tệp .inc, typography.py, score.py và revise.py là bản nháp trung gian.
