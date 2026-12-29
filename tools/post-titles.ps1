<#
.SYNOPSIS
    Title functions shared by New-BlogPost.ps1 and New-PortfolioPost.ps1.
#>

# Turn a title into a URL-safe name: remove accents and apostrophes, make
# it lowercase, and turn everything except letters and numbers into single
# hyphens. "Bob's API Guide" becomes bobs-api-guide.
function ConvertTo-Slug($text) {
    $plain = $text.Normalize('FormD') -replace "[\p{M}'\u2019]", ''
    ($plain.ToLower() -replace '[^a-z0-9]+', '-').Trim('-')
}

# Return the title and file that already use $title, if any. Comparing
# slugs ignores capitals, accents and punctuation. Each file is checked
# twice: by its title line, and by its name without the time prefix.
function Find-Title($title, $folder) {
    $slug = ConvertTo-Slug $title
    foreach ($file in Get-ChildItem $folder -Filter *.md -Recurse) {
        $name = $file.BaseName -replace '^\d\d-\d\d-\d\d-', ''
        $line = Select-String -Path $file.FullName -Pattern '^title:(.*)' -List -Encoding utf8
        $used = if ($line) { $line.Matches[0].Groups[1].Value.Trim().Trim("'", '"') -replace "''", "'" } else { $name }
        if ($slug -in $name, (ConvertTo-Slug $used)) {
            return @{ Title = $used; Path = Resolve-Path $file.FullName -Relative }
        }
    }
}

# Ask for a title until it is usable and new.
function Read-NewTitle($prompt, $folder) {
    while ($true) {
        $title = (Read-Host $prompt).Trim()
        if (-not (ConvertTo-Slug $title)) {
            Write-Host "Please type a title with at least one letter (A to Z) or number." -ForegroundColor Yellow
            continue
        }
        $match = Find-Title $title $folder
        if (-not $match) { return $title }
        Write-Host "Sorry, that title is taken. You already have `"$($match.Title)`"" -ForegroundColor Yellow
        Write-Host "in $($match.Path). Please choose another title." -ForegroundColor Yellow
    }
}