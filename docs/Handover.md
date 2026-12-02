# Handover

> Chỉ việc CÒN HIỆU LỰC. Xong mục nào xoá mục đó (kết quả đã nằm ở `git log`).

## Việc kế tiếp — ưu tiên từ trên xuống
1. **Báo cáo cuối kỳ** `docs/VNUK-Topic06-Final-Report-EN.docx` (user tải về và đưa vào repo 2026-12-02). Chỉ sửa khi user yêu cầu.
   Đối chiếu với code và `evidence/` ngày 2026-12-02: RVA, file offset, byte vá, chuỗi, SHA-256, bảng 1/2/3/5/6/7/8/9 và các phần trăm ở mục 5.5 đều khớp.
   Từ khi áp patch của phiên Claude chat cũ (`topic06-ppmd.1337`, cặp test `-md`), mục 4.2 và mục 3.4 đã khớp code. Còn sai:
   - Mục 3.4 và 6 ghi ca `-md` "chưa chạy": đã chạy 2026-12-02, `original-md` và `patched-md` đều `LZMA2:20`, 656.528 byte, giống từng byte (`evidence/size-optimization/verification/`).
   - Bảng 4 ghi Python 3.14.10, Windows 10.0.26200: đúng cho benchmark, còn minh chứng `verification/` giờ chạy trên Python 3.13.1, Windows 10.0.26300.
   Chỗ nhỏ: mục 4.4 ghi `a`, `t`, `l` đều chạy bằng EXE gốc, thật ra `a` chạy bằng EXE của ứng viên; bảng 2 bỏ qua lệnh ở `0x7834F` (`48 8D 48 10`).
   Khi làm tiếp phần báo cáo, giữ bố cục mẫu VNUK và tập trung vào nguyên lý, kỹ thuật binary patching.
2. **Nhóm tự làm trên máy Windows** (theo note chat cũ): chụp ảnh x64dbg GUI cho bản PPMd theo mục "Vá thủ công bằng x64dbg GUI" trong README, rồi chèn vào báo cáo (ví dụ mục 4.2). Các bước GUI và lệnh Import file `.1337` chưa ai chạy thử trên x64dbg thật.
3. **Nhóm cần kiểm lại báo cáo**: báo cáo lấy PPMd làm bản chính, Fast (3) làm thí nghiệm ban đầu (thầy muốn giữ Fast (3) thì phải đảo); bảng Division of Work chép từ đề cương, sửa theo việc mỗi người đã làm thật.
