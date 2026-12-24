# Website hailux.vn

Website tĩnh công khai, tách riêng với app quản lý đơn (các file `.gs` ở thư mục gốc).

- `public/`: bản để đưa lên hosting. Tải toàn bộ nội dung thư mục này vào thư mục gốc của tên miền.
- `src/home.html`: trang chủ.
- `services.py`: nội dung các trang dịch vụ.
- `build.py`: địa chỉ, hotline, giờ mở cửa, khung trang, dữ liệu có cấu trúc, sitemap.

Sửa nội dung xong chạy `python3 build.py` (không cần cài thêm gì). Không sửa trực tiếp file HTML trong `public/`.

Địa chỉ, hotline và giờ mở cửa cũng có trong phần liên hệ của `src/home.html`; khi đổi, sửa cả hai nơi.
