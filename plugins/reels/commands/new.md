---
description: Create a new reel folder (input / work / output) and a brief to fill in
argument-hint: <reel-name>
---

Create a new reel workspace named `$ARGUMENTS` (lowercase, words joined with hyphens; ask for a name if it is empty).

1. Create:
   ```
   ~/Movies/LoukriStudio/<name>/input/clips/
   ~/Movies/LoukriStudio/<name>/work/
   ~/Movies/LoukriStudio/<name>/output/
   ```
2. Write `input/brief.md` with these headings and one-line hints, for the user to fill in:
   `Song` (title or "pick one"), `Who is in it` (names to show on screen, if any), `Theme or occasion`,
   `Reference reel` (link, style only), `Must include`, `Avoid` (words, fonts, colours, shots), `Length` (default 15–30 s), `Post to`.
3. Run `open ~/Movies/LoukriStudio/<name>/input/clips` so Finder opens the folder.
4. Tell the user: drop the phone clips and photos into `clips/`, fill in `brief.md` (optional), then run `/reels:make <name>`.
