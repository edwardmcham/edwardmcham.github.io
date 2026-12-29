<#
.SYNOPSIS
    Scaffolds a new blog post: prompts for a title, creates the dated
    folder (docs/blog/posts/YYYY/MM/DD/), writes a Markdown file with
    title + date front matter, then opens it in VS Code.

.NOTES
    Filenames use a time prefix (HH-mm-ss-slug.md) so more than one
    post can be created on the same day without colliding, while still
    sorting correctly by filename.

    Asks for a different title if any blog post, on any date, already
    uses it. Capitals and punctuation don't count as a difference.
#>

# Title: ask again if it is blank or another post uses it.
. "$PSScriptRoot\tools\post-titles.ps1"
$Title = Read-NewTitle "Blog post title" "docs\blog\posts"

# Build today's date/time and the target folder path
# (docs/blog/posts/YYYY/MM/DD/) from the current moment.
$now = Get-Date
$folder = "docs\blog\posts\$($now.ToString('yyyy'))\$($now.ToString('MM'))\$($now.ToString('dd'))"
New-Item -ItemType Directory -Path $folder -Force | Out-Null

# Start the filename with the time, so posts sort by when you wrote them.
$filePath = "$folder\$($now.ToString('HH-mm-ss'))-$(ConvertTo-Slug $Title).md"

# Front matter block every post needs. The blog plugin stops the build
# if a post has no date. The title goes in single quotes, so a colon in
# it can't break the build. Text above the "more" line shows on the
# Blog page; the rest shows only on the post's own page.
$safeTitle = $Title -replace "'", "''"
$frontMatter = @"
---
title: '$safeTitle'
date: $($now.ToString('yyyy-MM-dd HH:mm:ss'))
tags:
  - Blog
---

Write the introduction here.

<!-- more -->

Write the rest of the post here.
"@

Set-Content -Path $filePath -Value $frontMatter -Encoding UTF8
code $filePath