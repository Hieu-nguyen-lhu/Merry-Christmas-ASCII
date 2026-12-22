# Christmas Wonderland

Công viên Giáng sinh ASCII, 60 giây. Mỗi lần chạy, Python dựng hình, nhạc và hiệu ứng theo cùng một đồng hồ. Không cần tải video, nhạc hay ảnh gốc.

## Cài đặt

Đã thử với Windows, Python 3.11 64-bit và trình điều khiển đồ họa hỗ trợ OpenGL 3.3. Cửa sổ xem trực tiếp dùng Tkinter. Phông gốc là Script MT Bold và Consolas Bold. Bộ mã không kèm tệp phông. Khi thiếu phông, chữ có thể khác.

Giải nén, mở PowerShell trong thư mục có render.py và chạy hai lệnh sau.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

## Xem trực tiếp

~~~powershell
.\.venv\Scripts\python.exe play.py
.\.venv\Scripts\python.exe play.py --wide
~~~

Lệnh đầu mở bản dọc, lệnh sau mở bản ngang. Chờ vài giây để tổng hợp âm thanh trên Windows. Nhấn Esc để đóng. Chế độ xem trực tiếp có thể bỏ qua khung hình để theo kịp nhạc khi máy dựng chậm.

## Xuất video

~~~powershell
.\.venv\Scripts\python.exe render.py both
.\.venv\Scripts\python.exe verify.py
~~~

Thay **both** bằng **tall** hoặc **wide** để xuất một bản. Hai video hoàn chỉnh nằm trong thư mục renders, tên bắt đầu bằng Christmas-Wonderland. Các file silent.mp4 và Wonderland.wav là tệp trung gian. Lần xuất sau sẽ ghi đè tệp trùng tên. Nên để trống khoảng 1 GB khi xuất cả hai bản.

Chạy verify.py sau khi đã xuất đủ hai bản để kiểm tra số khung hình, nhịp phát và độ trễ của âm thanh so với bản phối. Ảnh đối chiếu và checks.json sẽ nằm trong renders.

## Chỉnh sửa

- park.py chứa bố cục, hình học và chuyển động. Hàm init đặt vị trí đồ vật cho từng tỷ lệ. Trong danh sách layers, mỗi dòng lần lượt là hàm vẽ, thời điểm bắt đầu hình thành, thời gian hình thành, thời điểm bật đèn và thời gian đèn lan sáng.
- wheel và carousel điều khiển vòng quay. travel tích phân đường cong tăng tốc để góc quay liên tục. BURSTS chứa thời điểm và vị trí pháo hoa cho cả hình và tiếng.
- screen.py chứa lưới ký tự và lời chúc. Nếu đổi chữ, kiểm tra lại độ rộng, chiều cao và phông chữ.
- music.py dựng nhạc và hiệu ứng âm thanh stereo 48 kHz. Nếu chỉ sửa nhạc, chạy music.py rồi render.py both --step mux để ghép lại với hình đã dựng.
- render.py xuất H.264, 60 fps cố định và AAC. Bản dọc giới hạn tốc độ mã hóa hình ở 16 Mbps với bộ đệm 24 Mb.
- proof.py tạo ảnh thử ở các mốc tùy chọn. Ví dụ chạy python proof.py 7 21 30 36 50 57 từ thư mục dự án.

