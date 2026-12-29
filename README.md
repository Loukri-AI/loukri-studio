<p align="center">
  <img src="assets/hero.png" alt="Loukri AI Studio: raw phone footage in, a beat-synced, verified reel out" width="100%" />
</p>

<h3 align="center">Your clips in. A scroll-stopping Instagram Reel out.</h3>

<p align="center">
  Loukri AI Studio is a set of <b>Claude Code</b> plugins that edit Reels for you inside<br/>
  <b>Edits by Instagram</b>, add motion graphics with <b>Hyperframes</b>, and check every frame before you post.
</p>

<p align="center">
  <a href="https://edits.instagram.com/desktop/"><img alt="Works with Edits for Mac" src="https://img.shields.io/badge/works%20with-Edits%20for%20Mac-ffd60a?style=for-the-badge&labelColor=111111"></a>
  <a href="https://claude.com/claude-code"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-e11d2e?style=for-the-badge&labelColor=111111"></a>
  <a href="LICENSE"><img alt="Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-555?style=for-the-badge&labelColor=111111"></a>
</p>

<p align="center">
  <a href="#-start-here-edits--claude-10-minutes">Start here</a> ·
  <a href="#-make-your-first-reel">First reel</a> ·
  <a href="#-edits-only-vs-edits--hyperframes">Edits vs Hyperframes</a> ·
  <a href="#-folder-layout">Folders</a> ·
  <a href="#-example-prompts">Examples</a> ·
  <a href="#-faq">FAQ</a>
</p>

---

## ✨ What you get

<table>
<tr>
<td width="36%" align="center"><img src="assets/demo.gif" alt="Level-Up template demo" width="270" /></td>
<td>

**Tell Claude what you want, in plain words.** It does the editor's job:

- 🎞 **Picks the best moments** from your clips and skips anything where someone is talking.
- 🎵 **Cuts on the beat**: it maps the song so the big moment lands on the drop.
- ✂️ **Builds the edit in Edits**: cuts, slow-mo, freeze frames, text behind the subject, licensed music, sound effects.
- 🎮 **Adds motion graphics**: game HUDs, progress bars, item cards and end cards, rendered in 4K with Hyperframes.
- ✅ **Checks every export** before you see it: key frames, faces not covered, audio present.
- 📝 **Writes the post**: caption, the 5 best hashtags, and a posting checklist.
- 📈 **Learns from your insights**: it shows what was on screen when people left, and uses that in the next edit.

You keep full control: everything lands as a normal **Edits project** you can open and tweak by hand.

</td>
</tr>
</table>

<p align="center"><img src="assets/pipeline.png" alt="Brief, survey, map song, build, overlay, verify, deliver" width="100%" /></p>

---

## 🚀 Start here: Edits + Claude (10 minutes)

**Recommended for everyone starting with Instagram Reels.** Edits is Instagram's own free editor:
it has the licensed music library, posts straight to Instagram, and exports 4K with no watermark.
Loukri AI Studio drives it for you.

<p align="center"><img src="assets/setup.png" alt="Connect the Edits app to Claude in 3 steps" width="100%" /></p>

### 1. Install the tools

| You need | How |
|---|---|
| A Mac with Apple silicon (M1 or later) | Edits for desktop is Mac-only |
| **Edits for Mac** (free) | Download from **[edits.instagram.com/desktop](https://edits.instagram.com/desktop/)** → *Get Edits for Mac*, then sign in with Instagram |
| **Claude Code** | [claude.com/claude-code](https://claude.com/claude-code) |
| FFmpeg, Node 22.19+, Python 3 | `brew install ffmpeg node python` |

### 2. Connect Edits to Claude
1. Open **Edits** → **Settings** → **Automation**.
2. Switch on **Enable Automation Server**.
3. Use the copy button on the same tab (*"Add Edits to Claude Code"*), paste the command into **Terminal** and press Enter.
   It looks like `claude mcp add --transport http --scope user edits …` and already contains your access token.

> 🔒 Keep the access token private. Anyone with it can edit your projects while the server is on.
> Never paste it into a chat or commit it to a repo.

### 3. Install Loukri AI Studio
```bash
claude plugin marketplace add Loukri-AI/loukri-studio
claude plugin install reels@loukri-studio
```

### 4. Run the setup
Open Claude Code in any folder and type:
```
/reels:start
```
It checks your tools, confirms Edits is connected, installs Hyperframes, creates your
`~/Movies/LoukriStudio/` folder, asks three questions about your style, and makes your first reel with you.

---

## 🎬 Make your first reel

1. **Make a folder** for the reel: `/reels:new my-first-reel`. Finder opens `input/clips/`; drop your clips in.
2. **Make it**: `/reels:make my-first-reel upbeat song, slow-mo on the best moment`, or just ask in your own words:
   ```text
   Make a 15-second reel from ~/Movies/LoukriStudio/my-first-reel.
   Upbeat song from the Edits library, slow-mo on the best moment.
   ```
3. Claude shows you a **cut plan** (clip, seconds, beat) and builds it in Edits.
4. You get a **preview**. Say what to change ("hold the last shot longer", "the text covers my face") and it fixes it.
5. Run `/reels:deliver my-first-reel` for the 4K master, then `/reels:post my-first-reel` for the caption and hashtags.
   Post it **from Edits**, so the song stays linked.

---

## ⌨️ Slash commands

Every step is one command. You can also just describe what you want, and the `reels` skill takes over.

| Command | What it does | Example |
|---|---|---|
| `/reels:start` | One-time setup: tools, Edits connection, folders, your style | `/reels:start` |
| `/reels:new` | Creates a reel folder (`input/` `work/` `output/`) and a brief, and opens it in Finder | `/reels:new beach-day` |
| `/reels:make` | Clips → cut plan → edit in Edits → checked preview | `/reels:make beach-day slow-mo on the jump` |
| `/reels:hud` | Adds the Hyperframes game HUD on top, in 4K | `/reels:hud beach-day LEVEL 25, name SAM` |
| `/reels:check` | Frame-by-frame check: audio, text, faces, flashes, beat | `/reels:check beach-day` |
| `/reels:deliver` | 4K master + phone preview (+ iCloud copy) | `/reels:deliver beach-day` |
| `/reels:post` | Instagram post: 3 captions, **5 hashtags researched live**, cover frame, who to tag, checklist | `/reels:post beach-day travel` |
| `/reels:insights` | Your insight screenshots → where people leave, what they saw then, what to change | `/reels:insights beach-day` |

A typical run: `/reels:new` → drop clips → `/reels:make` → tweak by chatting → `/reels:hud` (optional) → `/reels:deliver` → `/reels:post` → a day or two later `/reels:insights`.

---

## 📖 Every skill, explained

### 🧠 The `reels` skill (works without any command)

This is the editor behind every command. It holds the workflow, the taste rules, the Edits recipes, the Hyperframes layout rules and the posting rules. Claude loads it **automatically** whenever you talk about a reel, so plain English works too:

```text
Make a 20-second reel from ~/Movies/LoukriStudio/goa-trip, beat-synced, no text on faces.
Cut the boring parts out of this clip and make it punchy.
Add a level-up game HUD to my reel, name SAM, level 24 to 25.
```

The rules it follows on every reel:
- **Only the action.** No standing, waiting or talking shots.
- **Cuts on the beat**, with a slow-mo hold on the big moment.
- **Text stays off faces and bodies**: one font, one colour, one line.
- **Never alters faces with AI**, and doesn't spend paid AI credits unless you ask.
- **Checks before you see anything**: audio present, no flash frames, no cropped feet.
- **4K master** at the end.

The commands below are shortcuts into this skill, one per step.

<details open>
<summary><b>⚙️ <code>/reels:start</code>: one-time setup</b></summary>

**When:** the first time, on each Mac.
**What it does:**
- Checks FFmpeg, Node 22.19+ and Python, giving one install command for anything missing.
- Checks the Edits app is installed (with the download link if not) and connected to Claude.
- Checks Hyperframes works.
- Creates `~/Movies/LoukriStudio/`.
- Asks 3 quick taste questions (who's in your reels, what to avoid, where you post) and remembers the answers.
- Walks you through a 15-second first reel.

**You get:** a ✅/❌ checklist with the fix for every ❌.

```text
/reels:start
```
</details>

<details open>
<summary><b>📁 <code>/reels:new &lt;name&gt;</code>: start a reel</b></summary>

**When:** every new reel.
**What it does:** creates the folder below and opens `clips/` in Finder so you can drop your phone videos and photos in.
```
~/Movies/LoukriStudio/beach-day/
├── input/clips/     ← your videos and photos
├── input/brief.md   ← optional: song, names, theme, must-include, avoid, length
├── work/            ← Claude's working files
└── output/          ← finished reel, preview, post
```
**Examples:**
```text
/reels:new beach-day
/reels:new sams-birthday
/reels:new cafe-launch-promo
```
</details>

<details open>
<summary><b>🎬 <code>/reels:make &lt;name&gt; [direction]</code>: edit the reel</b></summary>

**When:** your clips are in the folder.
**What it does:**
1. Watches every clip.
2. Finds the song's beats and drops.
3. Shows you a **cut plan** (which clip, which seconds, which beat) and waits for your OK.
4. Builds the project in Edits, checks it, and gives you `output/<name>_preview.mp4`.

Then you tweak it by just chatting.

**Examples:**
```text
/reels:make beach-day
/reels:make beach-day upbeat song, slow-mo when she jumps into the water
/reels:make sams-birthday 30 seconds, end on the candle blow, Hall of Fame by The Script
/reels:make cafe-launch-promo fast cuts, show the coffee pour first, no people's faces
```
**Then fix by chatting:** "hold the last shot longer", "swap clip 3 for the sunset", "the text covers my face".
</details>

<details open>
<summary><b>🎮 <code>/reels:hud &lt;name&gt; [text]</code>: add the game HUD</b></summary>

**When:** you want the "Level up" game look: a top bar with name and level, item cards that pop as each thing happens, an unlock burst and an end player card.
**What it does:**
- Fills in the 4K Hyperframes template from your words and lines it up with your clip timings.
- Renders it as a transparent overlay and puts it on top in Edits.
- Exports a checked preview.

**Examples:**
```text
/reels:hud beach-day LEVEL 25, name SAM, items: sunglasses, surfboard, sunscreen
/reels:hud sams-birthday level 8 to 9, end title "LEVEL 9 UNLOCKED"
/reels:hud gym-day name MAYA, items: shoes, gloves, protein shake, end card stats PR 80kg
```
</details>

<details open>
<summary><b>🔍 <code>/reels:check &lt;name or file&gt;</code>: quality check</b></summary>

**When:** before you share anything. `/reels:make` and `/reels:deliver` run it for you.
**What it does:** takes snapshots at every cut and the big moment, then checks each one:
- the sound is there
- 4K size
- no white or black flash frames
- text on one line and off faces
- the big moment lands on the beat
- no cropped faces or feet

**You get:** pass or fail per item, each failure with the second it happens and the fix. Then it offers to apply the fixes.

```text
/reels:check beach-day
/reels:check ~/Downloads/my_old_reel.mp4
```
</details>

<details open>
<summary><b>📦 <code>/reels:deliver &lt;name&gt; [icloud-folder]</code>: final export</b></summary>

**When:** you're happy with the preview.
**What it does:**
1. Exports the **4K master** (2160×3840, 60 fps, high quality).
2. Checks it.
3. Makes a small phone preview.
4. Optionally copies both to iCloud Drive so they're on your phone.

**Examples:**
```text
/reels:deliver beach-day
/reels:deliver sams-birthday Reels/2026
```
**You get:** `output/beach-day_4K.mp4` and `output/beach-day_preview.mp4`.
</details>

<details open>
<summary><b>📣 <code>/reels:post &lt;name&gt; [niche]</code>: the Instagram post</b></summary>

**When:** the reel is done and you're ready to post.
**What it does:**
- **Watches the reel** to find the hook, the big moment and the song.
- **Researches hashtags live** on the web for your niche this month, and picks **exactly 5**, which is Instagram's limit now. It tells you which came from research.
- **Writes 3 captions** (warm, playful, punchy), each ending with a comment prompt.
- **Saves the best frame** as `cover.jpg`.
- **Suggests who to tag**: brands on screen, the song's artist, a venue or coach, plus one collab account to reach their followers.
- **Gives you a posting checklist:** post from Edits so the song stays linked, the best time to post, Stories, replying in the first hour.
- **Writes 8–10 tags** for TikTok and YouTube Shorts.

**Examples:**
```text
/reels:post beach-day travel
/reels:post sams-birthday kids birthday party
/reels:post cafe-launch-promo hyderabad cafe
```
**You get:** `output/post.md` (also printed, ready to copy) and `output/cover.jpg`:
```markdown
## Captions
1. Salt water, zero plans 🌊 Where should we go next?
2. ...
## Hashtags (Instagram, 5)
#goatravel #beachreels #indiatravel #weekendvibes #reels
## Cover
output/cover.jpg (frame at 0:07.4, the jump)
## Tag & collab
@goatourism · collab: @friend_handle
## Checklist
...
```
</details>

<details open>
<summary><b>📈 <code>/reels:insights &lt;name&gt; [screenshots]</code>: learn from your viewers</b></summary>

**When:** a day or two after posting. Take two screenshots of the reel's insights: *What impacts your views*, and *How long people watched your reel* with the whole graph visible.
**What it does:**
- **Reads the watch graph** from the screenshot, second by second.
- **Puts it next to your video**, so you see what was on screen when people left, and what made them stay.
- **Explains the numbers** in plain words, with the official meaning and what is normal. For example: skip rate is only about the first 3 seconds.
- **Suggests one to three changes**, each with its second.
- **Remembers the lesson** in `insights/lessons.md`. The next `/reels:make` reads it.

<p align="center"><img src="assets/insights.jpg" alt="One picture per second with how many viewers were still there. At seconds 6 and 7 the numbers turn red: people leave" width="80%" /></p>
<p align="center"><sub>Made-up numbers on the drawn demo reel. Under every second: how many viewers are still there, and how many of them leave before the next one. Here people leave while the candle is on screen: that shot is held too long.</sub></p>

**Examples:**
```text
/reels:insights beach-day
/reels:insights beach-day why do people leave after 5 seconds?
```
**You get:** `map.jpg` (the sheet above) and a short plan. The files are saved only on your Mac, never in this repo. Claude reads them to answer you, like anything else you show it.
</details>

---

## 🆚 Edits only vs Edits + Hyperframes

<p align="center"><img src="assets/compare.png" alt="Same project with and without the Hyperframes overlay" width="100%" /></p>

| | **Edits only** | **Edits + Hyperframes** |
|---|---|---|
| Good for | Everyday reels, vlogs, quick posts | "Wow" reels: birthdays, sports, launches, glow-ups |
| What it adds | Cuts, music, transitions, slow-mo, Edits text, cutouts | Everything on the left, **plus** animated HUDs, progress bars, item cards, kinetic titles, end cards |
| How | Claude edits your project through the Edits automation server | [Hyperframes](https://github.com/heygen-com/hyperframes) renders the graphics as a **transparent 4K layer**; Claude drops it on top in Edits |
| Extra setup | none | Node 22.19+ and FFmpeg (installed by `/reels:start`) |
| Still editable in Edits? | ✅ | ✅ The overlay is one clip you can move, trim or delete |

You don't have to choose up front. Ask for the plain reel first, then say *"add the game HUD"*.

---

## 📁 Folder layout

One folder per reel inside `~/Movies/LoukriStudio/`. Edits can read from `~/Movies`, which keeps imports simple.

```text
~/Movies/LoukriStudio/
├── insights/                     ← what your viewers taught you (never in this repo)
│   ├── lessons.md                ← read before every new edit
│   └── my-first-reel/            ← screenshots, numbers, map.jpg
└── my-first-reel/
    ├── input/                    ← YOU put things here
    │   ├── clips/                ← raw videos and photos from your phone
    │   ├── reference.txt         ← optional: link to a reel whose style you like
    │   └── brief.md              ← optional: song, names, theme, words to avoid
    ├── work/                     ← Claude's working files (safe to ignore)
    │   ├── strips/               ← frame strips of every clip
    │   ├── spec.json             ← the cut plan
    │   └── hud/                  ← the Hyperframes overlay project
    └── output/                   ← YOU take things from here
        ├── my-first-reel_4K.mp4
        ├── my-first-reel_preview.mp4
        ├── checks/               ← the contact sheets Claude reviewed
        └── post.md               ← caption + hashtags
```

The matching **Edits project** is named after the folder, so you can always open it in Edits and edit by hand.

---

## 💬 Example prompts

The `reels` skill turns on by itself whenever you ask for a reel. Just talk:

| You say | What happens |
|---|---|
| `Make a reel from ~/Movies/LoukriStudio/beach-day` | Survey, cut plan, edit in Edits, preview |
| `Copy the editing style of this reel: https://www.instagram.com/reel/…` | Matches its pacing, transitions and text style (not its words) |
| `Level-up reel: shades, bottle, racket, then she blows the candle. Song: Hall of Fame.` | Builds the Level-Up template, with the big moment on the chorus |
| `Add the game HUD and give me the 4K` | Renders the Hyperframes overlay and exports 4K |
| `The text is covering her face` / `hold the last shot longer` | Fixes it and re-checks every frame |
| `Write the post` | Caption plus the 5 best hashtags (Instagram's limit) and a posting checklist |
| `Here are my insights. Why do people leave?` | Finds the seconds that lose people and what to change |

---

## 🧪 Try the demo (no Edits needed)

See the Hyperframes graphics work before connecting anything. This renders the Level-Up HUD over
four illustrated scenes, with no media files and no accounts:

```bash
git clone https://github.com/Loukri-AI/loukri-studio
cd loukri-studio/examples/level-up-demo
npx hyperframes@latest render -o renders/demo.mp4
```

Change the `CONFIG` block in `index.html` (name, levels, items, timings) and render again.
More in [`examples/level-up-demo`](examples/level-up-demo/README.md).

---

## 🧩 What's inside

<details>
<summary><b>Repo structure</b></summary>

```text
.claude-plugin/marketplace.json       the Loukri AI Studio marketplace
plugins/reels/                        🎬 Reels division
├── commands/                         /reels:start · new · make · hud · check · deliver · post · insights
├── skills/reel-insights/             📈 from insight screenshots to edits
│   ├── SKILL.md
│   ├── references/reading-insights.md    what each number means, with sources
│   └── scripts/
│       ├── watch_curve.py            reads the watch graph from a screenshot
│       ├── watch_map.py              one picture per second + who was still watching
│       └── selftest.py               checks both on made-up data
└── skills/reels/
    ├── SKILL.md                      the workflow Claude follows
    ├── references/
    │   ├── taste.md                  editing rules learned from real client feedback
    │   ├── edits-recipes.md          Edits automation calls that work
    │   ├── hyperframes.md            rendering overlays + safe screen areas
    │   └── post.md                   caption, 5-hashtag rule, reach checklist
    ├── scripts/
    │   ├── edits_mcp.py              Edits connector (reads your token from your Claude config)
    │   ├── scan_footage.py           frame strips + voice-band scan per clip
    │   ├── song_map.py               loudness map of a library song
    │   ├── build_level_up.py         builds the Level-Up reel in Edits from one JSON spec
    │   ├── render_overlay.sh         Hyperframes → transparent 4K overlay
    │   ├── verify_export.sh          contact sheet, snapshots, audio check
    │   └── deliver.sh                phone preview + iCloud copy
    └── templates/level-up/           example spec + the 4K game-HUD composition
examples/level-up-demo/               the no-Edits demo above
assets/                               README images (+ src/ HTML they're rendered from)
```
</details>

<details>
<summary><b>The editing rules it follows</b> (from <code>taste.md</code>)</summary>

- Cut to the action, no waiting; once the item is on, hold it in 0.5x slow-mo.
- Big moment order: pause → the action happens → *then* the confetti.
- Nothing over faces or bodies; clear the screen for the emotional peak.
- One font, one colour, one line of text; no emoji icon rows.
- No white-flash transitions; music ends exactly with the video.
- 4K masters, always.
</details>

---

## 🛠 Make it yours

The editing rules here are a starting point, not a law. Fork the repo and change what you like:

| To change | Edit |
|---|---|
| Editing taste: pacing, text, effects | `plugins/reels/skills/reels/references/taste.md` |
| Captions and hashtags | `plugins/reels/skills/reels/references/post.md` |
| How insights are read | `plugins/reels/skills/reel-insights/references/reading-insights.md` |
| What a command does | `plugins/reels/commands/<command>.md` |
| Add a skill | a new folder with a `SKILL.md` in `plugins/reels/skills/` |

Check your copy, then try it:
```bash
claude plugin validate plugins/reels
python3 plugins/reels/skills/reel-insights/scripts/selftest.py
claude --plugin-dir plugins/reels
```
The last line starts Claude Code with your copy, for that session only. If you installed the plugin from GitHub, your copy takes its place until you quit.

Pull requests are welcome. Keep personal things out of them: names, faces, clips, songs, insight numbers and tokens. Those belong in `~/Movies/LoukriStudio/` on your own Mac.

---

## 🗺 Roadmap

| | |
|---|---|
| ✅ **Now** | Reels with Edits · Level-Up template · game HUD · verification · posting help · insights |
| 🔜 **Next** | More Reels templates (meme format, POV walk, party montage) · **no-Edits mode** (whole reel with Hyperframes + FFmpeg, also for Windows/Linux) |
| 🧭 **Later** | 🖼 Thumbnails division · 📣 Ads division |

---

## ❓ FAQ

**Is Edits free?** Yes. Edits for Mac is a free download from [edits.instagram.com/desktop](https://edits.instagram.com/desktop/) and needs an Instagram account.

**Windows or Intel Mac?** Edits for desktop needs a Mac with Apple silicon. The coming no-Edits mode will run anywhere Node and FFmpeg do.

**Where is my token stored?** In your own Claude Code config, put there by the command Edits gives you. This repo never contains or sends it.

**Does it cost anything to run?** No. Optional AI hero shots (e.g. Higgsfield) only run if you ask, and Claude shows the price first.

**Music rights?** Songs come from the Edits library in your own account and stay attached when you post from Edits. No music is shipped here.

---

## 🙏 Credits

- [Hyperframes](https://github.com/heygen-com/hyperframes) by HeyGen (Apache-2.0), installed on demand.
- [GSAP](https://gsap.com), [Bungee](https://fonts.google.com/specimen/Bungee) and Rajdhani fonts.
- Edits is a trademark of Instagram (Meta). Loukri AI Studio is an independent project that works with it and is not affiliated with Meta.

<p align="center">
  <br/>
  <img src="assets/loukri-ai-badge.png" alt="Loukri AI" width="64" /><br/>
  <b>Made by <a href="https://loukriai.com">Loukri AI</a></b><br/>
  <sub>Apache-2.0 · Issues and ideas welcome</sub>
</p>
