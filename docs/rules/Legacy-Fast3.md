# Legacy Fast (3)

Đọc trước khi đụng vào `legacy-fast3/` (thí nghiệm Fast (3) ban đầu). Hướng dẫn chạy nằm ở `legacy-fast3/README.md`.

## Luật

- Sửa gì trong `legacy-fast3/` thì T01–T07 phải đạt 7/7 và `Run-HandlerChecks.ps1` đạt 4/4 (trả 0). [Chi tiết](#tieu-chi-demo)

## Chi tiết

<a id="co-che-fast3"></a>

### Cơ chế bản vá Fast (3)

- Kỹ thuật đã chốt là **in-place instruction replacement with NOP padding**. Điểm vá thuộc hàm khởi tạo `FUN_004777a0`, tại RVA `0x777C8`, file offset `0x76BC8` và VA `0x004777C8` khi image base là `0x00400000`. Vùng thay thế dài 24 byte, với 17 byte thực sự thay đổi.
- Bản gốc khởi tạo `_level` bằng `0xFFFFFFFF`, biểu thị mức nén chưa được chỉ định. Khi bỏ `-mx`, giá trị này dẫn đến mặc định Normal (5). Bản vá tận dụng `EDX = 0` để gộp bốn lần ghi byte về 0 thành một lần ghi DWORD, dùng khoảng trống để đặt `_level = 3` ở `[RCX+0x28]`, rồi đệm 11 byte `NOP`. 7-Zip đọc `-mx` sau khi khởi tạo, nên tham số được truyền vẫn ghi đè giá trị 3.

<a id="tep-legacy"></a>

### Tệp trong `legacy-fast3/`

| Tệp hoặc thư mục | Vai trò |
| --- | --- |
| `README.md` | Hướng dẫn demo tự động, vá thủ công bằng x64dbg và kiểm tra headless. |
| `reproduce.py` | Xác minh bản gốc, tạo hoặc nhận bản vá qua `--patched`, sinh dữ liệu thử 64 MiB và chạy T01–T07. Kết quả mới nằm trong `topic06-*`. |
| `verify_patch.py` và `topic06.1337` | Đối chiếu bản vá theo byte. Tệp `.1337` cũng dùng để nhập bản vá nhanh trong x64dbg. |
| `x64dbg-apply-template.txt` và `x64dbg-handler-template.txt` | Mẫu lệnh headless để ráp và xuất byte vá, rồi kiểm tra giá trị `_level` khi chạy. |
| `tools/Topic06Ghidra.java` | Trích disassembly và mã giả bằng Ghidra headless. |
| `tools/Get-Topic06Hashes.ps1` và `tools/Run-HandlerChecks.ps1` | Đối chiếu SHA-256 trong PowerShell và chạy bốn ca x64dbg headless. |
| `evidence/` | Kết quả T01–T07 và log, báo cáo đối chiếu byte, SHA-256 PowerShell, phân tích Ghidra, log debugger và ảnh GUI trước/sau. |

<a id="tieu-chi-demo"></a>

### Tiêu chí demo và lần xác minh gần nhất trong chat cũ

- T01 (gốc, mặc định) trùng T03 (gốc, `-mx=5`). T04 (vá, mặc định) trùng T02 (gốc, `-mx=3`) từng byte. T05 (vá, `-mx=5`) trùng T03. T06 (vá, `-mx=0`) dùng `Copy`. T07 dùng EXE gốc để kiểm tra và giải nén T04, rồi đối chiếu SHA-256 với `input.txt`.
- Với dữ liệu thử đã lưu, mức 3 cho `LZMA2:22` và 3.578.912 byte, mức 5 cho `LZMA2:25` và 3.290.062 byte. Thực nghiệm đo kích thước, phương thức nén, SHA-256 và tính toàn vẹn. Thời gian nén chưa được đo.
- Hai lỗi đã sửa ở commit `156e2fd`. Trong x64dbg 2026.05.27, bước đệm của demo GUI dùng `Binary → Fill...` trong Dump với hex `90`, rồi lưu EXE qua `File → Patch file`. `Run-HandlerChecks.ps1` trả 0 khi cả bốn ca đạt, mỗi ca có `FINAL status=pass asserts=2` và tiến trình thoát với mã 0. Bốn giá trị `_level` mong đợi lần lượt là `FFFFFFFF`, `3`, `5`, `0`.
- Lần xác minh cuối trong chat cũ ghi nhận T01–T07 đạt 7/7 và x64dbg headless đạt 4/4. Truyền EXE gốc vào `-Patched` làm ca `patched-default` thất bại và trả mã 1. Các tình huống mô phỏng timeout, thiếu dòng `FINAL`, sai số assertion hoặc debugger trả mã lỗi cũng được phát hiện.
- Lần đó đã chạy lại 7-Zip, đối chiếu SHA-256 bằng PowerShell và chạy x64dbg headless. Phần Ghidra 12.2 PUBLIC và x64dbg GUI được đối chiếu từ minh chứng đã lưu. Chat cũ ghi nhận 65 địa chỉ Ghidra khớp với EXE gốc và hai đoạn disassembly khớp `objdump`. README mô tả cả demo tự động và thao tác GUI để tập trước khi trình diễn trực tiếp.
