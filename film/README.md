# Các phiên bản gốc

Giữ cấu trúc thư mục film để đường dẫn âm thanh và đầu ra hoạt động. Cài thư viện theo [hướng dẫn chính](../README.md). Các bản này dùng phông Windows Consolas Bold, Script MT Bold và Times New Roman Bold Italic.

| Phiên bản | Lời chúc | Chuyển động |
|---|---|---|
| [Noel](Noel/) | Tiếng Việt | Bản đầu của bốn cảnh |
| [Magic](Magic/) | Tiếng Việt | Có hiệu ứng âm thanh đồng bộ với cảnh |
| [Lumi](Lumi/) | Tiếng Việt | Mở đầu chậm và chữ chuyển động |
| [English](English/) | Merry Christmas | Dùng nhạc và hiệu ứng của Lumi |

Mở PowerShell ở thư mục gốc của dự án. Để dựng thử ảnh của cả bốn cảnh, thay Lumi bằng tên phiên bản mong muốn.

~~~powershell
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
Set-Location film\Lumi
& $python film.py
~~~

Ảnh kết quả nằm trong board.jpg. Để xuất MP4, chạy tiếp các lệnh dưới đây trong thư mục Lumi.

~~~powershell
& $python music.py
& $python effects.py
& $python film.py 1 2 3 4
~~~

Magic dùng cùng thứ tự lệnh. Với Noel, bỏ qua effects.py. Với English, chạy music.py và effects.py trong Lumi trước, rồi chuyển sang thư mục English để chạy film.py 1 2 3 4. Các video được ghi ở thư mục gốc. Lệnh xuất ghi đè video trùng tên.
