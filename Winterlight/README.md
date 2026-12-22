# Winterlight • Christmas ASCII

Bốn cảnh Giáng sinh được dựng bằng Python, OpenCV và bộ đổ bóng ASCII OpenGL. Mỗi cảnh dài 22 giây. Mã nguồn tự tạo nhạc, hiệu ứng âm thanh và hình ảnh.

| Số | Cảnh | Hàm dựng hình trong winter.py |
|---|---|---|
| 1 | Chuyến tàu Giáng sinh | rail_scene, train |
| 2 | Lâu đài pha lê | palace, fireworks |
| 3 | Xưởng quà | toys, bear |
| 4 | Ngân hà Noel | space |

## Cài đặt và xem trực tiếp

Đã thử trên Windows với Python 3.11, Tkinter và OpenGL 3.3. Mở PowerShell ở thư mục đã giải nén và chạy các lệnh sau.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe play.py 1
.\.venv\Scripts\python.exe play.py 3 --wide
~~~

Thay số để đổi cảnh. Mặc định là bản dọc, thêm --wide để xem ngang. Esc đóng cửa sổ. Bản xem trực tiếp có âm thanh trên Windows và bỏ qua khung hình khi máy dựng chậm.

## Xuất file

~~~powershell
.\.venv\Scripts\python.exe run.py sample 4
.\.venv\Scripts\python.exe run.py 2
.\.venv\Scripts\python.exe run.py 1 2 3 4
~~~

Lệnh đầu tạo ảnh thử của cảnh 4. Lệnh thứ hai tạo hai bản dọc và ngang của cảnh 2. Lệnh cuối dựng cả tám MP4 H.264 60 fps, âm thanh AAC stereo. Các lệnh xuất sẽ ghi đè tệp cùng tên trong renders. Chừa khoảng 2 GB trống khi dựng đủ bộ.

Sau khi xuất đủ tám video, chạy check.py rồi board.py để kiểm tra và ghép bản xem chung. Giữ thư mục hiện hành ở thư mục dự án khi chạy hai lệnh này.

## Chỉnh sửa

- winter.py chứa bố cục, camera, mô phỏng hạt, chuyển động và bảng màu.
- screen.py chứa chữ, hiệu ứng ánh sáng và lưới ký tự. Phông gốc dùng Script MT Bold và Consolas Bold của Windows. Không kèm tệp phông. Đổi phông hoặc độ dài lời chúc có thể cần căn lại vị trí chữ.
- music.py tạo giai điệu. sound.py tạo các tiếng động theo mốc thời gian.
- run.py điều khiển quá trình kết xuất. play.py mở cửa sổ xem trực tiếp.

