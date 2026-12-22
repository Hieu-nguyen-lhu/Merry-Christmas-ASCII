# Christmas Wonderland · Đêm lên đèn

Công viên ASCII mở đầu dưới ánh trăng. Bông tuyết rơi xuống đường ray, hai đèn cổng chớp lần lượt rồi sáng ổn định. Các gian hàng, dây đèn thông, đu quay ngựa gỗ và bánh xe lớn lần lượt có điện. Camera cố định suốt 60 giây.

## Xem thử

Đã thử với Windows, Python 3.11 64-bit, Tkinter và OpenGL 3.3. Phông gốc là Script MT Bold và Consolas Bold. Không kèm tệp phông. Nếu máy dùng phông thay thế, lời chúc và nét chữ có thể khác đôi chút.

Giải nén, mở PowerShell trong thư mục chứa render.py rồi chạy các lệnh sau.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe play.py
~~~

Thêm --wide sau play.py để xem bản ngang. Nhấn Esc để đóng. Cửa sổ xem thử sử dụng thời gian thực, nên có thể bỏ qua khung hình nếu máy dựng chậm. Âm thanh xem trước dùng winsound trên Windows.

## Xuất video

~~~powershell
.\.venv\Scripts\python.exe render.py both
.\.venv\Scripts\python.exe verify.py
~~~

Thay both bằng tall hoặc wide để xuất một bản. Mỗi video hoàn chỉnh có tên bắt đầu bằng Wonderland-Lights trong thư mục renders, dùng H.264, 60 fps cố định và AAC stereo 48 kHz. Bản dọc dùng giới hạn tốc độ mã hóa 16 Mbps và bộ đệm 24 Mb. Tệp silent.mp4 và Wonderland.wav dùng cho bước ghép tiếng. Lệnh xuất ghi đè các tệp trùng tên, nên giữ riêng bản bạn muốn lưu. Nên để trống ít nhất 1 GB cho cả hai bản.

Sau khi xuất cả hai, chạy verify.py để kiểm tra 3.600 khung hình, độ trễ AAC, nhịp chớp của đèn cổng và tạo ảnh đối chiếu. Nếu chỉ thay nhạc, chạy music.py rồi render.py both --step mux để dùng lại hình đã dựng.

## Chỉnh sửa

- park.py dựng toàn cảnh. Hàm circuits chia các vùng đèn, ignition tạo hai xung sáng yếu rồi giữ sáng. Các mốc IMPACT, LAMPS, STORES, CROWN và HUB cũng được dùng trong music.py.
- wheel và carousel dùng travel để tăng tốc êm. Vòng ngựa bắt đầu chuyển động ở giây 26,1 và bánh xe ở giây 33. Nếu sửa thời gian bật đèn, hãy kiểm tra lại lúc hai vòng quay khởi động.
- screen.py dựng lưới ASCII và chữ Merry Christmas. Trong frame của park.py, lời chúc bắt đầu ở giây 52.
- music.py tạo nhạc, tiếng đóng công tắc, khởi động động cơ, tàu và pháo hoa.
- Chạy python proof.py 0 5 10 19 27 36 57 trong môi trường đã cài thư viện để xem nhanh ảnh của cả hai tỷ lệ.

