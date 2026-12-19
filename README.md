# Olist Brazil · Phần Mở rộng: Data Lakehouse & Ứng dụng AI (Nhóm 2)

Kho lưu trữ chung chứa **Bộ 8 Dashboard nâng cấp chuẩn Power BI** và **Mục 11 – Hướng mở rộng (Lakehouse & AI)**, liên kết hai chiều trực tiếp trên GitHub Pages:
- **Bộ 8 Dashboard + Index (nâng cấp đủ 6/6 góp ý):** https://dnminh2k5.github.io/Olist-Lakehouse-AI-/dashboard/
- **Web Sản phẩm Mở rộng (Lakehouse & AI):** https://dnminh2k5.github.io/Olist-Lakehouse-AI-/
- **Mã nguồn & Notebook:** https://github.com/DnMinh2k5/Olist-Lakehouse-AI-
- **Dashboard gốc (Thành):** https://thanh-2312.github.io/OlistDashboard/

## Hai hướng mở rộng triển khai

1. **11.1 Data Lakehouse cho dữ liệu bán cấu trúc & không cấu trúc (`N5`, `N6`)**
   - Kiến trúc Delta Lake 5 vùng: `Landing → Bronze → Silver → Gold → Publish`.
   - Thu thập **3 API công khai thật của Brazil**: Ngân hàng Trung ương (BCB SGS tỷ giá USD/BRL), IBGE SIDRA (dân số bang & thành phố), BrasilAPI (ngày lễ).
   - Xử lý **JSON lồng nhiều cấp (`v1 → v2`)**: Schema Evolution tự thêm `9` trường lá (`25 → 34`), Schema Enforcement + ACID rollback khi gặp lỗi kiểu (`"1299,00"`), bảng Quarantine cách ly `3` dòng hỏng.
   - Làm sạch **42.678 bình luận** tiếng Bồ Đào Nha: che dữ liệu cá nhân PII (`[EMAIL]`, `[URL]`, `[CPF]`, `[PHONE]`, `[DOC_NO]`) ở tầng Silver và lập chỉ mục ngược (`280.936` cặp từ) ở tầng Gold, phát hiện **1.107 đơn** ghi đã giao đúng hạn nhưng khách viết chưa nhận hàng.
2. **11.2 Ứng dụng AI khai thác dữ liệu trực tiếp trên Lakehouse (`N7`)**
   - **AI 1 – Phân loại cảm xúc (`TF-IDF Từ + Ký tự + Logistic Regression`):** `Accuracy 0,947 · F1 0,899 · ROC-AUC 0,983`, phát hiện **801 ca** *"Khen sao (4–5★), chê lời"*. Mô hình `15.054` từ chạy trực tiếp trên trình duyệt trong `mo_rong_data.js`.
   - **AI 2 – Phân cụm chủ đề phàn nàn NMF:** Gom `10.993` bình luận 1–2 sao thành 6 nhóm vấn đề (`66%` thuộc khâu giao vận).
   - **AI 3 – Dự báo giao trễ lúc bàn giao (`HistGradientBoostingClassifier`):** `ROC-AUC 0,727 · PR-AUC 0,325`, nhóm `10%` rủi ro cao nhất có tỷ lệ trễ gấp `3,2×` bình quân (`30,5%`), bắt được `32%` số đơn trễ.

## Mở offline trên máy
Tệp `chart.umd.min.js` được đóng gói cục bộ trong thư mục gốc, chỉ cần mở `index.html` (qua GitHub Pages hoặc trình duyệt/Live Server cục bộ) là toàn bộ biểu đồ và mô hình AI hoạt động đầy đủ mà không cần Internet.
