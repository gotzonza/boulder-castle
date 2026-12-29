# Web page of the game

Static, no dependencies, no trackers. `docs/` is what is served (GitHub Pages, branch `main`, folder `/docs`).

- `src/site.json`: the name of the game (only here), address of the page, App Store link, video, contact. `rock` is the letter of the name that is drawn as a rock, counting from 0, or `null`. Empty `store` shows "coming soon"; empty `video` shows a still.
- `src/text.json`: the seven languages. `src/words.json`: names of bugs, defences and worlds, taken from the game.
- `src/legal/`: privacy, help and third-party licenses, English and Spanish. If the game takes on a new library or font with a notice, add it to both license pages.
- `./build.py` writes `docs/` (needs [uv](https://docs.astral.sh/uv/)); `./build.py --fast` skips the fonts. Run it in full after changing the name or any text.
- The video goes in `docs/`, for example `docs/video.mp4`, with `"video": "video.mp4"`.

Pictures are renders of the game: all rights reserved. Fonts: New Rocker and Reggae One, SIL Open Font License 1.1 (`docs/fonts/`).
