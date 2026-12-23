# «ЭКСПОЗИЦИЯ»: art bible for the halls

A web presentation about the intelligence explosion, staged as a museum of 21 halls. Every hall gets exactly twice the light of
the previous one: hall 1 stands under a full moon (EV -5, 0.08 lux), hall 21 in direct noon sun (EV 15, 81 920 lux). Twenty
doublings. The Russian word «экспозиция» means a museum display, photographic exposure, and the opening of a drama before the
action begins. Every chart is a physical object: candles, stairs, glass spheres, a wire sculpture. Data must be TRUE TO SCALE.
A black cat lives in every hall.

The goal is the most beautiful deck anyone has seen. Think of the best contemporary architectural 3D art and set photography:
Luis Barragan, Ricardo Bofill (La Muralla Roja), James Turrell, Tadao Ando, Louis Kahn, De Chirico, Six N. Five, Alexis
Christodoulou. Few large simple volumes, perfect proportion, raking light, coloured bounce, calm surfaces, one clear idea.

## How to work
- You write only `halls/hNN.py` (your halls). Never edit kit.py, post.py, render.sh, lib/ or another hall: other artists work in
  parallel. If the kit lacks something, write a local helper in your own file. No downloads, no external models, textures, fonts
  or images: everything is drawn by code. Do not touch the git project.
- READ kit.py completely first (it is the API), then halls/h01.py and halls/h02.py as style examples, and look at
  out/h01/B_preview.png, out/h02/main_preview.png and out/t_mats/main_preview.png with the Read tool.
- Render ONLY through `./renderender.sh hNN preview [variant] [--lines]` from the museum directory (it queues, at most 3 renders run at
  once on this shared machine; one render of yours at a time). A preview is 672x432 and takes 5-20 s. Output:
  out/hNN/<variant>_preview.png. `--lines` draws the 1600x900 safe frame, your text zones and anchors. `tiny` is a very fast
  blocking test, `mid` is 1344x864 (30-120 s): use it for the last one or two checks only. Never run `final`.
- LOOK at every render with the Read tool and criticise it like a picky art director. Expect 6-12 iterations per hall:
  1) blocking and composition, 2) light, 3) colour and materials, 4) details, 5) polish. Do not stop at "it works".
- You can re-develop without re-rendering: `$PY post.py out/hNN/main_preview.exr --mix key=1.4,amb=.6 --set "expo=.3;scot=.2"`
  where PY=python3 . Put the values you like into render(grade=...).

## Coordinates
Metres; X right, Y into the picture, Z up. The camera looks straight along +Y and is never tilted (verticals stay vertical), the
picture is composed with lens shift: `vp=(X,Y)` is the vanishing point in screen pixels, so vp[1] is the horizon line. Screen is
1600x900 "stage pixels", origin top left. The render has bleed: x from -40 to 1640, y from -90 to 990. Nothing important may
sit in the bleed, but the picture must be complete there (no holes, no wall ends).
`px(x,y,z)` world to screen, `at_px(X,Y,y)` screen to world on the plane of depth y: use them to place things exactly.
One metre at distance d is f/d pixels. f=1100-1500 is normal. Eye height is usually 1.6-1.8.

## Picture rules
- One hall is one idea, one hero object, 2 main hues plus 1 accent. At least three depth layers.
- Light tells the story: raking light, a clear sun patch or a pool of lamp light, soft gradients on walls, contact shadows,
  coloured bounce. No flat frontal light, no grey soup. The brightest area is the hero or the door, not a random wall.
- Micro detail everywhere: bevels (default), plaster relief, slightly varying gloss. No plain CG boxes.
- TEXT ZONES are given per hall. HTML text (30-34 px lead, 22-24 px body) will be printed there like wall text in a museum. The
  background under them must be CALM and even: a plain wall, sky or floor with a gentle gradient, no edges, no objects, no hard
  shadow crossing, and clearly either dark (light text) or light (dark text). List them in R.meta['text'] as [x0,y0,x1,y1].
  Keep free as well: the light meter zone [1340,770,1560,872] and the source line [76,850,1130,884]: no busy detail there.
- TITLES are physical 3D letters made with text() in our own typeface (capitals only, a letter is a building with arched doors
  and windows). They stand on the floor, hang on the wall or grow out of it. Always fully visible, legible, unobstructed, lit.
- PORTAL: every hall has one arched doorway to the next hall. It is 70-160 px wide and 150-340 px high on screen unless the brief
  says otherwise. Cut the opening yourself and put `portal(...)` 0.2-0.6 m behind the front face of the wall. In the browser the
  next hall will be visible inside it, and the camera will fly through it: keep a clear straight path in front of it, no object
  between the camera and the door. Its light group must be 'door'. Its glow is inviting, brighter than the hall, not burnt out
  over half the picture.
- LIGHT GROUPS: start(groups=(...)) in this order: 'amb' (ambient, world), 'key' (main light) or the special groups from the
  brief, 'door' last. Every light and emitter gets its group. The browser changes their intensity live, so each group must look
  good at 60% to 130%.
- CAT: exactly one, `cat(pose, at, turn, size)` size .40-.50 (natural), visible but never the main thing, not in text zones, at
  least 34 px high on screen. Poses: sit, sit_up (looks up), sit_left, sit_right, sit_tilt, sit_tail, sit_hang (tail hangs over an edge),
  sit_up_back, walk, walk_look, prowl, loaf, loaf_left, sleep, flop. turn=0 faces the viewer, 180 shows the back, +90 faces +X
  (right), -90 faces left. In dark halls give it glowing eyes='#D9F5A0'.
- ANCHORS: `anchor('name', (x,y,z))` stores the screen position of a 3D point for HTML labels. Export every anchor in the brief.
- Also set R.meta['floor'] = floor height under the door (default 0) if it is not 0.
- Final render cost: a preview must stay under about 40 s of render time on 5 threads. Volumes (fog=True) cost 2-3x: only where
  the brief asks. Avoid tiny strong lights behind glass (fireflies).
- Watch for typical defects: light leaking through wall corners, floating objects, z-fighting, objects poking through walls,
  letters sunk into the wall, visible wall ends or ceiling gaps in the bleed, faceted curves, noise blotches in dark corners.

## Exposure
render(grade=dict(auto=.., expo=.., scot=.., sat=.., contrast=.., bloom=..)). auto = target log-average brightness: about .05-.07 for
night halls, .09-.13 for lamp-lit halls, .15-.20 for dawn, .22-.32 for day. scot = night vision (colours fade to silver blue): .55 in
halls 1-2, .4 in hall 3, .25 in hall 4, .1 in hall 5, 0 from hall 6 on. Colour wakes up as light grows: halls 6-12 are rich and deep,
halls 13-20 are luminous and joyful. Even night halls must have a clear bright accent and readable shapes: this is a stage, not
a black frame. View transform is AgX, it desaturates bright colours, so choose wall colours more saturated than you want to see them.
