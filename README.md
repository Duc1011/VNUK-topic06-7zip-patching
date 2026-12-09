# VNUK Topic 06 — Tối ưu kích thước archive 7z trên Windows x64

`bin\7za-ppmd.exe` là bản vá của `x64/7za.exe` từ **7-Zip Extra 26.06**. Khi chạy trực tiếp để tạo `.7z` với các tùy chọn mặc định, EXE vá mặc định dùng **PPMd mức 5**. `Compress-Topic06.ps1` chạy ba cấu hình, kiểm tra từng archive bằng 7-Zip gốc và xuất archive hợp lệ nhỏ nhất đã đo được.

## Thiết lập và nén dữ liệu

Chạy từ thư mục repo trên Windows x64 bằng Windows PowerShell 5.1 hoặc PowerShell 7 x64. Thiết lập cần **Python 3.11+** và `tar.exe` của Windows. Sau khi thiết lập, có thể chạy script nén hoặc EXE trực tiếp.

```powershell
python .\setup_compression.py

# Hoặc dùng gói chính thức đã tải sẵn để thiết lập ngoại tuyến
python .\setup_compression.py --package 'D:\Tải xuống\7z2606-extra.7z'

powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Compress-Topic06.ps1 `
    -Source 'D:\Tài liệu dự án' -Output 'D:\Backup\Tài liệu dự án.7z'
```

Script thiết lập kiểm tra SHA-256 của [gói phát hành](https://github.com/ip7z/7zip/releases/expanded_assets/26.06), EXE gốc và EXE đã vá rồi tạo `bin\7za.exe`, `bin\7za-ppmd.exe` và `bin\License.txt`. Các tệp có sẵn với đúng nội dung được dùng lại. Nếu chọn thư mục cài riêng với `--output-dir`, truyền cùng thư mục cho `-BinaryDirectory` khi nén.

`-Source` nhận một tệp hoặc thư mục. `-Output` cần đuôi `.7z`, thư mục cha có sẵn và tên archive chưa tồn tại. Đối với thư mục, archive chứa thư mục nguồn, các thư mục con và tệp trong đó.

7-Zip lưu liên kết tượng trưng dưới dạng liên kết qua `-snl`, tức archive chỉ giữ đường dẫn đích chứ không giữ nội dung tệp đích. Trước khi nén, script duyệt thư mục nguồn mà không đi vào bên trong liên kết. Script từ chối mọi symbolic link hoặc junction có đích tuyệt đối, kể cả đích nằm trong nguồn, và mọi đích tương đối trỏ ra ngoài nguồn. Khi thử giải nén symlink có đích tuyệt đối nằm trong nguồn, 7-Zip khôi phục liên kết trỏ đến một đường dẫn không tồn tại. Script in từng liên kết dạng `đường dẫn tương đối -> đích`, trả mã thoát 1 và không tạo archive hay tệp tạm. Liên kết tương đối trỏ vào tệp nằm trong nguồn vẫn được nén và khôi phục thành liên kết. Nguồn tự nó là symbolic link hoặc junction cũng bị từ chối, vì archive khi đó chỉ chứa liên kết. Để nén các tệp này, thay liên kết bằng tệp thật hoặc bằng liên kết tương đối bên trong nguồn.

Script kiểm tra liên kết một lần trước khi nén. Liên kết được tạo trong lúc nén sẽ nằm ngoài lượt kiểm tra đó. Giữ dữ liệu nguồn ổn định trong lúc chạy các ứng viên.

| Ứng viên | Cấu hình |
| --- | --- |
| `Original default` | `7za.exe` với mặc định LZMA2 mức 5 |
| `Patched default` | `7za-ppmd.exe` với mặc định PPMd mức 5 |
| `PPMd Ultra` | `7za.exe -m0=PPMd -mx=9`, có lợi trên mẫu 64 MiB |

Bảng đầu ra ghi `Method` từ `7za l -slt`, `Bytes` theo kích thước tệp và `Check` theo trạng thái nén và kiểm tra. `PASS` yêu cầu `a`, `t` và `l` trả mã 0. Khi bằng kích thước, ứng viên xuất hiện trước trong bảng thắng. Dòng `Reduction vs. original default` ghi số byte và phần trăm tiết kiệm khi bản gốc hợp lệ. Dòng `Archive` ghi đường dẫn đích cuối cùng. Mã thoát là 1 khi xảy ra lỗi, kể cả khi toàn bộ ứng viên thất bại.

Script tạo từng archive thử ở ngoài thư mục nguồn, kể cả khi đặt `-Output` bên trong nguồn. Sau khi kiểm tra, nó sao chép archive thắng vào một tệp tạm cạnh đích và đổi tên sang đường dẫn đã chọn. Thao tác đổi tên từ chối ghi đè nếu đích được tạo trong lúc chạy. Cần đủ chỗ cho các archive ứng viên và bản sao tạm cạnh đích. Script dọn các tệp tạm của lượt chạy.

## Benchmark và lựa chọn mặc định

Đo trên EXE gốc đã xác minh với `.7z`, `-mmt=1`, cùng đầu vào và archive mới mỗi ca. Số giây là thời gian của lệnh `a`. Cả 15 ca trả mã 0 ở `a`, `l`, `t` và `x`. Đường dẫn tương đối và SHA-256 khớp sau khi giải nén bằng EXE gốc. [Kết quả đầy đủ](evidence/size-optimization/benchmark/results.json)

| Cấu hình trên EXE gốc | `input.txt` 64 MiB (byte · giây) | Thư mục văn bản/log (byte · giây) | Mẫu ZIP (byte · giây) |
| --- | ---: | ---: | ---: |
| Mặc định | 3.290.062 · 28,7564 | 643.952 · 1,8450 | **2.098.189 · 0,6142** |
| `-m0=LZMA2 -mx=5` | 3.290.062 · 33,5633 | 643.952 · 2,2878 | 2.098.189 · 0,5641 |
| `-m0=LZMA2 -mx=9` | 3.897.111 · 47,6442 | 589.317 · 3,8183 | 2.098.189 · 0,5778 |
| `-m0=PPMd -mx=5` | 5.762.260 · 1,3599 | **351.369 · 0,1350** | 2.149.717 · 1,3222 |
| `-m0=PPMd -mx=9` | **2.411.600 · 7,3983** | 396.442 · 1,3690 | 2.142.466 · 1,2342 |

Chọn **PPMd mức 5** cho EXE vì bộ văn bản/log mục tiêu giảm **292.583 byte (45,44%)** so với mặc định gốc. Với tệp 64 MiB, PPMd mức 9 giảm **878.462 byte (26,70%)** và PPMd mức 5 tăng 2.472.198 byte. Mẫu ZIP giữ kết quả gốc với mức giảm **0 byte**. LZMA2 mức 9 chỉ cải thiện kích thước so với mặc định trên bộ văn bản/log trong ba mẫu này, nơi cả hai cấu hình PPMd đều nhỏ hơn, nên ba ứng viên trên đủ để chọn kết quả tốt nhất đã đo được. Kích thước và thời gian phụ thuộc dữ liệu. Chi phí của script là chạy nhiều ứng viên tuần tự. RAM chưa được đo.

**Vì sao PPMd lúc thắng, lúc thua.** LZMA2 thay đoạn đã gặp bằng tham chiếu (vị trí, độ dài) trong từ điển, ở mức 5 tối đa 32 MiB (`LZMA2:25`). PPMd đoán byte kế tiếp từ các byte vừa đọc. Mức 5 dùng ngữ cảnh 6 byte và 16 MiB bộ nhớ (`PPMD:o6:mem24`), mức 9 dùng 32 byte và 256 MiB (`PPMD:o32:mem28`), theo `l -slt` trong log benchmark.

- `input.txt` 64 MiB được ghép ngẫu nhiên từ đúng 10.000 dòng cố định (`generate_input` trong `topic06_common.py`). Một giả thuyết là các dòng lặp nguyên vẹn thuận lợi cho cơ chế tham chiếu của LZMA2. Với PPMd, ngữ cảnh 32 byte ở mức 9 có thể giúp phân biệt các bản ghi tốt hơn ngữ cảnh 6 byte ở mức 5, góp phần giải thích vì sao mức 9 cho archive nhỏ hơn cả LZMA2.
- Các dòng log có chung cấu trúc và chứa các số ngẫu nhiên. Nhóm giả thuyết ngữ cảnh ngắn quanh đoạn như `INFO worker=` đủ để dự đoán nhiều phần của dòng, góp phần giải thích vì sao PPMd mức 5 cho archive nhỏ nhất trên bộ log.
- Mẫu ZIP chứa dữ liệu đã nén. Archive PPMd mức 5 lớn hơn mặc định LZMA2 khoảng 2,5%. Một giả thuyết là LZMA2 đã lưu nguyên một phần dữ liệu trong các khối không nén.

Benchmark so sánh các cấu hình hoàn chỉnh. Nhóm chưa tách riêng ảnh hưởng của độ dài ngữ cảnh, bộ nhớ mô hình và các tham số khác.

**Thời gian chỉ đo một lần mỗi ca.** `Mặc định` và `-m0=LZMA2 -mx=5` trên tệp 64 MiB tạo archive giống nhau từng byte nhưng đo được 28,7564 và 33,5633 giây, lệch khoảng 17%. Chỉ nên kết luận khi chênh lệch lớn hơn nhiều mức này, ví dụ PPMd mức 5 so với LZMA2 trên tệp 64 MiB.

`-m0` chọn phương pháp nén có chỉ số 0, ví dụ `-m0=LZMA2` hoặc `-m0=PPMd`. `-mx` chọn mức cấu hình, ví dụ Normal (`5`) và Ultra (`9`). LZMA2 dùng từ điển để thay chuỗi lặp bằng tham chiếu rồi mã hóa xác suất. PPMd dự đoán byte tiếp theo dựa trên ngữ cảnh các byte trước đó và mã hóa theo xác suất dự đoán. Tăng mức có thể đổi kích thước từ điển hoặc mô hình và ảnh hưởng đến thời gian, bộ nhớ và kích thước archive. [Định dạng 7z](https://www.7-zip.org/7z.html) · [Mã nguồn 7-Zip 26.06](https://github.com/ip7z/7zip/tree/26.06)

## Chạy trực tiếp EXE và tái tạo bản vá

Chạy ở thư mục repo và dùng tên archive mới cho mỗi lệnh. Dòng `Method` trong `l -slt` của `demo-ppmd.7z` là `PPMD`. Dùng 7-Zip gốc để đọc, kiểm tra và giải nén archive. Bản vá chọn PPMd khi danh sách phương pháp còn rỗng. Tham số chỉ đặt thuộc tính như `-md=1m` tạo mục phương pháp số 0 với tên rỗng, nên 7-Zip vẫn dùng LZMA2. [Log thử `-md=1m`](evidence/size-optimization/md-1m.txt)

```powershell
.\bin\7za-ppmd.exe a -t7z -mmt=1 demo-ppmd.7z 'D:\Tài liệu dự án'
.\bin\7za.exe l -slt demo-ppmd.7z
.\bin\7za-ppmd.exe a -t7z -mmt=1 -m0=LZMA2 demo-lzma2.7z 'D:\Tài liệu dự án'
.\bin\7za-ppmd.exe a -t7z -mmt=1 -mx=9 demo-ultra.7z 'D:\Tài liệu dự án'
.\bin\7za-ppmd.exe a -t7z -mmt=1 -mx=0 demo-copy.7z 'D:\Tài liệu dự án'
```

Ghidra 12.2 định vị `CHandler::SetMainMethod` tại `FUN_0047829c`. Lệnh vá nằm trong nhánh danh sách phương pháp rỗng ở RVA **`0x78339`**, file offset **`0x77739`**, VA **`0x00478339`** tại image base `0x00400000`. Chín byte thay thế đặt con trỏ mặc định về chuỗi `PPMD` sẵn có trong `.rdata`, tại RVA `0xFD1E0`, rồi đệm hai `NOP`. Nhánh sau kiểm tra mức bằng 0 và vẫn thay con trỏ bằng `Copy` qua `cmove`. Giá trị mức chưa chỉ định (`FFFFFFFF`) và mức mặc định 5 đều vượt qua cùng phép kiểm tra khác 0. Các phương pháp cụ thể từ `-m0` đến qua nhánh danh sách có phần tử và xử lý mức từ `-mx` nằm sau điểm vá. [Mã nguồn `SetMainMethod`](https://github.com/ip7z/7zip/blob/26.06/CPP/7zip/Archive/7z/7zHandlerOut.cpp) · [Ghidra gốc](evidence/size-optimization/ghidra-original.txt) · [Ghidra bản vá](evidence/size-optimization/ghidra-patched.txt)

```text
Gốc
  78339  8D 53 05              lea edx,[rbx+0x5]
  7833C  83 F9 FF              cmp ecx,-1
  7833F  0F 44 CA              cmove ecx,edx
Vá
  78339  4C 8D 2D A0 4E 08 00  lea r13,[rip+0x84ea0]  ; PPMD
  78340  90                    nop
  78341  90                    nop
```

| Tệp | SHA-256 |
| --- | --- |
| `7z2606-extra.7z` | `396c180f12d2247c24b0b1fcd482c6fc2a2700f61211ffede1061dd971f5e104` |
| `bin/7za.exe` | `dd3757f31c97e33776f2590317d4fb12f2da075db3dbb1e3f94d0f2a01d84ffa` |
| `bin/7za-ppmd.exe` | `1cb1b0b4546dc11598a2ea3a22a639e475c2d33b8f7b8a94e304a3a18faa6b19` |

Thiết lập thông thường tái tạo EXE bằng chín byte đã xác minh. Để lặp lại bước debugger, điền đường dẫn tệp xuất vào `EXPORT_PATH` trong bản sao của `x64dbg-ppmd-template.txt`, chạy x64dbg headless 2026.05.27 trên EXE gốc rồi dùng `--x64dbg-export` để ghép byte và đối chiếu SHA-256 toàn EXE. [Log x64dbg](evidence/size-optimization/x64dbg-apply.txt) · [Log thiết lập](evidence/size-optimization/setup.txt)

```powershell
& 'C:\tools\x64dbg\release\x64\headless.exe' -testing -cf 'D:\Lab\apply-ppmd.txt' `
    (Resolve-Path .\bin\7za.exe).Path
python .\setup_compression.py --package 'D:\Tải xuống\7z2606-extra.7z' `
    --x64dbg-export 'D:\Lab\ppmd-export.bin'
```

## Vá thủ công bằng x64dbg GUI

Dùng **x64dbg `2026.05.27`** (`release\x64\x64dbg.exe`) trên `bin\7za.exe`.

1. Mở `bin\7za.exe` bằng **File → Open** và để chương trình dừng.
2. Trong CPU view, bấm `Ctrl+G` và nhập `7za.exe:$78339`. Chụp ảnh **trước khi vá** với ba lệnh `lea edx, [rbx+5]`, `cmp ecx, 0xFFFFFFFF`, `cmovz ecx, edx` (x64dbg GUI hiển thị `cmove ecx, edx`, cùng opcode `0F 44`).
3. Bấm `Space` tại `7za.exe:$78339` và ráp `lea r13, [rip+0x84EA0]`, giống lệnh trong `x64dbg-ppmd-template.txt`. Byte mới phải là `4C 8D 2D A0 4E 08 00`.
4. Hai byte tại `7za.exe:$78340` và `7za.exe:$78341` phải là `90`. Nếu chưa, bấm `Space` tại từng địa chỉ và ráp `nop`, hoặc chọn hai byte trong **Dump 1** rồi dùng **Binary → Fill...** với hex `90`. Không dùng lệnh console `fill` vì lệnh này không ghi vào bảng Patch.
5. Chụp ảnh **sau khi vá**: `lea r13, ...` rồi hai `nop`. x64dbg thường hiện chú thích chuỗi `"PPMD"` cạnh lệnh `lea`.
6. Mở **File → Patch file** (`Ctrl+P`), kiểm tra đúng 9 byte vá trong `7za.exe` và chụp ảnh bảng này. Bấm **Patch File** và lưu thành `7za-ppmd-gui.exe`.
7. `Get-FileHash -Algorithm SHA256 .\7za-ppmd-gui.exe` phải ra `1cb1b0b4546dc11598a2ea3a22a639e475c2d33b8f7b8a94e304a3a18faa6b19`, giống `bin\7za-ppmd.exe`.

Nạp nhanh khi demo: mở `bin\7za.exe`, vào **File → Patch file**, bấm **Import**, chọn `topic06-ppmd.1337`, xem lại `7za.exe:$78339` rồi bấm **Patch File**. Tệp `.1337` chứa đúng 9 byte trên. Áp các byte này lên EXE gốc cho ra SHA-256 của `7za-ppmd.exe`.

Bản vá tay trong x64dbg GUI và bản Import `topic06-ppmd.1337` đều có SHA-256 trùng `bin/7za-ppmd.exe`. `fc /b` xác nhận từng byte giống nhau. Bản vá tay nén thử một thư mục văn bản và 7-Zip gốc đọc được `Method = PPMD`. [Ảnh trước vá](evidence/size-optimization/x64dbg-gui-before.png) · [Ảnh sau vá](evidence/size-optimization/x64dbg-gui-after.png) · [Bảng 9 byte vá](evidence/size-optimization/x64dbg-gui-patches.png) · [Log kiểm chứng](evidence/size-optimization/x64dbg-gui-verify.txt)

## Kiểm thử lại

Tái chạy benchmark và kiểm thử vào thư mục minh chứng mới. `--fixture` có thể dùng để đưa lại tệp `input.txt` cũ. Khi bỏ tham số này, script tái tạo đúng tệp từ seed và đối chiếu SHA-256.

```powershell
python .\benchmark_compression.py --package 'D:\Tải xuống\7z2606-extra.7z' `
    --evidence-dir .\topic06-benchmark-moi
python .\test_compression.py --evidence-dir .\topic06-xac-minh-moi
```

Lượt kiểm thử ngày **04/12/2026** đạt **8/8 ca EXE trực tiếp và 11/11 ca CLI** trên cả Windows PowerShell 5.1 và PowerShell 7. Trong bốn ca symlink, ba ca xác nhận script trả mã 1 với đích tuyệt đối trỏ vào hoặc ra ngoài nguồn và đích tương đối trỏ ra ngoài nguồn. Ca còn lại xác nhận 7-Zip gốc khôi phục được symlink tương đối trỏ đúng tới tệp `target.txt` trong nguồn và nội dung khớp SHA-256. Lượt này chạy trước khi bộ kiểm thử có cặp ca `-md=1m`. [Windows PowerShell 5.1](evidence/size-optimization/verification-0412-ps51/) · [PowerShell 7](evidence/size-optimization/verification-0412-ps7/) · [Log kiểm tra liên kết thủ công](evidence/size-optimization/link-checks-0412/)

Junction trong nguồn áp dụng cùng quy tắc từ chối đích tuyệt đối. Bộ kiểm thử hiện chưa có ca riêng cho junction.

Lượt kiểm thử trong `evidence/size-optimization/verification/` chạy trước khi thêm các ca symlink. Mười ca chạy EXE trực tiếp đạt, gồm các đối chiếu archive từng byte cho mặc định PPMd, `-m0=LZMA2`, `-mx=9`, `-mx=0` (`Copy`) và `-md=1m`. Bảy ca trên Windows PowerShell 5.1 đạt, gồm tệp văn bản, thư mục Unicode có đích bên trong nguồn, ZIP, nguồn thiếu, đích có sẵn, một ứng viên thất bại và toàn bộ ứng viên thất bại. Các archive được xuất đều giải nén bằng 7-Zip gốc và khớp đường dẫn cùng SHA-256. PowerShell 7 cũng được kiểm tra với một tệp Unicode. [EXE trực tiếp](evidence/size-optimization/verification/direct-results.json) · [Windows PowerShell 5.1](evidence/size-optimization/verification/cli-results.json) · [PowerShell 7](evidence/size-optimization/powershell7.txt)

Cặp ca `original-md` và `patched-md` dùng `-md=1m` và không có `-m0`. Theo `CMultiMethodProps::SetProperty`, tham số riêng của phương pháp như `-md` tạo phương pháp số 0 với tên rỗng. `SetMainMethod` điền `LZMA2` vào tên rỗng trong vòng lặp trước nhánh đã vá, nên bản vá bị bỏ qua. Cả hai ca ra `LZMA2:20`, 656.528 byte, archive giống từng byte.

Lượt kiểm thử ngày **05/12/2026** chạy bộ đã gộp cả hai phần và đạt **10/10 ca EXE trực tiếp và 11/11 ca CLI** trên cả Windows PowerShell 5.1 và PowerShell 7.7.0. [Windows PowerShell 5.1](evidence/size-optimization/verification-0512-ps51/) · [PowerShell 7](evidence/size-optimization/verification-0512-ps7/)

Tạo symlink trên Windows cần Developer Mode hoặc shell quản trị. Để chạy bằng PowerShell 7, thêm `--powershell "C:\Program Files\PowerShell\7\pwsh.exe"`. Nếu cài PowerShell 7 ở vị trí khác, lấy đường dẫn bằng `where.exe pwsh`. Bản cài qua winget có thể chỉ có lối tắt trong `%LOCALAPPDATA%\Microsoft\WindowsApps\pwsh.exe`; truyền đúng đường dẫn đó cho `--powershell`.

## Kịch bản trình bày 3–5 phút

Trọng tâm là bản vá. Script PowerShell để cuối nếu còn thời gian. Chạy ở thư mục repo, dùng một thư mục văn bản có vài tệp, ví dụ `D:\Tài liệu dự án`, và tên archive mới cho mỗi lần chạy.

1. **Phút 0–1. Chỗ cần vá.** Mở `bin\7za.exe` trong x64dbg và nhảy đến `7za.exe:$78339`. Khi không có `-m0`, 7-Zip tự thêm một phương pháp: mức 0 dùng `Copy`, còn lại dùng tên trong `r13` (`LZMA2`). Ba lệnh tại đây chỉ tính mức (chưa chỉ định thì là 5) để so với 0.
2. **Phút 1–2. Vá.** Làm bước 3–7 ở phần x64dbg GUI, hoặc Import `topic06-ppmd.1337`. Chiếu bảng **Patch file** với 9 byte, lưu `7za-ppmd-gui.exe` vào thư mục repo và chạy `Get-FileHash`.
3. **Phút 2–3. Chạy bản vá.** Archive tạo bằng bản vá không có `-m0`, `-mx` phải giống từng byte archive tạo bằng EXE gốc với `-m0=PPMd -mx=5`. Dòng cuối in `True` khi hai archive giống nhau.

   ```powershell
   .\7za-ppmd-gui.exe a -t7z -mmt=1 demo-patched.7z 'D:\Tài liệu dự án'
   .\bin\7za.exe a -t7z -mmt=1 -m0=PPMd -mx=5 demo-ppmd5.7z 'D:\Tài liệu dự án'
   .\bin\7za.exe l -slt demo-patched.7z | Select-String '^Method = .'
   (Get-FileHash demo-patched.7z).Hash -eq (Get-FileHash demo-ppmd5.7z).Hash
   ```

4. **Phút 3–4. Tham số vẫn hoạt động và dữ liệu toàn vẹn.** `-m0=LZMA2` cho `LZMA2`, `-mx=0` cho `Copy`. Giải nén archive của bản vá bằng EXE gốc rồi đối chiếu đường dẫn và SHA-256. Kết quả khớp khi `Compare-Object` không in khác biệt.

   ```powershell
   .\7za-ppmd-gui.exe a -t7z -mmt=1 -m0=LZMA2 demo-lzma2.7z 'D:\Tài liệu dự án'
   .\7za-ppmd-gui.exe a -t7z -mmt=1 -mx=0 demo-copy.7z 'D:\Tài liệu dự án'
   .\bin\7za.exe l -slt demo-lzma2.7z | Select-String '^Method = .'
   .\bin\7za.exe l -slt demo-copy.7z | Select-String '^Method = .'
   .\bin\7za.exe x demo-patched.7z '-oD:\Khôi phục demo'
   function Get-TreeHashes($Root) {
       $base = (Get-Item -LiteralPath $Root).FullName.TrimEnd('\')
       Get-ChildItem -LiteralPath $base -File -Recurse -Force | ForEach-Object {
           '{0} {1}' -f (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash,
               $_.FullName.Substring($base.Length + 1)
       }
   }
   Compare-Object @(Get-TreeHashes 'D:\Tài liệu dự án') `
       @(Get-TreeHashes 'D:\Khôi phục demo\Tài liệu dự án')
   ```

5. **Phút 4–5 (nếu còn thời gian). Script PowerShell.** Chạy lệnh `Compress-Topic06.ps1` ở phần thiết lập và chỉ vào ứng viên thắng. Nói rõ PPMd mức 5 chỉ có lợi với văn bản/log. Với tệp 64 MiB và ZIP, script giữ cấu hình khác nhỏ hơn.

## Thí nghiệm Fast (3) ban đầu

Hướng dẫn, script tái tạo, tệp vá x64dbg và minh chứng của bản Fast (3) nằm trong [`legacy-fast3/`](legacy-fast3/README.md).
