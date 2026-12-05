# Maintenance only. Build in a new directory so a failed render cannot replace published files.
param([Parameter(Mandatory)][string]$Output, [string]$Python = "python")
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
if (Test-Path -LiteralPath $Output) { throw "Choose a new preview directory" }
$dir = (New-Item -ItemType Directory -Path $Output).FullName
$pages = New-Item -ItemType Directory -Path "$dir/pages"
$images = New-Item -ItemType Directory -Path "$dir/previews"
$items = @()
foreach ($folder in "styles","layouts") {
    foreach ($file in (Get-ChildItem "$root/assets/$folder/*.svg" | Sort-Object Name)) {
        $items += $file.BaseName
        Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $pages.FullName ("{0:000}.svg" -f $items.Count))
    }
}
& $Python "$PSScriptRoot/export.py" $pages.FullName "$dir/comparison.pptx"
if ($LASTEXITCODE) { throw "Comparison export failed" }
& $Python "$PSScriptRoot/export.py" "$root/assets/example" "$dir/sample.pptx"
if ($LASTEXITCODE) { throw "Sample export failed" }
$app = New-Object -ComObject PowerPoint.Application
foreach ($name in "comparison","sample") {
    $deck = $app.Presentations.Open("$dir/$name.pptx",$true,$false,$false)
    try {
        if ($name -eq "comparison") {
            for ($i=1; $i -le $items.Count; $i++) {
                $deck.Slides.Item($i).Export((Join-Path $images.FullName ($items[$i-1]+".png")),"PNG",1280,720)
            }
        }
        $deck.SaveAs("$dir/$name.pdf",32)
    } finally { $deck.Close() }
}
& $Python "$PSScriptRoot/contact_sheet.py" $dir
if ($LASTEXITCODE) { throw "Contact sheet failed" }
