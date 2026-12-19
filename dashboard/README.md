# Bộ 8 Dashboard Olist BI (Bản nâng cấp chuẩn Power BI)

Thư mục này giữ **100% dữ liệu (`data.js`), 4 bảng fact (`S`, `O`, `R`, `P`), 8 dashboard và công thức DAX-equivalent gốc của Thành**, đồng thời nâng cấp đầy đủ cả **6 mục góp ý** trong phiếu nhận xét của giảng viên:

1. **Màu sắc & bố cục hài hòa chuẩn Power BI (`framed-sheet`):** Nền khung xám xanh nhạt `#F4F6F9`, thẻ trắng viền mảnh `#E2E8F0`, một màu dữ liệu chính BI Blue `#1D5FA8`, màu nhấn phụ cho đường chuẩn/dự báo `#A86F0C`, màu cảnh báo đúng/sai `#15803D` / `#C4242A`, số liệu căn phải `tabular-nums`, không zebra table, không đổ bóng thừa.
2. **Menu phía trên, tiêu đề rõ ràng, icon outline & Trang Index:** Thanh điều hướng ngang sticky phía trên gồm **Trang Index** (ma trận Vai trò × Loại dashboard, mạch câu chuyện 5 chương & 8 thẻ KPI sống) và 8 dashboard có mã hóa chuẩn (`CE-C130` → `KT-P230`), kèm liên kết sang **Mục 11: Lakehouse & AI**.
3. **Storytelling 4 bước động trên từng dashboard:** Tự động tính lại theo bộ lọc đang chọn theo cấu trúc **Câu hỏi kinh doanh → Phát hiện chính → Nguyên nhân cốt lõi → Hành động đề xuất**, kèm nút đi tiếp mạch thuyết trình sang dashboard kế.
4. **Phân tích OLAP đầy đủ:**
   - Slicer + ô tìm kiếm nhanh trong danh sách Bang/Ngành hàng/Người bán + lọc chéo.
   - **Drill-down / Roll-up** trực tiếp trên biểu đồ phân cấp (Thời gian `Năm → Quý → Tháng → Ngày`, Địa lý `Vùng → Bang`, Sản phẩm `Nhóm ngành → Ngành hàng`, Người bán `Nhóm ABC → Bang người bán → Người bán`).
   - **OLAP Pivot Matrix (Slice & Dice)** trên `BH-P230`: tự xoay Hàng × Cột × Chỉ số.
5. **Phân tích dòng thời gian (Xu thế, Mùa vụ, Bất thường & Dự báo 4 tháng)** trên `CE-C130`:
   - Chuyển nhanh `Thực tế & Thường đạt (TB 6T)` ↔ `Xu thế & Dự báo 4 tháng (OLS + CI 95%)`.
   - Biểu đồ **Chỉ số mùa vụ theo Thứ trong tuần** và danh sách **ngày bất thường `|z| > 3`** tính động từ dữ liệu đơn hàng.
6. **Drill-through & Report-Page Tooltip:**
   - Rê chuột vào biểu đồ/dòng bảng hiện thẻ Tooltip tổng hợp 4 chỉ số liên bảng (Doanh thu & tỷ trọng, Số đơn & AOV, % Giao trễ, Điểm đánh giá TB).
   - Bấm nút `↗`, bấm đúp biểu đồ hoặc bấm `Xem chi tiết (Drill-through)` để mở hồ sơ chi tiết cho từng Bang, Ngành hàng, Người bán hoặc Tháng (so sánh với TB chung, xu hướng tháng & phân rã cơ cấu).

## Cách mở chạy ngay
- **Offline:** Mở trực tiếp `index.html` bằng Chrome/Edge (đã tích hợp sẵn `chart.umd.min.js` cục bộ, không cần Internet).
- **Online (GitHub Pages):**
  1. **Cách 1 (khuyên dùng để đồng bộ link nhóm):** Gửi `index.html`, `chart.umd.min.js` và `.nojekyll` cho Thành thay vào repo `https://github.com/thanh-2312/OlistDashboard` (giữ nguyên `data.js` và `mo_rong.html` nếu cần).
  2. **Cách 2 (deploy repo riêng trên GitHub Minh):** Đẩy toàn bộ thư mục này (lưu ý `data.js` ~19,9 MB hoàn toàn dưới giới hạn 100 MB của GitHub) lên repo mới rồi bật `Settings → Pages → Branch: main / (root)`.

## Tệp trong thư mục
- `index.html` — Giao diện & toàn bộ engine 8 dashboard + Index + OLAP + Forecast + Drill-through + Storytelling.
- `data.js` — Dữ liệu nguồn nén nguyên bản từ repo `thanh-2312/OlistDashboard` (`S`: 112.101 dòng, `O`: 99.441, `R`: 99.224, `P`: 103.877).
- `chart.umd.min.js` — Thư viện Chart.js v4.4.1 cục bộ để chạy mượt cả khi mất mạng.
- `.nojekyll` — Đảm bảo GitHub Pages phục vụ tệp tĩnh đúng.
