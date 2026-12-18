#!/usr/bin/env python3
"""Python runner and input validator for xnk-freight-forwarder-quotation-audit."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
