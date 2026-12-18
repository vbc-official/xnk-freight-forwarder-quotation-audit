# Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder

> **Nhóm chuyên môn:** Xuất Nhập Khẩu, Hải quan & Logistics | **Kho độc lập:** `vbc-official/xnk-freight-forwarder-quotation-audit` | **Giấy phép:** MIT

Phân tích, bóc tách và so sánh báo giá cước vận tải quốc tế (Ocean Freight / Air Freight) và phụ phí địa phương (Local Charges) từ các hãng tàu/Forwarder để phát hiện phí ẩn và chọn đối tác tối ưu.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Khi nhận nhiều báo giá từ các Forwarder khác nhau cho cùng một tuyến đường vận chuyển.
- Khi cần kiểm tra Debit Note (Giấy báo nợ) của đại lý hãng tàu trước khi thanh toán để tránh bị thu trùng hoặc thu phí vô lý.
- Khi chuẩn bị đấu thầu hoặc ký hợp đồng vận tải dài hạn với nhà cung cấp logistics.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `xnk-freight-forwarder-quotation-audit` để thực hiện: Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Cấu trúc cước vận tải biển (FCL/LCL) và vận tải hàng không (IATA Air Freight Tariff).
- Nghị định 163/2017/NĐ-CP về kinh doanh dịch vụ logistics.
- Hệ thống phụ phí chuẩn quốc tế: THC, D/O, CIC, BAF, EBS, PSS, LSS, AMS/ENS/AFR, Cleaning Fee.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Các bản báo giá (Quotation) cần so sánh** | File báo giá từ 2-3 Forwarder hoặc hãng tàu. |
| **Chi tiết lô hàng & Tuyến đường** | POL, POD, loại container (20DC/40HC) hoặc trọng lượng/CBM (LCL/Air), điều kiện Incoterms. |
| **Yêu cầu đặc biệt** | Số ngày Free Time DEM/DET cần thiết, lịch tàu (Direct hay Transit), dịch vụ hải quan và trucking đi kèm. |
| **Ngân sách & Tần suất vận chuyển** | Mức giá mục tiêu và sản lượng dự kiến theo tháng/quý để đàm phán giá hợp đồng. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Các bản báo giá (Quotation) cần so sánh": "<File báo giá từ 2-3 Forwarder hoặc hãng tàu.>",
  "Chi tiết lô hàng & Tuyến đường": "<POL, POD, loại container (20DC/40HC) hoặc trọng >",
  "Yêu cầu đặc biệt": "<Số ngày Free Time DEM/DET cần thiết, lịch tàu (D>",
  "Ngân sách & Tần suất vận chuyển": "<Mức giá mục tiêu và sản lượng dự kiến theo tháng>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Chuẩn hóa mặt bằng so sánh (Normalize Quotes)
  - Quy đổi tất cả báo giá về cùng một đơn vị tiền tệ (USD hoặc VND) và cùng một phạm vi dịch vụ (Port-to-Port hay Door-to-Door).
  - Tách riêng 3 nhóm chi phí: (1) Cước chính (Ocean/Air Freight), (2) Local Charges đầu xuất, (3) Local Charges đầu nhập.

### Bước 2: Săn tìm 'chi phí ẩn' và bẫy 'cước âm' (Negative Freight)
  - Kiểm tra các báo giá cước chính quá rẻ (hoặc 0 USD / âm USD đối với hàng LCL đi các tuyến Châu Á): đối chiếu ngay xem Local Charges đầu nhập (CIC, EBS, CFS, D/O) có bị đẩy lên gấp 2-3 lần không.
  - Kiểm tra các phụ phí biến động theo mùa (BAF, PSS, LSS) đã bao gồm trong cước chưa hay tách riêng.

### Bước 3: So sánh năng lực vận hành và thời gian hành trình (Transit Time)
  - Đối chiếu thời gian đi biển (Transit Time), tàu đi thẳng (Direct) hay chuyển tải (Transshipment) và nguy cơ rớt hàng (Roll container).
  - Kiểm tra số ngày Free Time DEM/DET được cấp trên báo giá.

### Bước 4: Kiểm tra điều kiện thanh toán và hiệu lực báo giá
  - Xác nhận ngày hết hạn báo giá (Validity) tính theo ngày tàu chạy (ETD) hay ngày hàng về (ETA).
  - Kiểm tra tỷ giá quy đổi USD -> VND mà Forwarder áp dụng (thường cộng thêm 1-2% so với tỷ giá bán Vietcombank nếu không thỏa thuận trước).

### Bước 5: Xếp hạng và chốt phương án lựa chọn
  - Lập bảng chấm điểm tổng hợp theo: Tổng chi phí thực tế (Total Landed Logistics Cost) + Transit Time + Free Time + Uy tín xử lý sự cố.
  - Chốt Booking Confirmation bằng văn bản ghi rõ toàn bộ mức cước, Local Charges và số ngày Free Time đã cam kết.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Hàng Air tính cước theo Chargeable Weight = MAX(Gross Weight thực tế, Trọng lượng thể tích); trong đó Trọng lượng thể tích (kg) = (Dài x Rộng x Cao cm) / 6000.
- Hàng LCL tính cước theo Revenue Ton (RT) = MAX(Tấn thực tế, Số khối CBM), tối thiểu 1 CBM/tấn.
- Luôn đánh giá TỔNG (Cước chính + Local Charges hai đầu), không bao giờ chọn Forwarder chỉ vì cước biển thấp nhất.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chọn cước LCL '0 USD' của bên bán CIF, đến khi hàng về cảng Việt Nam bị thu phí CFS/CIC/D/O lên tới 100-150 USD/CBM.
- [!] Không kiểm tra tỷ giá thanh toán của Forwarder khiến chi phí quy đổi VND đội lên đáng kể.
- [!] Báo giá thiếu thuế VAT (8% hoặc 10%) đối với phí dịch vụ nội địa, làm sai lệch ngân sách.

### Checklist đầu ra bắt buộc
- [ ] Bảng so sánh báo giá chuẩn hóa (Normalized Quote Comparison Matrix) giữa các Forwarder.
- [ ] Danh sách các phụ phí Local Charges cần hỏi rõ trước khi đặt Booking.
- [ ] Công thức tính Chargeable Weight (Air) và Revenue Ton (LCL) kiểm tra Debit Note.
- [ ] Checklist đánh giá năng lực và điều khoản thanh toán với Forwarder.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/xnk-freight-forwarder-quotation-audit.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\xnk-freight-forwarder-quotation-audit` (Windows) hoặc `~/.gemini/config/plugins/xnk-freight-forwarder-quotation-audit` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/xnk-freight-forwarder-quotation-audit/` vào `.agents/skills/xnk-freight-forwarder-quotation-audit` hoặc `.claude/skills/xnk-freight-forwarder-quotation-audit`.

### Cấu trúc tệp trong Repository
```text
xnk-freight-forwarder-quotation-audit/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/xnk-freight-forwarder-quotation-audit/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
