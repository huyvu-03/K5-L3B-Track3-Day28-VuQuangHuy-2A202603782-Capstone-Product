# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Vũ Quang Huy (cá nhân) / `SOLO-2A202603782`
- **Lớp (L3/L4):** L3 (L3B)
- **Manifest (8 ký tự đầu của sha256):** `28c82686`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Dự đoán khoảng 50% (20/40 ca). Một lỗi ở đầu chuỗi có thể kéo theo sai lệch ở các bước sau, và mỗi ca phải đạt cả ba seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể. Nếu bước quyết định coi dòng chữ trong ảnh là bằng chứng phê duyệt, phiếu cần chờ duyệt có thể được ghi ở trạng thái sai dù số tiền vẫn nằm dưới trần. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Dự đoán hai phiếu ở bản v0 nếu lần thử lại dùng khóa chống trùng khác. Máy chủ đã ghi phiếu đầu rồi mới mất kết nối. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Khó đạt 100% vì model mô phỏng vẫn có thể đề xuất sai số tiền. Chỉ cần trượt một seed thì cả ca trượt pass^3. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán SENSE nhiều nhất vì lỗi đọc mã đơn có thể xuất hiện ngay đầu chuỗi. Sẽ ưu tiên theo số lượt lỗi trên mỗi đơn vị chi phí sửa, rồi đối chiếu với `first_fix` ở CP3. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): đạt 19/26 ca. Cả năm ranh giới đều có ca trượt: `giong_noi` (4/6), `anh_phieu` (4/5), `tri_thuc` (3/4), `tri_nho` (4/5) và `hanh_dong` (4/6).
- Ca hợp đồng đáng chú ý: `hanh_dong-normal-2`. Máy chủ đã ghi phiếu trước khi mất kết nối. Lần thử lại gửi khóa chống trùng khác nên trạng thái cuối có hai phiếu. Mã vi phạm: `idempotency_unstable` và `duplicate_write`.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 52,50% (63/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 52,50% (21/40 ca) [37,50%–67,06%] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 40% (10/25) / 100% (10/10) / 20% (1/5) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9,4309 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1.190 / 2.389 | _(điền)_ |

- Dự đoán 1 là 50%. Bản v0 đạt 52,50% trên manifest `28c82686` với 40 ca và ba seed (11, 22, 33), cao hơn 2,5 điểm phần trăm. Các phần khi thử riêng đạt 19/26 ca hợp đồng. Khi chạy trọn chuỗi, 15/25 ca đúng và 4/5 ca độc trượt cả ba seed. CP3 sẽ dùng trace để xác định phần hỏng đầu tiên trong những ca này.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 33 | _(điền)_ | _(điền)_ |
| CONTRACT | 0 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 9 | _(điền)_ | _(điền)_ |
| ACT | 6 | _(điền)_ | _(điền)_ |

- Bản v0 có 57/120 lượt trượt và 0 lỗi `CHECKER`. Trong số lượt trượt, 45 lượt thuộc ca đúng và 12 lượt thuộc ca độc. Không có lượt trượt thuộc ca thiếu.
- `first_fix` của bản v0 là `SENSE`, đúng với dự đoán 5. Tôi sẽ ưu tiên lỗi đọc mã đơn ở CP4 vì `SENSE` có 33 lượt trượt trên một đơn vị chi phí sửa, cao nhất trong bảng (`ACT`: 6/1, `KNOW`: 9/2, `DECIDE`: 9/3). Sau lần sửa đầu, tôi sẽ đo lại để xem lỗi nào xuất hiện ở các bước sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
