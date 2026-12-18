<#
.SYNOPSIS
PowerShell runner for standalone skill repository xnk-freight-forwarder-quotation-audit.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/xnk-freight-forwarder-quotation-audit'
)

$ErrorActionPreference = 'Stop'
$SkillId = '266'
$SkillSlug = 'xnk-freight-forwarder-quotation-audit'
$RepoUrl = 'https://github.com/vbc-official/xnk-freight-forwarder-quotation-audit.git'

$RequiredInputs = @(
    @{ Field = 'Các bản báo giá (Quotation) cần so sánh'; Detail = 'File báo giá từ 2-3 Forwarder hoặc hãng tàu.' },
    @{ Field = 'Chi tiết lô hàng & Tuyến đường'; Detail = 'POL, POD, loại container (20DC/40HC) hoặc trọng lượng/CBM (LCL/Air), điều kiện Incoterms.' },
    @{ Field = 'Yêu cầu đặc biệt'; Detail = 'Số ngày Free Time DEM/DET cần thiết, lịch tàu (Direct hay Transit), dịch vụ hải quan và trucking đi kèm.' },
    @{ Field = 'Ngân sách & Tần suất vận chuyển'; Detail = 'Mức giá mục tiêu và sản lượng dự kiến theo tháng/quý để đàm phán giá hợp đồng.' }
)
$Checklist = @(
    'Bảng so sánh báo giá chuẩn hóa (Normalized Quote Comparison Matrix) giữa các Forwarder.',
    'Danh sách các phụ phí Local Charges cần hỏi rõ trước khi đặt Booking.',
    'Công thức tính Chargeable Weight (Air) và Revenue Ton (LCL) kiểm tra Debit Note.',
    'Checklist đánh giá năng lực và điều khoản thanh toán với Forwarder.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Đối chiếu báo giá cước tàu, Local Charges và lựa chọn Forwarder'
            Category = 'Xuất Nhập Khẩu, Hải quan & Logistics'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
