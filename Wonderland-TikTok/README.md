# Christmas Wonderland · Bản ngang

Video ASCII 1920 × 1080, thời lượng 60 giây, dùng H.264 High, khung hình toàn phần mỗi 5 giây, AAC stereo 48 kHz. Không bật Intra Refresh. Chữ được lọc nhẹ và sắp lệch hàng để giảm vân khi thu nhỏ.

Mở PowerShell trong thư mục vừa giải nén. Dùng Python 3.11 64-bit trên Windows và OpenGL 3.3. Font gốc là Script MT Bold và Consolas Bold. Khi máy thiếu phông, hình ảnh có thể khác.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe export.py
~~~

export.py dựng cả hai MP4 ngang từ cùng một lượt vẽ. Bản 60 fps ghi đủ mọi khung hình. Bản 30 fps lấy trung bình từng cặp khung hình. Lệnh xuất thay thế các tệp MP4 cùng tên. Dùng tùy chọn --trial để thử đoạn 4,5 giây bắt đầu từ giây 36, âm thanh thử lấy từ đầu bản nhạc.

park.py điều khiển công viên, nhịp chớp đèn và chuyển động. screen.py dựng lưới ASCII và lời chúc. music.py tổng hợp nhạc và hiệu ứng. Khi chạy lần đầu, chương trình tạo tệp âm thanh sound.m4a rồi dùng lại. Nếu bạn sửa nhạc, hãy đổi tên tệp âm thanh cũ trước khi chạy lại.

