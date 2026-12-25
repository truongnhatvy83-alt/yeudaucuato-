# Món quà Giáng Sinh V19 chạy trên trình duyệt

Dự án giữ lại chương trình Pygame V19 đã chốt và chuyển vòng lặp sang dạng async để Pygbag có thể chạy trong trình duyệt bằng WebAssembly.

## Chạy thử trên máy Windows

1. Cài Python 3.11 trở lên từ python.org.
2. Giải nén thư mục dự án.
3. Nhấp đúp `build_windows.bat` để cài Pygbag/Pygame-CE và tạo bản web.
4. Khi build thành công, thư mục `build/web` chứa website tĩnh. Có thể chạy thử bằng `py -m pygbag .` từ Terminal trong thư mục dự án (hoặc dùng server HTTP tĩnh sau khi build).

Lần chạy đầu tiên trên điện thoại có thể tải runtime WebAssembly nên cần chờ một chút và có kết nối Internet.

## Đưa lên mạng bằng GitHub Pages

1. Tạo một repository GitHub mới, đặt tên ví dụ `christmas-gift`.
2. Tải toàn bộ nội dung thư mục này lên repository, giữ nguyên thư mục `.github/workflows/`.
3. Trong repository, mở **Settings → Pages** và chọn **GitHub Actions** làm nguồn triển khai.
4. Mở **Actions**, chờ workflow **Build and publish Christmas gift** chạy xong màu xanh.
5. GitHub Pages sẽ cung cấp địa chỉ công khai dạng `https://TEN-TAI-KHOAN.github.io/christmas-gift/`.
6. Mở địa chỉ đó trên điện thoại để kiểm tra toàn bộ hiệu ứng trước khi tạo QR.

## Tạo mã QR sau khi đã có link công khai

Cài thư viện QR một lần:

```bash
py -m pip install "qrcode[pil]"
```

Sau đó chạy:

```bash
py make_qr.py https://TEN-TAI-KHOAN.github.io/christmas-gift/
```

Ảnh `christmas_gift_qr.png` sẽ được tạo trong thư mục hiện tại. In ảnh này lên thiệp hoặc đặt ở hộp quà.

## Lưu ý kỹ thuật

- QR chỉ chứa đường dẫn, không chứa toàn bộ chương trình. Website phải được xuất bản công khai trước thì QR mới hoạt động với người nhận.
- Bản web dùng Pygbag và Pygame-CE; trình duyệt tải runtime WebAssembly từ CDN khi mở lần đầu.
- `--ume_block=0` cho phép chương trình bắt đầu mà không cần thao tác chạm để kích hoạt âm thanh. Nếu sau này thêm nhạc, cần tuân thủ giới hạn autoplay của trình duyệt.
- Hãy kiểm tra trên Safari iPhone và Chrome Android trước khi in QR hàng loạt.
