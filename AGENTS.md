# Bối cảnh VNUK Topic 06

Giảng viên yêu cầu demo binary patching trên phần mềm thực tế. Nhóm chọn `x64/7za.exe`, bản dòng lệnh độc lập trong gói chính thức **7-Zip Extra 26.06 x64** (`7z2606-extra.7z`). Thí nghiệm ban đầu đổi mức nén mặc định khi tạo `.7z` từ **Normal (5)** sang **Fast (3)** và giữ khả năng ghi đè bằng `-mx`. Demo nén và giải nén chạy trên Windows x64 qua PowerShell. x64dbg GUI dùng để trình diễn thao tác vá, còn giao diện 7-Zip nằm ngoài phạm vi đề tài.

Công cụ hiện tại ưu tiên kích thước archive và dùng bản vá PPMd mức 5. Báo cáo và demo lấy PPMd làm bản chính, Fast (3) là thí nghiệm ban đầu (user chốt 2026-12-02). Xem `README.md` cho công cụ hiện tại và `legacy-fast3/README.md` cho thí nghiệm ban đầu.

Ưu tiên độ chính xác của project và khả năng trình diễn trước giảng viên. Chỉ chỉnh báo cáo khi có yêu cầu; khi sửa phải đồng bộ cả `docs/VNUK-Topic06-Final-Report-EN.docx` và `docs/VNUK-Topic06-Final-Report-EN.pdf`. `docs/VNUK-Project-Proposal-06-EN.pdf` là đề cương tiếng Anh, còn `docs/VNUK-Topic06-Final-Report-EN.docx` và `docs/VNUK-Topic06-Final-Report-EN.pdf` là báo cáo cuối kỳ.

## Nguồn sự thật
1. Quyết định mới của user (luật dùng cho mọi việc ghi vào file này; luật của một phần ghi vào `docs/rules/<Phần>.md`).
2. Code và minh chứng trong `evidence/`.
3. `README.md` (công cụ PPMd), `legacy-fast3/README.md` (Fast 3).
4. `docs/Handover.md`: việc kế tiếp. Đầu session đọc file này.

Thư mục là `docs/` chữ thường: Windows không phân biệt hoa thường nên `Docs/` sẽ trùng thư mục này.

## Chạy (PowerShell, từ thư mục repo)
- Thiết lập `bin\7za.exe` và `bin\7za-ppmd.exe`: `python .\setup_compression.py` (thêm `--package <đường dẫn 7z2606-extra.7z>` để chạy ngoại tuyến).
- Nén: `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Compress-Topic06.ps1 -Source <nguồn> -Output <đích.7z>`.
- Kiểm tra: `python .\test_compression.py --evidence-dir .\topic06-<tên>`. Benchmark: `python .\benchmark_compression.py --evidence-dir .\topic06-<tên>`.
  Thư mục `topic06-*/` và `bin/` nằm trong `.gitignore`.

## Đổi X thì nhớ Y
- SHA-256 của `7za-ppmd.exe` (`PATCHED_SHA`) nằm ở `setup_compression.py`, `Compress-Topic06.ps1`, bảng SHA-256 và bước 7 x64dbg GUI trong `README.md`. SHA-256 của EXE gốc (`ORIGINAL_SHA`) nằm ở `topic06_common.py`, `Compress-Topic06.ps1` và `README.md` (cùng `legacy-fast3/`), còn SHA-256 của gói (`PACKAGE_SHA`) nằm ở `topic06_common.py` và `README.md` (không có trong `Compress-Topic06.ps1`). Khi đổi hash, đồng bộ thêm `docs/VNUK-Topic06-Final-Report-EN.docx`, `docs/VNUK-Topic06-Final-Report-EN.pdf` và `VNUK-Topic06-Tai-lieu-on-bao-ve.docx`.
- Byte vá (`BEFORE`/`AFTER`, RVA `0x78339`) trong `setup_compression.py` phải khớp `x64dbg-ppmd-template.txt`, `topic06-ppmd.1337`, `tools/Topic06Method.java`, khối disassembly và các bước x64dbg GUI trong `README.md`.
- Chạy lại benchmark thì cập nhật bảng số liệu và phần trăm trong `README.md` theo `results.json` mới, đồng thời đồng bộ `docs/VNUK-Topic06-Final-Report-EN.docx`, `docs/VNUK-Topic06-Final-Report-EN.pdf` và `VNUK-Topic06-Tai-lieu-on-bao-ve.docx`.
  Mẫu ZIP sinh ra khác SHA-256 giữa Python 3.13.1 và 3.14.10 (đo 2026-12-02), nên số PPMd của ZIP đổi theo bản Python.
- Khi chỉnh sửa `docs/VNUK-Topic06-Final-Report-EN.docx`, xuất lại `docs/VNUK-Topic06-Final-Report-EN.pdf` để giữ hai bản đồng bộ.

## Mục lục `docs/rules/`
| File | Đọc trước khi đụng vào |
|---|---|
| `docs/rules/Legacy-Fast3.md` | `legacy-fast3/` (thí nghiệm Fast 3) |

## Git và nguồn trao đổi

Remote `Duc1011/VNUK-topic06-7zip-patching`, nhánh chính `main`. Repo đang **Public** (user xác nhận 2026-12-02): mọi thứ push lên đều công khai, kể cả tên và MSSV trong PDF/báo cáo, đường dẫn máy trong log và email trong commit.
Ruleset `Protect main` đang active (chặn xoá, chặn force-push, bắt buộc pull request, không ai bypass): đưa thay đổi vào `main` qua pull request.

Nguồn lịch sử: [Đọc nội dung link ChatGPT](https://chatgpt.com/s/cx_6b05432f8c308191969ecdc27a6bb1db) và [Sửa báo cáo patching](https://chatgpt.com/share/6b008fad-3b2c-83ec-967e-fa2f6dd3fb08).

## Tài liệu ôn bảo vệ và cách hướng dẫn

- Tài liệu tham chiếu cho các câu hỏi ôn bảo vệ Topic 06 nằm ở `VNUK-Topic06-Tai-lieu-on-bao-ve.docx` trong thư mục gốc. Khi cần số liệu hoặc địa chỉ, đối chiếu minh chứng tương ứng trong dự án.
- Khi người dùng hỏi để học, trả lời bằng tiếng Việt như một người thầy hướng dẫn học sinh. Giải thích ý chính trước, định nghĩa thuật ngữ bằng lời dễ hiểu, rồi dẫn từng bước qua ví dụ từ đề tài. Dùng câu hỏi tự kiểm tra khi phù hợp.
