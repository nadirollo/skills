# dr-prepper

Skills for [Dr. Prepper](https://github.com/nadirollo/drprepper), a personal
meal-prep planner: pick recipes for the week, get a scaled shopping list,
and push it into an online supermarket trolley.

## Skills

| Skill | Use |
| --- | --- |
| `/dr-prepper:add-recipe <youtube-url> [...]` | Add recipes from YouTube videos (usually Shorts). Reads each video's description for ingredients, method and macros, writes a recipe YAML in the app's schema, crops a photo of the finished dish from the video's frames, checks the app serves it, then commits and pushes. |

## Requirements

- A checkout of the app at `~/workspace/personal/dr.prepper` (the skill asks
  if it's elsewhere).
- Python 3 (standard library only) for `scripts/fetch_youtube.py`.
- ImageMagick (`magick`) for cropping photos.
- Push access to the app's repo over SSH.
