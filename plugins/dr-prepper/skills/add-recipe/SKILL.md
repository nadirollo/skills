---
name: add-recipe
description: Use when the user invokes /dr-prepper:add-recipe, or pastes YouTube links (usually Shorts) and asks to add them as recipes to Dr. Prepper, their meal-prep planner app. Reads each video's description for ingredients, method and macros, writes one recipe YAML per video in the app's schema, crops a photo of the finished dish from the video's frames, checks the app serves it, then commits and pushes.
argument-hint: "<youtube-url> [youtube-url ...]"
---

# Add recipe

Turn YouTube recipe videos into Dr. Prepper recipes.

Videos to add: $ARGUMENTS

If no links were given, ask for them before doing anything else.

## 1. Find the repo and read its rules

The app lives in `~/workspace/personal/dr.prepper`. If it isn't there, ask
the user where it is. Read, every time (the format can change):

- `CLAUDE.md`: project memory, the recipe format and its gotchas.
- `recipes/schema.yaml`: the source of truth for recipe fields.
- Two or three existing recipes in `recipes/`, for house style.
- The top-level keys of `config/ingredient-map.*.yaml`: ingredient names the
  shopping flow already has approved products for.

Run `git status`. If there are uncommitted changes you didn't make, leave
them alone and tell the user; commit only the files this skill adds.

## 2. Get each video's recipe

For each link, run the bundled script:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/add-recipe/scripts/fetch_youtube.py <url>
```

It prints JSON with `title`, `author`, `description`, the canonical
`video_url` and the paths of candidate frames (saved to
`/tmp/dr-prepper/<id>/`). It needs only the Python standard library.

The recipe is almost always in `description`. If it isn't (the recipe is
only spoken or shown on screen), tell the user and ask them for the
ingredients and method. Don't guess quantities.

Recipe-review channels (e.g. Louis Howard) often credit the original
creator with an `@handle` at the end of the description; note it for the
credit line.

## 3. Write the recipe YAML

One file per video: `recipes/<slug>.yaml`, with a short kebab-case slug
named after the dish (e.g. `chicken-korma-rice-traybake`). The file name is
the recipe id.

Field conventions:

- `name`: a clean dish title, not the video's clickbait title ("recipe
  review" and similar dropped).
- `servings`, `calories_per_serving`: from the video.
- `ingredients`: one `{amount, unit, item}` per line.
  - Metric units only: `g`, `ml`, `tsp`, `tbsp`, or `whole` for counted
    items (eggs, onions, cloves). Fractions become decimals (`½ tsp` → `0.5`).
    US recipes need converting; see "US measures" below.
  - Unquantified items ("to taste", "to serve", cooking spray, a handful of
    herbs): `amount: null`, `unit: null`.
  - Prep notes go after a comma in `item` ("red onion, diced").
  - Items for a sub-part (a sauce, a seasoning mix) get a suffix such as
    `", for the sausage seasoning"` so they don't merge with the same item
    elsewhere in the shopping list.
  - **Reuse ingredient names from `config/ingredient-map.*.yaml` and existing
    recipes** where they mean the same thing (e.g. `0% Greek yoghurt`,
    `parmesan, grated`, `spring onions`, `lemon`). Matching is on the
    normalised name, so a reused name means fewer products to approve at
    checkout.
- `optional_ingredients`: anything the video marks optional.
- `macros_per_serving`: `calories`, `protein`, `carbs`, `fat`, `fibre` from the
  video. If one is missing (fibre often is), estimate it from the
  ingredients and say so in `notes`. Never leave a required macro out.
- `method`: the video's steps, one string each, lightly tidied. Keep both
  oven temperatures as "200°C (180°C fan)".
- `meal_type`: `breakfast`, `main` or `snack`.
- `notes`: portions and how macros are counted ("per portion, approximate,
  brands vary"), anything estimated or corrected, freezing/reheating tips
  from the video, and a credit line: `Recipe by @creator, reviewed by
  <channel>.` (or just `Recipe by <channel>.`).
- `image_url`: `images/<slug>.jpg` (see step 4).
- `video_url`: `https://youtube.com/shorts/<id>` (the script's `video_url`).

Fix obvious transcription slips (e.g. "African American pepper" for black
pepper) and mention each one in the final report.

### US measures

American creators (e.g. Adam Wolfe) write in oz, cups and °F. Convert
everything to metric, in ingredients and method alike:

- **Weight:** 1 oz = 28.35 g, 1 lb = 454 g. Round to a sensible figure
  (28 oz chicken → 795 g, 8 oz pasta → 225 g).
- **Cups:** if the video gives a gram weight in brackets ("1 cup cottage
  cheese (226g)"), use that. Otherwise liquids are 240 ml per cup (2 cups
  broth → 480 ml); for solids, convert by the ingredient's weight per cup
  (e.g. shredded cheese ~110 g, flour ~125 g, rice ~185 g, oats ~90 g).
- **Spoons:** `tsp` and `tbsp` stay as they are.
- **Temperatures:** °C = (°F − 32) × 5/9, rounded to the nearest 10 for
  ovens, with the fan figure 20°C lower: 350°F → "180°C (160°C fan)",
  375°F → "190°C (170°C fan)", 400°F → "200°C (180°C fan)",
  425°F → "220°C (200°C fan)". Internal temperatures: 165°F → 74°C.
- **UK names:** use what a UK supermarket calls it, so the shopping flow
  finds it: broth → stock, skim milk → skimmed milk, shredded → grated,
  part-skim mozzarella → light mozzarella, broil → grill, scallions →
  spring onions, cilantro → coriander, zucchini → courgette, bell pepper
  → pepper, ground beef/turkey → beef/turkey mince.
- Say "Converted from US measures (oz, cups, °F) to metric." in `notes`.

## 4. Pick and crop a photo

The default thumbnail of a Short is usually the presenter, not the food.
Look at every frame the script saved (Read the images) and pick the one
that best shows the **finished** dish. Prefer a baked/plated result over a
raw or pre-bake shot.

- `maxres1-3.jpg` and `maxresdefault.jpg` are 1280×720 with the portrait
  video in the middle (about x 438–842) and blurred bars either side; crop
  to the dish inside that band.
- `oar2.jpg` is the default thumbnail as a full-res 1080×1920 portrait;
  useful when the dish is at the bottom of that frame.

Crop with ImageMagick and save straight into the app:

```bash
magick <frame> -crop <w>x<h>+<x>+<y> +repage [-resize 200%] -quality 85 \
  public/images/<slug>.jpg
```

Upscale small crops (`-resize 200%`) so they aren't tiny. Read the result to
check it shows the dish and no burnt-in captions. Don't use macOS `sips` for
this: `sips -c` silently ignores a crop that spans the full image width.

Cards use `object-fit: cover` at a fixed height, so landscape and portrait
crops both work; keep the dish centred.

If no frame shows the finished dish, use the best available shot and tell
the user, so they can drop in a better photo at the same path.

## 5. Check the app serves it

Recipes are read on every request; no restart needed. If the app is
running (default port 3000, see `CLAUDE.md`):

```bash
curl -s localhost:3000/api/recipes | python3 -c "import json,sys; print([r['id'] for r in json.load(sys.stdin)])"
curl -s -o /dev/null -w "%{http_code}\n" localhost:3000/images/<slug>.jpg
```

If it isn't running, at least parse the YAML (e.g. with the app's
`js-yaml` via Node, or Python's `yaml` if installed) and check every
schema-required field is present.

## 6. Commit and push

Stage only the new recipe and image files. One commit per batch of links,
in the repo's style:

```
data: add <dish> and <dish>
```

ending with the co-author line the session asks for. Push `main` to
`origin`.

If the push fails with `Permission denied (publickey)`: the user's GitHub
key is passphrase-protected and needs a running `ssh-agent` with it loaded
(`ssh-add ~/.ssh/id_rsa_nadirollo`). An agent the user starts in their own
terminal isn't inherited by your shell. Find the agent that holds the key
(some sockets hang when queried, hence the timeout):

```bash
for s in $(lsof -a -c ssh-agent -U 2>/dev/null | awk 'NR>1{print $NF}' | grep agent); do
  echo "== $s"; SSH_AUTH_SOCK=$s timeout 5 ssh-add -l
done
```

then push with
`SSH_AUTH_SOCK=<socket> GIT_SSH_COMMAND="ssh -o BatchMode=yes" git push`.
If no agent holds the key, ask the user to load it; never ask for a
passphrase.

## 7. Report

Per recipe: name, section (meal type), servings and per-serving macros;
then anything estimated, corrected or worth a look (a weak photo, new
ingredient names that will need approving at checkout). End with the
pushed commit.
