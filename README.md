# Merry Christmas ASCII

Four animated Christmas cards made with Python, OpenGL and synthesized music. Each folder runs on its own. No input video, sound files or web server required.

![Four scenes rendered from the Python source](preview.jpg)

| Scene | Cảnh | Duration |
| --- | --- | --- |
| [Grand Hall](01-grand-hall) | Đại sảnh cổ tích | 34 s |
| [Christmas Village](02-christmas-village) | Làng Giáng sinh | 32 s |
| [Northern Lights](03-northern-lights) | Đêm cực quang | 40 s |
| [Snow Globe](04-snow-globe) | Quả cầu tuyết | 36 s |

## Chạy trên Windows

Chọn **Code → Download ZIP**, giải nén rồi mở PowerShell trong thư mục dự án. Dùng Python 3.11 64-bit và driver hỗ trợ OpenGL 3.3. Chỉ cần cài thư viện một lần cho cả bốn cảnh.

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe 01-grand-hall/main.py --preview
~~~

Đổi tên thư mục trong lệnh cuối để chọn cảnh khác. Nhấn Esc để đóng. Cửa sổ xem thử cần Tkinter, có nhạc trên Windows và có thể bỏ qua khung hình nếu máy dựng chậm.

~~~powershell
.\.venv\Scripts\python.exe 02-christmas-village/main.py
.\.venv\Scripts\python.exe 03-northern-lights/main.py --still 35
.\.venv\Scripts\python.exe 04-snow-globe/main.py --fps 6
~~~

Lệnh đầu xuất MP4 dọc 1080 × 1920 ở 60 fps có nhạc và hiệu ứng. Lệnh thứ hai lưu PNG ở giây 35. Lệnh cuối tạo video nháp 6 fps. Kết quả nằm trong thư mục **output** của từng cảnh. Lần xuất sau sẽ thay file cùng tên nên hãy đổi tên bản bạn muốn giữ. Xuất video có thể mất vài phút.

## Quick start for one scene

Copy any single scene directory and open a terminal inside it. Use Python 3.11 in a virtual environment with OpenGL 3.3 or newer.

~~~sh
python -m pip install -r requirements.txt
python main.py --preview
python main.py --still 28
python main.py
~~~

Preview uses Tkinter and follows the wall clock. Press Esc to exit. Preview sound is Windows-only. Default export writes every frame at 60 fps with stereo sound to **output/**. Use **--fps 6** for drafts. Export replaces the previous MP4 for that scene. FFmpeg is supplied by imageio-ffmpeg on supported platforms. Tested on Windows.

## Customize / Tùy chỉnh

| File | What to edit |
| --- | --- |
| main.py | Preview and export settings / Xem thử và xuất video |
| art.py | Tree, architecture, colors / Cây thông, cảnh vật, màu sắc |
| film.py | Motion, snowfall, timeline / Chuyển động và thời điểm xuất hiện |
| display.py | Letters, glyphs and glow / Chữ, ký tự ASCII và ánh sáng |
| music.py | Notes and chords / Giai điệu và hợp âm |
| effects.py | Bells, wind and sound cues / Hiệu ứng âm thanh |

Trong **display.py**, tìm **Merry** và **Christmas** để đổi hai dòng chữ. Nên dùng lời chúc ngắn vì các chữ xuất hiện lần lượt. Các thư mục có bản sao riêng của mã dựng cảnh, nên sửa cảnh này không làm thay đổi cảnh khác.

The original look uses Script MT Bold and Consolas Bold. Fonts are not bundled. Set **TITLE_FONT** and **ASCII_FONT** to local font file paths if needed. Fallback fonts and GPU differences can change appearance. For Vietnamese greetings, choose a font with Vietnamese accents.

## License

[MIT](LICENSE). Please keep the copyright and permission notice when sharing the source.
