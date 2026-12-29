---
name: reel-insights
description: Read the Instagram insights of a posted reel and turn them into better edits. Use when the user shares insight screenshots or numbers (skip rate, watch time, the "How long people watched your reel" graph, shares, sources of views), asks why people leave or why a reel did or did not get views, wants stronger first seconds, or wants the next reel to learn from the last ones. Reads the watch graph from a screenshot, shows what was on screen when people left, and saves the lessons for the next edit.
---

# Reel insights

Insights in, better edit out. The numbers say *when* people leave. The finished video says *what they were looking at*. This skill puts the two side by side.

| Script | What it does |
|---|---|
| `scripts/watch_curve.py` | Reads the watch graph from a screenshot: percent still watching, second by second |
| `scripts/watch_map.py` | One picture per second with how many people were still there; names the opening, and after the first 3 seconds the stretch that lost people and the one that held them |
| `scripts/selftest.py` | Checks both on made-up data. Run it after changing them |

They need FFmpeg and Python 3, nothing else.

## Folders

Insights are private. Keep the files on the user's Mac, never in a repo:

```
~/Movies/LoukriStudio/insights/
  lessons.md                 what this user's viewers stay for and leave at
  <reel-name>/screens/       the screenshots
  <reel-name>/numbers.json   what they say
  <reel-name>/curve.csv, check.jpg, map.jpg
```

## Workflow

1. **Collect.** You need the insight screenshots and the finished video (`<reel-name>/output/`, or ask for the file). Make the folder (`mkdir -p ~/Movies/LoukriStudio/insights/<reel-name>/screens`) and copy the screenshots into it, the watch graph as `graph.png`.
   - The watch graph must be fully visible, from the 100% line down to the time under it, with no bar of the app over it. The first seconds matter most, and they are the part a half-scrolled screenshot hides. If it is cut off, ask for one more.
   - Useful too: "What impacts your views", "Top sources of views", followers and non-followers, average watch time.
   - Note how long ago the reel was posted and whether it was boosted.
2. **Write down the numbers** in `numbers.json`, exactly as shown. Leave out what you cannot see; never fill a gap with a guess.
3. **Read the graph.** Run both scripts from the reel's insights folder; `<skill>` is the folder this file is in.
   ```bash
   cd ~/Movies/LoukriStudio/insights/<reel-name>
   python3 <skill>/scripts/watch_curve.py screens/graph.png --length 0:24 --out curve.csv --check check.jpg
   ```
   `--length` is the time at the right end of the graph. Open `check.jpg`: the red points must sit on the line, and the blue frame must run along the 100% line, the 0% line and the two ends of the graph. If the frame is off, the numbers are wrong even when the points fit. Seconds that something covers are left out of the file and named.
   If the script asks for corners, read them off the screenshot and pass `--graph` (with `--seen-width` if you saw the picture smaller than it is). Is the 100% line hidden? Its row is 2 × the row of 50% minus the row of 0%; it may be negative. On the same phone the graph is equally tall in every screenshot, so another reel's screenshot helps too.
4. **Map it.**
   ```bash
   python3 <skill>/scripts/watch_map.py ../../<reel-name>/output/<final>.mp4 curve.csv --out map.jpg --cuts 3.2,6.5,9.8
   ```
   Take `--cuts` from the cut plan or the Edits timeline; without it the script finds hard cuts by itself, but not dissolves or cuts between two similar pictures. Use the version that was posted. Open `map.jpg` and look at the pictures in the stretch that lost people, and just before it. For a phone, a part of it reads better: `--from 5 --to 12 --columns 4`.
5. **Read it** with `references/reading-insights.md`: what each number really means, what is normal, and which edit each pattern asks for.
6. **Tell the user**, in this order and in a few short lines:
   - what already works, so that it stays
   - where people leave and what is on screen at that moment
   - one to three changes, each with its second
   - how sure you are

   Show `map.jpg`; it explains more than the numbers. A posted reel cannot be re-cut in place, so changes go into the next reel or a new version. Show the plan and wait for an OK before editing a version the user already approved.
7. **Keep the lesson.** Add one line to `lessons.md`, or raise the count of a line that is already there. `/reels:make` reads this file before it plans the next cut.

`numbers.json`, with made-up values:
```json
{"reel": "cafe-launch", "length": 24, "hours_after_posting": 48, "boosted": false,
 "views": 5400, "skip_rate": 41.0, "share_rate": 0.4, "like_rate": 3.1, "save_rate": 0.6,
 "average_watch_time": 7.9, "non_followers": 88.0, "sources": {"reels_tab": 70.2, "explore": 14.8}}
```

`lessons.md`, with made-up lines:
```markdown
- [3 reels] Stay for: close-ups of the pour (5% leave per second, usual is 9%)
- [2 reels] Leave at: anyone talking before the food is shown
- [1 reel, a hint] Leave at: the long pan over the empty tables at second 9
```

## Rules

- **Skip rate is only about the first 3 seconds.** It says nothing about second 10. Use the graph for that.
- **Compare with the user's own last reels first**, then with outside averages.
- **One reel is a hint, not a rule.** Say "in this reel". Call it a lesson once two or three reels show it.
- **Paid views** mix with the others and behave differently. If a reel was boosted, say so next to every number.
- **People leaving at a shot does not prove the shot is bad.** It may be too long, come too late, or follow the moment they came for. Look at the seconds before it.
- **The user's favourite shot may be the one that loses people.** Say it kindly, with the number, and offer a shorter version before suggesting to drop it.
- **Private stays private.** No numbers, screenshots, names or commenters in commits, web searches or examples. If the user asks: the files stay on their Mac, and Claude reads what they show it, as with any other file.
