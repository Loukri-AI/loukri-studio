# Reading reel insights

Checked against the sources below on 29 December 2026. Instagram changes its insights often: if a screen looks different, trust the screen, and check the official pages again.

## What the numbers mean

| In the app | What it is |
|---|---|
| **Skip rate** | Percent of views from people who skipped during the **first 3 seconds**. Lower is better. Meta calls it an estimate. [1] |
| **Share, like, save, repost, comment rate** | Percent of views that led to that action. [2] |
| **Average watch time** | All time played, replays included, divided by first plays. Replays push it up. [3] |
| **Views** | Times the reel started to play or replay. [3] Instagram counts ads as content in its views, so boosted views are most likely in there. [4] |
| **How long people watched** | The line always goes down. The flatter it is, the better the reel holds people. [5] One point per second. |
| **Sources, non-followers** | Mostly Reels tab and Explore = strangers. The reel has to work for someone who does not know you. |

"Lower" and "Higher" under a number seem to compare with the account's own recent reels (tap the ⓘ to check). Green is good news: for skip rate that is "Lower".

## What counts most for reach

The app lists six rates "in order of importance to reach": **skip, share, like, save, repost, comment** [2] (seen in the app in December 2026). Watch time is not on that list.

Adam Mosseri, head of Instagram, named watch time, likes and sends as the top three signals, with sends counting slightly more for people who do not follow you yet (January 2025) [6]. In autumn 2026 he again singled out sends per reach for reaching new people [7].

So three things matter: get past the first 3 seconds, hold people, and give them something to send.

## What is normal

Instagram publishes no official "good" value. These come from companies that measured many accounts, so use them only as a rough guide:

| | Typical | Measured on |
|---|---|---|
| Skip rate | 65.5% (1–5K followers), 60.5% (100K–1M) | 9.8 million reels of brands, January to June 2026 [8] |
| Average watch time | 8.5 s in one study, 4 s in another | [9] January and February 2026; [10] companies, second half of 2025 |
| Watch time as a share of the length | under 15 s: 66%, 15–30 s: 32%, 30–60 s: 22%, longer: 16% | 346 reels, mostly small and mid-size accounts [11] |
| Like rate | 3.3% in the middle, a quarter of reels above 5.3% | 297 reels [11] |

## From the graph to the edit

These are starting points from editing practice, not proven rules. Look at the pictures in `map.jpg` before you choose one.

| You see | It often means | Try |
|---|---|---|
| Skip rate worse than the user's other reels | The opening does not show what the reel is about | Open on the strongest moment: the face or the action already moving. No empty picture, no fade in. Words readable in the first frame |
| Good opening, then a steep fall | The first idea is over and the next one has not started: the joke ended, the question is answered | Bring the next new thing (a place, a move, a line) forward to the second where the fall starts |
| Fall starts in the middle of a long shot | The shot is longer than its idea | Cut at that second, or bring forward the moment people are waiting for |
| Fall right on a cut | The new shot does not belong there, or the cut feels like the end | Swap the shot. No black, fades or freezes before the real end |
| A stretch that held people | This is what they came for | More of it, and earlier |
| People stay, but nobody shares | Nice to watch, nothing to send | One line or moment that makes a viewer think of one particular friend |
| Hardly anyone reaches the end | Normal for longer reels | Nothing important in the last seconds; end where the story ends |

Every reel loses some people every second. `watch_map.py` prints that usual loss; only call a stretch bad when it is well above it. The first 3 seconds are steep in every reel, so they get their own line ("opening") and are not part of "left fastest".

## What the data does not back up

Say so when someone repeats these:

- **"Shorter reels get more reach."** Below 90 seconds, length hardly mattered in 2.7 million reels [12]. A shorter reel does hold a larger part of its length [11].
- **"Cut as fast as you can at the start."** Pacing had minimal impact on 10,110 Facebook reels, and slower starts did slightly better at 30 seconds [13]. Cut when a shot has said what it has to say.
- **"Make it loop."** In the same study loops helped up to 7 seconds, not longer reels [13].
- **"A share is worth five likes."** Some marketing blogs print such numbers. We found no statement from Instagram behind them, only that sends count slightly more than likes for people who do not follow you yet [6].

There is little public data on personal accounts or on single styles of reel, so the user's own `lessons.md` is worth more than any table here.

## Sources

1. [Meta for Developers: Instagram media insights](https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/)
2. In-app text, shown in [How To Get More Views, May 2026](https://www.howtogetmoreviews.com/post/instagram-just-dropped-their-algo-cheatsheet)
3. [Instagram Help Center: reel insights](https://help.instagram.com/202865988324236)
4. [Instagram Help Center: insights](https://help.instagram.com/788388387972460)
5. [Social Media Today, August 2025, quoting Instagram](https://www.socialmediatoday.com/news/instagram-adds-retention-insights-reels/758464/)
6. [Social Media Today, January 2025, quoting Adam Mosseri](https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-for-2025/738034/)
7. [Uppbeat, November 2026, on an interview with Adam Mosseri](https://uppbeat.io/blog/creator-news/whats-working-on-instagram-right-now-carousels-and-sends-says-adam-mosseri)
8. [Socialinsider: Instagram Reels statistics](https://www.socialinsider.io/blog/instagram-reels-statistics/)
9. [Metricool: Instagram study 2026](https://metricool.com/press-release-instagram-study-2026/)
10. [Dash Social: Instagram benchmarks](https://pages.dashsocial.com/hubfs/social-media-benchmark/2026/H1/instagram.pdf)
11. [HighViz: Instagram Reels report](https://www.highviz.io/instagram-reels-report/)
12. [Buffer: Instagram Reels length](https://buffer.com/resources/instagram-reels-length/)
13. [Emplifi: Facebook Reels data](https://emplifi.io/resources/facebook-reels-data/); sample size from [Social Media Today](https://www.socialmediatoday.com/news/human-speech-and-presence-help-drive-reels-engagement/815381/)
