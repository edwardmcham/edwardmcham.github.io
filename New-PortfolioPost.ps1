<#
.SYNOPSIS
    Scaffolds a new portfolio project: prompts for a title, type and
    tools, writes a Markdown file with front matter to
    docs/portfolio/posts/, then opens it in VS Code.

.NOTES
    The filename comes from the title, and it becomes the page address:
    "My API Guide" is saved as my-api-guide.md and opens at
    /portfolio/my-api-guide/.

    New projects start as Coming Soon. The comments in the new file say
    what to change when the project is finished.
#>

$folder = "docs\portfolio\posts"

# Title: ask again if it is blank or another project uses it.
. "$PSScriptRoot\tools\post-titles.ps1"
$title = Read-NewTitle "Project title" $folder
$filePath = "$folder\$(ConvertTo-Slug $title).md"

# Capitalize the first letter of each word and leave the rest alone, so
# names such as API and MadCap keep their own capitals.
function ConvertTo-TitleCase($text) {
    $text -creplace '(?<!\S)\p{Ll}', { $_.Value.ToUpper() }
}

# Like Read-Host, but TAB fills in the first choice that starts with the
# typed letters. Press TAB again for the next match.
function Read-WithTab($prompt, $choices) {
    $text = $typed = ''
    $tabs = 0
    [Console]::Write("${prompt}: ")
    while ($true) {
        $key = [Console]::ReadKey($true)
        $oldLength = $text.Length

        if ($key.Key -eq 'Enter') {
            [Console]::WriteLine()
            return $text.Trim()
        } elseif ($key.Key -eq 'Tab') {
            $found = @($choices | Where-Object { $_.StartsWith($typed, 'OrdinalIgnoreCase') })
            if ($found) { $text = $found[$tabs++ % $found.Count] }
        } else {
            if ($key.Key -eq 'Backspace') {
                $text = $text -replace '.$', ''
            } elseif (-not [char]::IsControl($key.KeyChar)) {
                $text += $key.KeyChar
            }
            $typed = $text
            $tabs = 0
        }

        # Redraw: step back over the old text, erase it, write the new text.
        $back = "`b" * $oldLength
        [Console]::Write($back + (' ' * $oldLength) + $back + $text)
    }
}

# Type: offer the names under [project.extra.portfolio_types].
$knownTypes = @(Select-String -Path "zensical.toml" -Pattern '^"[^"]+" = \{ name = "([^"]+)"' |
    ForEach-Object { $_.Matches[0].Groups[1].Value })
Write-Host "Types in use: $($knownTypes -join ', ')"

# Ask before adding a new type, so a typing mistake can't create one.
$type = $null
while (-not $type) {
    $answer = Read-WithTab "Type (press TAB to complete)" $knownTypes
    if (-not $answer) { continue }

    # -eq ignores case, so "api documentation" finds "API Documentation".
    $type = $knownTypes | Where-Object { $_ -eq $answer } | ForEach-Object { ConvertTo-TitleCase $_ }
    if (-not $type -and (Read-Host "'$answer' is a new type. Add it? (y/n)") -eq 'y') {
        $type = ConvertTo-TitleCase $answer
        Write-Host "It gets a plain file icon. To choose one, add this under [project.extra.portfolio_types] in zensical.toml:" -ForegroundColor Yellow
        Write-Host "`"$($type.ToLower())`" = { name = `"$type`", icon = `"file-text`" }"
    }
}

# Tools in your other projects, so "madcap flare" becomes "MadCap Flare".
$knownTools = Select-String -Path "$folder\*.md" -Pattern "^  - '?(?!name:)(.+?)'?$" |
    ForEach-Object { $_.Matches[0].Groups[1].Value }

# Tools: split at the commas, drop spaces and blanks, fix the capitals,
# then sort and drop repeats.
do {
    $tools = @((Read-Host "Tools, separated by commas") -split ',' |
        ForEach-Object { $_.Trim() } | Where-Object { $_ } | ForEach-Object {
            $tool = $_
            $known = $knownTools | Where-Object { $_ -eq $tool } | Select-Object -First 1
            ConvertTo-TitleCase ($known ?? $tool)
        } | Sort-Object -Unique)
} until ($tools)

# Put text in single quotes, so a colon or # can't break the build.
function Quote($text) { "'" + ($text -replace "'", "''") + "'" }
$newLine = [Environment]::NewLine
$toolLines = ($tools | ForEach-Object { "  - $(Quote $_)" }) -join $newLine

$content = @"
---
template: project.html
title: $(Quote $title)
date: $(Get-Date -Format 'yyyy-MM-dd')
description: 'Describe the project in one sentence.'
type: $(Quote $type)
tools:
$toolLines
status: Coming Soon
icon: lucide/calendar-clock
# Work has started: use "status: In Progress" and "icon: lucide/pencil".
# Finished: delete status and icon, set date to the finish date, and
# remove the # from the lines below. Keep the spaces that follow it.
#image: assets/images/hero/your-image.webp
#outputs:
#  - name: PDF
#    url: https://example.com/your-file.pdf
---

## Overview

Write the introduction here.

## Next section

Write more here, or delete this section.
"@

# WriteAllText saves UTF-8 without a hidden mark at the start, which
# would stop main.py from finding the front matter.
[System.IO.File]::WriteAllText("$PWD\$filePath", $content + $newLine)
Write-Host "Created $filePath. Replace the description before you publish."
code $filePath