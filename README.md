# Footalysis

**See how a football team defends.** Footalysis detects players in a match video, maps them onto the pitch and measures the defending team: its shape, the space behind it, the gaps in the back line and who controls which part of the grass. Each number is drawn on the pitch and explained in one plain sentence.

**Site (private, needs a Netlify login):** https://footalysis.netlify.app

![Brazil vs Norway in Footalysis: Norway in a low block on the TV picture, with the ball carrier marked](readme.jpg)

## Presenting locally

Open `site/index.html` in a modern browser. The site uses local scripts, data and the video clips. Keep the folder together. No build or internet connection is required. Netlify uses the same `site` directory.

- **Brazil–Norway** is the front page. It opens the match on the TV picture, or on a 3D pitch. Choose a moment, then a measurement. Team shape stops at the annotated plays, long enough to read the note, and then plays on. Select Continue to skip ahead, or pause to stay. Auto cycle is on from the start and plays the six moments once through.
- **Video analysis** pairs the match footage with a synchronised pitch diagram. Original, Player positions and Tactical view switch layers without seeking. Auto cycle is on from the start: it plays the four clips once through and changes the measurement every eight seconds. Choose a measurement to keep it on screen. The layers control hides or shows the video graphics.
- On both pages, press Space to play or pause, the arrow keys to seek one second, or F to switch full screen. The speed menu goes from 0.25× to 2×. Reduced motion disables automatic playback.
- **Full matches** lets you move defenders and compare the model’s classification with the provider’s label.

## Keep this private

The Brazil–Norway page shows the TV picture under the graphics. The footage belongs to FIFA and its broadcasters, so this repository and the Netlify site must stay private. To open either one again, first take out `site/tv/` and `analysis-video/pictures/`, also from the history. The history also holds `site/analysis.mp4`, an earlier analysis video.

[`analysis-video/`](analysis-video) has the code and the measured positions behind the page, and can draw an analysis video in Norwegian. The fine-tuned detector is in `weights/players.pt`.

## Results

Video, tested on a match that was not used in training. Eight half-minutes, picked from the event list before any tracking was done:

| | Standard YOLO26m | Fine-tuned |
|---|---|---|
| Outfield players found | 90% | 90% |
| Reported players that are right, team included | 95% | 98% |
| Median position error | 1.1 m | 1.0 m |
| Same block as with the dataset's own positions | 92% | 94% |

The fine-tuned detector finds 98% of the players in pictures from two other unseen matches (AP50 0.98). So most of the loss probably happens later, in tracking and team sorting. That is the next thing to improve. The site shows the four best of the eight, where 99.7% are found. All eight are in `site/clips/results.json`.

Tactics, tested on 20 professional matches, always ones the network had not seen (96,729 frames):

| | Agrees with the provider's label |
|---|---|
| Network | 86% |
| A rule on average team height | 83% |
| Always answering "mid block" | 51% |

## How it works

1. **Find players.** YOLO26m, fine-tuned on 10,561 pictures from six university matches (5.2 hours on one A100), runs on overlapping tiles, five times a second, so far-away players keep their pixels.
2. **Pixels to metres.** A fisheye camera is fitted to the painted lines, plus a small correction because the panorama is stitched.
3. **Teams.** Tracks are grouped by the brightest part of the shirt. The two largest groups are the teams.
4. **Tactics.** A network with 7,299 parameters reads the ten outfield defenders. It was trained with position error and missing players added, because that is what video delivers.

## Run it

```bash
git clone https://github.com/Turtleflap/Football-tactics-analysis.git && cd Football-tactics-analysis
pip install -r requirements.txt
cd video && python camera.py clip.mp4 landmarks.json camera.npz        # click a few pitch corners once per camera
python pipeline.py clip.mp4 camera.npz tracks.json
python read_block.py tracks.json events.json clip.mp4 ../site/clips myclip --title "My clip"
```

The tactics model lives in `data.py`, `net.py` and `export.py`. Get its data with `./get_data.sh`.

**Overnight on a cluster (LSF, one A100):** `bash hpc/start.sh`. It installs, downloads, fine-tunes YOLO26 overnight on marked clips from six matches, and builds new clips from another match. The new weights are only used if they beat the standard ones.

**A TV broadcast, on your own Mac:** `bash tv/setup_mac.sh` once, then `bash tv/run_mac.sh match.mp4`. The pitch is found again in every frame with [PnLCalib](https://github.com/mguti97/PnLCalib), so the camera may pan and zoom. Only numbers are saved. The [Brazil–Norway page](https://footalysis.netlify.app) shows six moments measured this way. The notes there were written by hand, and the player with the ball was marked by hand. This part is new, and its positions have not been checked against tracking data.

## Limits

- The video clips need one fixed camera that sees the whole pitch. Moving TV cameras are handled in `tv/`, which is still experimental: it only measures the players the camera sees, and on the Brazil–Norway page the ball's position is approximate.
- Which team has the ball comes from the dataset's event list, not from the video. In the four clips on the site, the player with the ball was marked by hand.
- The model must be told when play is settled. Counter-attacks, set pieces and loose balls are left out using the label in the data.
- "Right" for the 86% means agreeing with SkillCorner's definition, where the block follows the attacking phase one to one.

## Credits

Video: [SoccerTrack v2](https://github.com/AtomScott/SoccerTrack-v2), Scott et al., CC BY 4.0, cropped and with graphics added. Match data: [SkillCorner Open Data](https://github.com/SkillCorner/opendata), MIT. Detector: Ultralytics YOLO26, AGPL-3.0. Made by Henrik Træland.
