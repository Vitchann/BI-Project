# Windows Excel desktop. The original workbook and comparison template stay unchanged.
[CmdletBinding()]
param([switch]$CheckOnly)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$source = Join-Path $root 'data\processed\olist.xlsx'
$template = Join-Path $PSScriptRoot 'BQ_Comparison.xlsx'
$target = Join-Path $PSScriptRoot 'olist_pivot.xlsx'
$report = Join-Path $PSScriptRoot 'BQ_Comparison_Pivot.xlsx'
$reference = Import-Csv -LiteralPath (Join-Path $PSScriptRoot 'checks\prepared_comparison.csv') -Encoding UTF8
$invariant = [System.Globalization.CultureInfo]::InvariantCulture
$definitions = [ordered]@{
    sales_brl = @('Sales BRL','=CALCULATE(SUM(Sales[price]),Sales[order_status]="delivered")','#,##0.00')
    orders = @('Orders','=CALCULATE(DISTINCTCOUNT(Sales[order_id]),Sales[order_status]="delivered")','#,##0')
    items = @('Items','=CALCULATE(COUNTROWS(Sales),Sales[order_status]="delivered")','#,##0')
    freight_brl = @('Freight BRL','=CALCULATE(SUM(Sales[freight_value]),Sales[order_status]="delivered")','#,##0.00')
    aov_brl = @('AOV BRL','=DIVIDE([Sales BRL],[Orders])','#,##0.00')
    eligible_orders = @('Eligible Orders','=CALCULATE([Orders],FILTER(ALL(Sales[delivery_outcome]),Sales[delivery_outcome]="Late" || Sales[delivery_outcome]="On time"))','#,##0')
    late_orders = @('Late Orders','=IF([Eligible Orders]>0,CALCULATE([Orders],Sales[delivery_outcome]="Late")+0,BLANK())','#,##0')
    late_rate_pct = @('Late Rate','=DIVIDE([Late Orders],[Eligible Orders])','0.00%')
}
# Fields are in display order. A blank sort key preserves chronological order.
$layout = @(
    @{id='BQ01'; field=''; metrics='sales_brl,orders,items'; sort=''; title='Delivered sales, orders and items'},
    @{id='BQ02'; field='year_month'; metrics='sales_brl,orders'; sort=''; title='Monthly sales and orders'},
    @{id='BQ03'; field='product_category_name_english'; metrics='sales_brl'; sort='sales_brl'; title='Top 10 categories by sales'},
    @{id='BQ04'; field='customer_state'; metrics='sales_brl'; sort='sales_brl'; title='Sales by customer state'},
    @{id='BQ05'; field='seller_id'; metrics='sales_brl'; sort='sales_brl'; title='Top 10 sellers by sales'},
    @{id='BQ06'; field='product_category_name_english'; metrics='items'; sort='items'; title='Items sold by category'},
    @{id='BQ07'; field='customer_state'; metrics='sales_brl,orders,aov_brl'; sort='aov_brl'; title='Average order value by state'},
    @{id='BQ08'; field='customer_state'; metrics='freight_brl'; sort='freight_brl'; title='Freight by customer state'},
    @{id='BQ09'; field='year_month'; metrics='late_orders,eligible_orders,late_rate_pct'; sort=''; title='Late delivery rate by purchase month'},
    @{id='BQ10'; field='customer_state'; metrics='late_orders,eligible_orders,late_rate_pct'; sort='late_rate_pct'; title='Late delivery rate by customer state'}
)
function Convert-ReferenceValue($Row) {
    $v = [double]::Parse($Row.excel_reference, $invariant)
    if ($Row.metric -eq 'late_rate_pct') { $v /= 100 }
    return $v
}
function Test-OlistValues($Expected, $Observed) {
    if ($Expected.Count -ne $Observed.Count) { throw "Unexpected number of measures. Expected $($Expected.Count), got $($Observed.Count)." }
    foreach ($r in $Expected) {
        $key = $r.member + '|' + $r.metric
        if (!$Observed.ContainsKey($key) -or $null -eq $Observed[$key]) { throw "Missing $key" }
        $limit = switch ($r.metric) {
            'late_rate_pct' { 0.00000001 }
            'aov_brl' { 0.000051 }
            default { 0.00001 }
        }
        if ([math]::Abs([double]$Observed[$key] - (Convert-ReferenceValue $r)) -gt $limit) {
            throw "Mismatch $key. Actual $($Observed[$key]), expected $(Convert-ReferenceValue $r)"
        }
    }
}
function Get-OlistPivotValues($Pivot,$Spec) {
    $body = $Pivot.DataBodyRange
    $metrics = $Spec.metrics.Split(',')
    if ($body.Columns.Count -ne $metrics.Count) { throw "Unexpected value fields in $($Spec.id)" }
    $values = @{}
    for ($i=1; $i -le $body.Rows.Count; $i++) {
        $group = 'delivered'
        if ($Spec.field) {
            $group = [string]$Pivot.Parent.Cells.Item($body.Row + $i - 1, $body.Column - 1).Text
        }
        for ($j=1; $j -le $metrics.Count; $j++) {
            $key = $group + '|' + $metrics[$j-1]
            if ($values.ContainsKey($key)) { throw "Duplicate pivot row $key" }
            $values[$key] = $body.Cells.Item($i,$j).Value2
        }
    }
    return $values
}
foreach ($file in @($source,$template)) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing $file" }
}
if ($reference.Count -ne 426) { throw 'Incomplete reference data.' }
foreach ($q in $layout) {
    $rows = @($reference | Where-Object { $_.bq -eq $q.id })
    if (!$rows.Count) { throw "Missing $($q.id)" }
    $testValues = @{}
    foreach ($r in $rows) {
        if (!$definitions.Contains($r.metric) -or $r.metric -notin $q.metrics.Split(',')) { throw "Unknown KPI $($r.metric)" }
        $n = [double]::Parse($r.ssis_csv,$invariant)
        if ($r.metric -eq 'late_rate_pct') { $n /= 100 }
        $testValues[$r.member + '|' + $r.metric] = $n
    }
    Test-OlistValues $rows $testValues
}
Write-Host 'Reference checks passed for 10 BQs and 426 values.'
if ($CheckOnly) { return }

foreach ($file in @($target,$report)) {
    if (Test-Path -LiteralPath $file) { throw "Already exists. Keep or rename this file before retrying: $file" }
}

$excel = $null
$book = $null
$comparison = $null
$stage = 'Connect to Excel Desktop'
try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.EnableEvents = $false
    $excel.ScreenUpdating = $false
    $excel.AutomationSecurity = 3
    $stage = 'Open a working copy'
    Copy-Item -LiteralPath $source -Destination $target -ErrorAction Stop
    $book = $excel.Workbooks.Open($target,0,$false)
    if ($book.ReadOnly) { throw 'Working copy is read-only.' }
    $ws = $book.Worksheets.Item('PreparedData')
    $last = $ws.Cells.Item($ws.Rows.Count,1).End(-4162).Row
    if ($last -ne 112651 -or $ws.Range('S1').Value2 -ne 'order_date' -or $ws.Range('U1').Value2 -ne 'delivery_outcome' -or $null -ne $ws.Range('V1').Value2) {
        throw 'PreparedData has an unexpected schema.'
    }
    $stage = 'Create linked Sales table'
    $ws.Range('V1').Value2 = 'year_month'
    $ws.Range("V2:V$last").FormulaR1C1 = '=TEXT(RC[-3],"yyyy-mm")'
    $ws.Range('V1').ColumnWidth = 16
    $ws.Calculate()
    $table = $ws.ListObjects.Add(1,$ws.Range("A1:V$last"),[Type]::Missing,1)
    $table.Name = 'Sales'
    $table.TableStyle = 'TableStyleLight9'
    $book.Save()
    $stage = 'Import Sales into Excel Data Model'
    $null = $book.Model.Initialize()
    $null = $book.Connections.Add2('WorksheetConnection_Sales','Olist order items',('WORKSHEET;'+$book.FullName),'Sales',7,$true,$false)
    $excel.CalculateUntilAsyncQueriesDone()
    $model = $book.Model
    $mt = $model.ModelTables.Item('Sales')
    if ($mt.RecordCount -ne 112650) { throw "Unexpected Model rows: $($mt.RecordCount)" }
    foreach ($key in $definitions.Keys) {
        $d = $definitions[$key]
        $stage = 'Create DAX ' + $d[0]
        $null = $model.ModelMeasures.Add($d[0],$mt,$d[1],$model.ModelFormatGeneral)
    }
    $stage = 'Create Data Model cache'
    $cache = $book.PivotCaches().Create(2,$book.Connections.Item('ThisWorkbookDataModel'),6)
    $result = @{}
    foreach ($q in $layout) {
        $code = $q.id
        Write-Host "Building $code"
        $stage = "$code - layout"
        $sheet = $book.Worksheets.Add([Type]::Missing,$book.Worksheets.Item($book.Worksheets.Count))
        $sheet.Name = $code
        $sheet.Range('B2').Value2 = $code + '   ' + $q.title
        $sheet.Range('B2').Font.Bold = $true
        $sheet.Range('B2').Font.Size = 15
        $sheet.Range('B3').Value2 = 'Delivered orders. Amounts in BRL.'
        $sheet.Range('A1').ColumnWidth = 3
        $sheet.Range('B1').ColumnWidth = 43
        $sheet.Range('C1:F1').ColumnWidth = 22
        $pt = $cache.CreatePivotTable($sheet.Range('B6'),('PT_'+$code))
        if (!$pt.PivotCache().OLAP) { throw 'The cache is not linked to the Data Model.' }
        $pt.ColumnGrand = $false
        $pt.RowGrand = $false
        $pt.HasAutoFormat = $false
        $pt.TableStyle2 = 'PivotStyleMedium9'
        if ($q.field) {
            $rowHierarchy = $pt.CubeFields.Item('[Sales].['+$q.field+']')
            $rowHierarchy.Orientation = 1
            $rowHierarchy.Position = 1
        }
        $fields = @{}
        foreach ($key in $q.metrics.Split(',')) {
            $d = $definitions[$key]
            $cf = $pt.CubeFields.Item('[Measures].['+$d[0]+']')
            $cf.Orientation = 4
            $df = $pt.DataFields.Item($pt.DataFields.Count)
            $df.NumberFormat = $d[2]
            $fields[$key] = $df
        }
        if ($q.sort) {
            $stage = "$code - ranking"
            $row = $pt.RowFields.Item(1)
            $measure = $fields[$q.sort]
            if ($code -in @('BQ03','BQ05')) {
                $null = $row.PivotFilters.Add(1,$measure,10)
            }
            $row.AutoSort(2,$measure.Name)
        }
        $stage = "$code - compare actual pivot results"
        $sheet.Range('B1').ColumnWidth = 43
        $excel.CalculateUntilAsyncQueriesDone()
        $values = Get-OlistPivotValues $pt $q
        $rows = @($reference | Where-Object { $_.bq -eq $code })
        Test-OlistValues $rows $values
        $result[$code] = $values
        $book.Save()
    }
    $stage = 'Save and reopen the ten PivotTables'
    $book.Worksheets.Item('BQ01').Activate()
    $book.Save()
    $book.Close($false)
    $book = $null
    $book = $excel.Workbooks.Open($target,0,$true)
    if ($book.Model.ModelMeasures.Count -lt 8) { throw 'Missing Data Model measures after reopening.' }
    foreach ($q in $layout) {
        $pt = $book.Worksheets.Item($q.id).PivotTables('PT_'+$q.id)
        $result[$q.id] = Get-OlistPivotValues $pt $q
        Test-OlistValues @($reference | Where-Object { $_.bq -eq $q.id }) $result[$q.id]
    }
    $stage = 'Fill a separate comparison workbook'
    $comparison = $excel.Workbooks.Open($template,0,$true)
    foreach ($q in $layout) {
        $sheet = $comparison.Worksheets.Item($q.id)
        $i = 7
        foreach ($r in @($reference | Where-Object { $_.bq -eq $q.id })) {
            if ($sheet.Cells.Item($i,2).Text -ne $r.member) { throw 'Reference order changed.' }
            $sheet.Cells.Item($i,7).Value2 = [double]$result[$q.id][$r.member+'|'+$r.metric]
            $i++
        }
    }
    $excel.CalculateFull()
    if ($comparison.Worksheets.Item(1).Range('F17').Value2 -ne 426 -or $comparison.Worksheets.Item(1).Range('K17').Value2 -ne 0) {
        throw 'Comparison totals failed.'
    }
    $comparison.SaveCopyAs($report)
    Write-Host "PASS. Created $target and $report"
} catch {
    throw "Stopped at $stage. A partial working copy, if present, is not a verified output. $($_.Exception.Message)"
} finally {
    if ($null -ne $comparison) { $comparison.Close($false) }
    if ($null -ne $book) { $book.Close($false) }
    if ($null -ne $excel) { $excel.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel) }
}
