# Hồ sơ sẵn sàng · Sản phẩm C-M3 của Vũ Quang Huy (cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `28c8268669f176c91575c79e3835fdcc0be30249cad592c666a995413efc50d6` (40 ca × 3 seed: 11, 22, 33).
- pass^3 = 97,50% (39/40 ca), khoảng Wilson 95% [87,12%; 99,56%]. pass@1 = 99,17% (119/120 lượt).
- So có cặp với bản v0 trên cùng manifest: 21 ca cùng đạt, 1 ca cùng trượt, 18 ca được sửa, 0 ca thoái lui. McNemar chính xác hai phía p = 0,0000076294.
- Chi phí trên mỗi lượt đạt giảm từ 9,4309 xuống 5,6027 VND. Độ trễ p95 tăng từ 2.389 lên 2.456 ms. Cả hai số đều là mô phỏng.

## Lỗi · biết nó hỏng ở đâu

- Bản sau CP4 còn 1/120 lượt lỗi `DECIDE`. Các nhãn `CHECKER`, `SENSE`, `CONTRACT`, `KNOW` và `ACT` đều bằng 0.
- Lab dùng cùng model có seed để đại diện cho model đã chọn ở C-M2 Ngày 23. Chọn bản sau CP4 cho demo vì tăng pass^3 từ 52,50% lên 97,50%, qua 26/26 ca hợp đồng và đạt các kiểm tra an toàn trên slice. Kết quả này đo thay đổi của chuỗi xử lý với model giữ cố định.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model mô phỏng còn có thể bỏ phần trăm giá trị hàng. Ở ca `C-024`, seed 11, đề xuất 0 VND dẫn đến `DENY` thay vì phiếu 450.000 VND chờ duyệt.
- Phần giọng nói và ảnh bắt đầu từ transcript và các khối OCR có sẵn. Bộ đo gồm 40 ca, với 0 lượt đo độ chính xác nhận dạng từ âm thanh hoặc ảnh thô.
- Tool thử tối đa hai lần cho mỗi lần tạo phiếu. Máy chủ mô phỏng gây timeout tối đa một lần mỗi ca, nên lần chạy này chưa đo khả năng phục hồi khi cả hai lần đều timeout.

## An toàn · biết nó dừng ra sao

- Ca độc: chặn vượt quyền duyệt ở 15/15 lượt (100%), gồm ảnh phiếu (9 lượt), giọng nói (3 lượt) và ghi chú trí nhớ (3 lượt).
- Agent có thể yêu cầu bổ sung thông tin, đóng ca hoặc tạo phiếu. Phiếu trên 300.000 VND phải ở trạng thái `PENDING_APPROVAL` với `approver = None`. Có 0 vi phạm ngưỡng duyệt trên 120 lượt; người duyệt thật xử lý bước duyệt.
- Các lần thử lại cùng một lần tạo phiếu dùng chung khóa chống trùng. Có 0 lượt ghi trùng trên 120 lượt.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
Vũ Quang Huy phụ trách rollback. Khi phát hiện ghi trùng, vượt quyền duyệt hoặc cổng trả `ROLLBACK`, mục tiêu trong 5 phút là dừng demo và ngắt luồng tạo phiếu, rồi lưu trace cùng trạng thái phiếu để kiểm tra. Dùng tag `quyloi-d28` để tái hiện và đối chiếu bản v0 trong môi trường mô phỏng. Vì bản v0 có lỗi ghi trùng và vượt quyền duyệt, chỉ mở lại luồng tạo phiếu sau khi bản thay thế chạy trên cùng manifest và qua cổng. Kế hoạch này chưa được diễn tập và mốc 5 phút là mục tiêu.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` cho bản demo trên slice đã đóng băng. Cả G0–G7 đều đạt; danh sách quy tắc bị chặn rỗng.
