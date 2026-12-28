# Progress in pictures

The changes one cannot miss on the model, by the release that brought them, newest first. All of it is rendered from the model itself. Every other change is in the [changelog](../../CHANGELOG.md), and what shows only close up is in its pull request or commit. A page stays as it was written.

## Since the last release

- [The crook of the elbow](2026-12-elbow-crook.md): the muscles of the forearm stay together in a bend, and no bone shows between them and the biceps.
- [The shade between the muscles](2026-12-shading.md): in the viewer it is worked out for every picture, fine and without smears.

## 1.2.0 (2026-12-27)

- [Shoulders and back with the arms raised](2026-12-shoulders.md): collarbone and shoulder blade turn as in a body and stay together, and the armpit hardly opens any more.
- [Examples as people do them](2026-12-better-examples.md): the squat, the lunge and the push-ups go all the way down, and in the crunch the feet stay on the floor.
- [Muscles of the face, the jaw and the foot](2026-12-face-jaw-foot.md): a head with its muscles, eyes and ears where a plain form was.

## 1.1.1 (2026-12-24)

- [The bent hip](2026-12-bent-hip.md): the muscle at its side stays beneath its band.

## 1.1.0 (2026-12-22)

- [Six real muscles of the trunk](https://github.com/robin38n/human-muscle-rig/pull/5): latissimus, rectus abdominis and four deep ones come from BodyParts3D 3.0.
- [A female body](https://github.com/robin38n/human-muscle-rig/pull/3): a second figure with the same muscles, joints and motion.
- [The viewer as it was](https://github.com/robin38n/human-muscle-rig/blob/v1.1.0/docs/img/viewer.jpg)

## 1.0.0 (2026-12-05)

- [The viewer as it was](https://github.com/robin38n/human-muscle-rig/blob/v1.0.0/docs/img/viewer.jpg)

## A new page

Pages are due by the release, for the few changes that [deserve one](../../CONTRIBUTING.md#when-a-change-gets-a-page-with-pictures), often none and seldom more than three; no single change has to bring one. Changes that belong together share a page.

A page `YYYY-MM-topic.md` says what changed in a sentence or two, what was measured in a small table, and has one picture, `YYYY-MM-topic.jpg`, the last release beside this one, the same pose and the same camera in every row. `tools/progress-pictures.mjs` makes the picture: `YYYY-MM-topic.json` says which poses, layers and cameras its rows show, and the tool is run once on each of the two models.

The page gets a line above under its release. What a pull request already shows gets the line alone, linked to it.
