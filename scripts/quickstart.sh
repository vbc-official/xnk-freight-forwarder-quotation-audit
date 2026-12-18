#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="266"
SKILL_SLUG="xnk-freight-forwarder-quotation-audit"
REPO_URL="https://github.com/vbc-official/xnk-freight-forwarder-quotation-audit.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Các bản báo giá (Quotation) cần so sánh" "File báo giá từ 2-3 Forwarder hoặc hãng tàu."
  printf '  - %s: %s\n' "Chi tiết lô hàng & Tuyến đường" "POL, POD, loại container (20DC/40HC) hoặc trọng lượng/CBM (LCL/Air), điều kiện Incoterms."
  printf '  - %s: %s\n' "Yêu cầu đặc biệt" "Số ngày Free Time DEM/DET cần thiết, lịch tàu (Direct hay Transit), dịch vụ hải quan và trucking đi kèm."
  printf '  - %s: %s\n' "Ngân sách & Tần suất vận chuyển" "Mức giá mục tiêu và sản lượng dự kiến theo tháng/quý để đàm phán giá hợp đồng."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bảng so sánh báo giá chuẩn hóa (Normalized Quote Comparison Matrix) giữa các Forwarder."
  printf '%s\n' "2. [ ] Danh sách các phụ phí Local Charges cần hỏi rõ trước khi đặt Booking."
  printf '%s\n' "3. [ ] Công thức tính Chargeable Weight (Air) và Revenue Ton (LCL) kiểm tra Debit Note."
  printf '%s\n' "4. [ ] Checklist đánh giá năng lực và điều khoản thanh toán với Forwarder."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
