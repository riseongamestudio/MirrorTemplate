# Mirror Template

Template cho repo mirror: repo chép gói Unity của một hãng khác thành Release, để registry [RiseOn UPM](https://github.com/riseongamestudio/upm) phục vụ. Hai mirror đang chạy: [FirebaseMirror](https://github.com/riseongamestudio/FirebaseMirror), [AppsFlyerMirror](https://github.com/riseongamestudio/AppsFlyerMirror).

## Có sẵn

| File | Làm gì |
|---|---|
| `.github/workflows/mirror.yml` | Workflow `Mirror`: chạy `mirror.py` mỗi ngày và khi chạy tay (Actions > Mirror > Run workflow), rồi gọi `Index` của repo upm để version mới lên registry ngay; repo không thấy secret `UPM_INDEX_TOKEN` thì bỏ bước này, và registry chỉ nhận bản mới ở lượt `Index` chạy theo lịch, có khi vài giờ sau. Bước cuối bật lại lịch chạy, vì GitHub tắt lịch của repo public không có hoạt động trong 60 ngày |
| `mirror.py` | Phần chung: mỗi version một Release mang tên version, chứa file `<tên gói>-<version>.tgz`; file đã có trên Release thì không tải lên lại. Còn trống hàm `packages()` |

## Tạo mirror mới

1. Trên GitHub, tạo repo từ template này (*Use this template*): owner `riseongamestudio`, **Public** (registry chỉ đọc được repo public, và secret `UPM_INDEX_TOKEN` của tổ chức chỉ dành cho repo public), tên repo dạng `<Hãng>Mirror`, ví dụ `AppsFlyerMirror`.
2. Viết hàm `packages()` trong `mirror.py`: lấy danh sách version hãng còn cho tải, và với mỗi gói của mỗi version, trả tên gói, version, tiêu đề và ghi chú của Release, cùng hàm đọc tarball UPM của gói đó; hàm đó trả `None` khi hãng không còn cho tải, và `publish` bỏ qua gói đó. Tarball phải có file của gói trong thư mục `package/`, và `package.json` trong đó trùng tên gói và version; không trùng thì `Index` bỏ qua file đó. `mirror.py` của AppsFlyerMirror có cách đóng gói lại một nhánh GitHub thành tarball như vậy.
3. Điền các chỗ `<!-- -->` trong docstring của `mirror.py`, rồi viết lại README này cho mirror: gói nào, lấy version từ đâu, cách thêm vào project.
4. Thêm repo vào `SOURCES` trong `index.py` của repo upm, rồi push lên repo đó. Repo không có trong `SOURCES` thì không bao giờ lên registry.
5. Thêm repo vào bảng nguồn ở đầu README của repo upm. Gói có scope mới (như `appsflyer-unity-plugin`) thì thêm scope vào registry RiseOn ở mục *Dùng trong project* của README đó và vào manifest của game dùng gói.
6. Chạy tay workflow `Mirror` một lần, xem các Release tạo ra. Lượt đó gọi `Index` (khi repo có `UPM_INDEX_TOKEN`), nên registry có version mới khoảng một phút sau khi lượt `Mirror` xong.
