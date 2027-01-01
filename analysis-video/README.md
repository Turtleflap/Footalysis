# Analysis video

The code and the measured positions behind the TV picture on the Brazil–Norway page, and behind an analysis video in Norwegian (4 minutes 43 seconds) that is not in the repository.

- `bash all.sh` draws the video again. It needs numpy, OpenCV, Pillow and ffmpeg, and the six source clips as `clips/utdrag_1.mp4` to `clips/utdrag_6.mp4`. Those are cut from the broadcast and are not in the repository.
- `k1.py` to `k6.py` hold the texts and the timing for each situation. `lag.py` and `render.py` draw the graphics.
- `data/` has the player positions, the ball and the camera for every frame. `export_tv.py` writes the camera to `site/tv/cam.js`.
- `pictures/` has stills that show how the pitch lines are found in the TV picture.

The player with the ball was marked by hand from the TV picture. The notes were written by hand.
