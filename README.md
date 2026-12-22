# Merry Christmas ASCII

Nine animated Christmas scenes in Python. Watch the park light up, follow the night train or unwrap a toy in Santa’s workshop. The code draws each frame and synthesizes the music and sound effects locally.

![Christmas Wonderland at night](Wonderland-Smooth/preview.jpg)

## Chọn bản để tải

**[Tải toàn bộ mã nguồn ZIP](https://github.com/Hieu-nguyen-lhu/Merry-Christmas-ASCII/archive/refs/heads/main.zip)** rồi giải nén. Mỗi bộ có hướng dẫn riêng. Bạn có thể dùng chung một môi trường Python cho tất cả các cảnh.

| Bộ mã | Nội dung | Đầu ra |
|---|---|---|
| [Wonderland · Bản ngang mới nhất](Wonderland-TikTok/) | Công viên lên đèn, lưới ASCII giảm vân khi thu nhỏ | 1920 × 1080, 30 và 60 fps, 60 giây |
| [Wonderland · Xem trực tiếp và bản dọc](Wonderland-Smooth/) | Bông tuyết đánh thức công viên, đu quay và pháo hoa | Dọc hoặc ngang, 60 fps, 60 giây |
| [Winterlight](Winterlight/) | 1. Tàu đêm · 2. Lâu đài pha lê · 3. Xưởng quà · 4. Ngân hà Noel | Dọc và ngang, 60 fps, 22 giây |
| [Bốn thiệp gốc](#classic) | Đại sảnh, làng tuyết, cực quang và quả cầu tuyết | Dọc, 60 fps, 32–40 giây |

## Chạy trên Windows

Dùng Python 3.11 64-bit, Tkinter và driver hỗ trợ OpenGL 3.3. Mở PowerShell trong thư mục có README này và chạy một lần.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Chọn một lệnh để xem trực tiếp. Nhấn Esc để đóng cửa sổ.

~~~powershell
.\.venv\Scripts\python.exe Wonderland-Smooth/play.py
.\.venv\Scripts\python.exe Winterlight/play.py 3 --wide
.\.venv\Scripts\python.exe 01-grand-hall/main.py --preview
~~~

### Xuất video

Chạy từng lệnh theo nhu cầu. Lệnh đầu dựng cả hai bản ngang của công viên. Lệnh thứ hai dựng bản dọc. Hai lệnh sau xuất tàu đêm và làng tuyết.

~~~powershell
.\.venv\Scripts\python.exe Wonderland-TikTok/export.py
.\.venv\Scripts\python.exe Wonderland-Smooth/render.py tall
.\.venv\Scripts\python.exe Winterlight/run.py 1
.\.venv\Scripts\python.exe 02-christmas-village/main.py
~~~

Bản ngang mới nhất nằm trong Wonderland-TikTok. Các bản còn lại nằm trong **renders** hoặc **output** của từng bộ. Sao lưu video cần giữ trước khi chạy lại vì các lệnh xuất ghi đè tệp cùng tên. Tốc độ xem thử phụ thuộc máy. Khi xuất, chương trình dựng đủ từng khung hình.

## Winterlight

[Hướng dẫn chọn cảnh, chỉnh màu và dựng cả hai tỷ lệ](Winterlight/README.md)

![Four Winterlight scenes in landscape and portrait](Winterlight/preview.jpg)

<a id="classic"></a>
## Bốn thiệp gốc

![Four classic Christmas cards](preview.jpg)

| Scene | Cảnh | Duration |
| --- | --- | --- |
| [Grand Hall](01-grand-hall/) | Đại sảnh cổ tích | 34 s |
| [Christmas Village](02-christmas-village/) | Làng Giáng sinh | 32 s |
| [Northern Lights](03-northern-lights/) | Đêm cực quang | 40 s |
| [Snow Globe](04-snow-globe/) | Quả cầu tuyết | 36 s |

Each classic folder runs independently. Inside one folder, use Python 3.11 with OpenGL 3.3 or newer.

~~~sh
python -m pip install -r requirements.txt
python main.py --preview
python main.py --still 28
python main.py
~~~

## Tùy chỉnh và bản lưu

- Đổi lời chúc trong **screen.py** hoặc **display.py**. Chọn phông hỗ trợ tiếng Việt nếu thêm dấu. Kiểm tra cả hai chiều khung hình khi thay văn bản dài.
- Sửa chuyển động và thời điểm bật đèn trong **park.py**, **winter.py** hoặc **film.py**. Giai điệu nằm trong **music.py**.
- [Các bản có lời chúc tiếng Việt và bản tiếng Anh ban đầu](film/) dùng cấu trúc thư mục gốc.
- [Wonderland bản đầu](archive/Wonderland/) và [Wonderland phiên bản đêm lên đèn](archive/Wonderland-Lights/) được giữ lại để so sánh chuyển động.

Windows previews use Tkinter and play sound locally. Exports use FFmpeg from imageio-ffmpeg. The fonts are not bundled. Older versions require the Windows fonts listed in their READMEs. Video quality after an upload depends on the platform.

## License

[MIT](LICENSE). Keep the copyright and permission notice when sharing the code.
