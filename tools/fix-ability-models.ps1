param([string]$InputZip = "", [string]$OutputZip = "")
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$downloads = Join-Path $env:USERPROFILE 'Downloads'
if (-not $InputZip) {
  $v62 = Join-Path $downloads 'AnimeMultiverse_V6.2_1.21.11.zip'
  $v61 = Join-Path $downloads 'AnimeFusion_JJK_JoJo_FX_V6.1_1.21.11.zip'
  if (Test-Path -LiteralPath $v62) { $InputZip = $v62 }
  else {
    $InputZip = $v61
    if (-not (Test-Path -LiteralPath $v61)) {
      Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/PLSHQQ/ChatGP/main/AnimeFusion_JJK_JoJo_FX_V6.1_1.21.11.zip' -OutFile $v61
    }
    $expected = '41A92F6FFE9AD5B5773E7041AD8D40653B6B1073'
    if ((Get-FileHash -LiteralPath $v61 -Algorithm SHA1).Hash -ne $expected) { throw 'V6.1 SHA1 mismatch.' }
  }
}
$InputZip = (Resolve-Path -LiteralPath $InputZip).Path
if (-not $OutputZip) { $OutputZip = Join-Path (Split-Path -Parent $InputZip) 'AnimeMultiverse_VanillaAbilities_1.21.11.zip' }
$OutputZip = [System.IO.Path]::GetFullPath($OutputZip)
if ($InputZip -eq $OutputZip) { throw 'Input and output must be different files.' }
if (Test-Path -LiteralPath $OutputZip) { throw "Output already exists: $OutputZip" }
Copy-Item -LiteralPath $InputZip -Destination $OutputZip
$changed = 0
try {
  $zip = [System.IO.Compression.ZipFile]::Open($OutputZip, [System.IO.Compression.ZipArchiveMode]::Update)
  try {
    if (-not $zip.GetEntry('pack.mcmeta')) { throw 'Input is not a resource pack ZIP.' }
    $matches = @($zip.Entries | Where-Object { $_.FullName -match '^assets/anime/items/(technique|stand_skill|skill)/.+\.json$' })
    if ($matches.Count -eq 0) { throw 'No known ability item definitions found.' }
    foreach ($entry in $matches) {
      $name = $entry.FullName
      $icon = if ($name -match '^assets/anime/items/skill/') { 'paper' } else { 'blaze_rod' }
      $entry.Delete()
      $newEntry = $zip.CreateEntry($name,[System.IO.Compression.CompressionLevel]::Optimal)
      $writer = [System.IO.StreamWriter]::new($newEntry.Open(), [System.Text.UTF8Encoding]::new($false))
      try { $writer.Write('{"model":{"type":"minecraft:model","model":"minecraft:item/' + $icon + '"}}') } finally { $writer.Dispose() }
      $changed++
    }
  } finally { $zip.Dispose() }
  $verify = [System.IO.Compression.ZipFile]::OpenRead($OutputZip)
  try {
    foreach ($entry in $verify.Entries) {
      if ($entry.FullName -match '^assets/anime/items/(technique|stand_skill|skill)/.+\.json$') {
        $reader = [System.IO.StreamReader]::new($entry.Open())
        try { $model = $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
        if ($model.model.model -notin @('minecraft:item/paper','minecraft:item/blaze_rod')) { throw "Invalid replacement: $($entry.FullName)" }
      }
    }
  } finally { $verify.Dispose() }
} catch {
  Remove-Item -LiteralPath $OutputZip -Force -ErrorAction SilentlyContinue
  throw
}
Write-Host "Changed models: $changed"
Write-Host "Output: $OutputZip"
Write-Host "SHA1: $((Get-FileHash -LiteralPath $OutputZip -Algorithm SHA1).Hash.ToLowerInvariant())"
