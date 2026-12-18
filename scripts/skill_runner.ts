import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "266",
  "slug": "xnk-freight-forwarder-quotation-audit",
  "title": "Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder",
  "description": "Phân tích, bóc tách và so sánh báo giá cước vận tải quốc tế (Ocean Freight / Air Freight) và phụ phí địa phương (Local Charges) từ các hãng tàu/Forwarder để phát hiện phí ẩn và chọn đối tác tối ưu.",
  "category": "Xuất Nhập Khẩu, Hải quan & Logistics",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Các bản báo giá (Quotation) cần so sánh",
      "detail": "File báo giá từ 2-3 Forwarder hoặc hãng tàu."
    },
    {
      "field": "Chi tiết lô hàng & Tuyến đường",
      "detail": "POL, POD, loại container (20DC/40HC) hoặc trọng lượng/CBM (LCL/Air), điều kiện Incoterms."
    },
    {
      "field": "Yêu cầu đặc biệt",
      "detail": "Số ngày Free Time DEM/DET cần thiết, lịch tàu (Direct hay Transit), dịch vụ hải quan và trucking đi kèm."
    },
    {
      "field": "Ngân sách & Tần suất vận chuyển",
      "detail": "Mức giá mục tiêu và sản lượng dự kiến theo tháng/quý để đàm phán giá hợp đồng."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn hóa mặt bằng so sánh (Normalize Quotes)",
      "actions": [
        "Quy đổi tất cả báo giá về cùng một đơn vị tiền tệ (USD hoặc VND) và cùng một phạm vi dịch vụ (Port-to-Port hay Door-to-Door).",
        "Tách riêng 3 nhóm chi phí: (1) Cước chính (Ocean/Air Freight), (2) Local Charges đầu xuất, (3) Local Charges đầu nhập."
      ]
    },
    {
      "stepTitle": "Săn tìm 'chi phí ẩn' và bẫy 'cước âm' (Negative Freight)",
      "actions": [
        "Kiểm tra các báo giá cước chính quá rẻ (hoặc 0 USD / âm USD đối với hàng LCL đi các tuyến Châu Á): đối chiếu ngay xem Local Charges đầu nhập (CIC, EBS, CFS, D/O) có bị đẩy lên gấp 2-3 lần không.",
        "Kiểm tra các phụ phí biến động theo mùa (BAF, PSS, LSS) đã bao gồm trong cước chưa hay tách riêng."
      ]
    },
    {
      "stepTitle": "So sánh năng lực vận hành và thời gian hành trình (Transit Time)",
      "actions": [
        "Đối chiếu thời gian đi biển (Transit Time), tàu đi thẳng (Direct) hay chuyển tải (Transshipment) và nguy cơ rớt hàng (Roll container).",
        "Kiểm tra số ngày Free Time DEM/DET được cấp trên báo giá."
      ]
    },
    {
      "stepTitle": "Kiểm tra điều kiện thanh toán và hiệu lực báo giá",
      "actions": [
        "Xác nhận ngày hết hạn báo giá (Validity) tính theo ngày tàu chạy (ETD) hay ngày hàng về (ETA).",
        "Kiểm tra tỷ giá quy đổi USD -> VND mà Forwarder áp dụng (thường cộng thêm 1-2% so với tỷ giá bán Vietcombank nếu không thỏa thuận trước)."
      ]
    },
    {
      "stepTitle": "Xếp hạng và chốt phương án lựa chọn",
      "actions": [
        "Lập bảng chấm điểm tổng hợp theo: Tổng chi phí thực tế (Total Landed Logistics Cost) + Transit Time + Free Time + Uy tín xử lý sự cố.",
        "Chốt Booking Confirmation bằng văn bản ghi rõ toàn bộ mức cước, Local Charges và số ngày Free Time đã cam kết."
      ]
    }
  ],
  "rules": [
    "Hàng Air tính cước theo Chargeable Weight = MAX(Gross Weight thực tế, Trọng lượng thể tích); trong đó Trọng lượng thể tích (kg) = (Dài x Rộng x Cao cm) / 6000.",
    "Hàng LCL tính cước theo Revenue Ton (RT) = MAX(Tấn thực tế, Số khối CBM), tối thiểu 1 CBM/tấn.",
    "Luôn đánh giá TỔNG (Cước chính + Local Charges hai đầu), không bao giờ chọn Forwarder chỉ vì cước biển thấp nhất."
  ],
  "pitfalls": [
    "Chọn cước LCL '0 USD' của bên bán CIF, đến khi hàng về cảng Việt Nam bị thu phí CFS/CIC/D/O lên tới 100-150 USD/CBM.",
    "Không kiểm tra tỷ giá thanh toán của Forwarder khiến chi phí quy đổi VND đội lên đáng kể.",
    "Báo giá thiếu thuế VAT (8% hoặc 10%) đối với phí dịch vụ nội địa, làm sai lệch ngân sách."
  ],
  "checklist": [
    "Bảng so sánh báo giá chuẩn hóa (Normalized Quote Comparison Matrix) giữa các Forwarder.",
    "Danh sách các phụ phí Local Charges cần hỏi rõ trước khi đặt Booking.",
    "Công thức tính Chargeable Weight (Air) và Revenue Ton (LCL) kiểm tra Debit Note.",
    "Checklist đánh giá năng lực và điều khoản thanh toán với Forwarder."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
