# Face

The figure has a smooth head, the structure `head`. What makes a face lies in files of its own, `face.files`, on the same skeleton: the muscles of face and jaw, eyes, teeth, tongue, ears and the cartilages of the nose. Its four parts, in the order of `face.layers[].index`, each go `with` a layer of the figure and share its colour, cells and view modes.

To show the face, load the file beside the figure and give it the same joint transforms every frame, the same palette texture and the same material settings. Show each part with its layer, and leave out the structures that `face.replaces` names, which is the smooth head. The `complete` files have the figure with its face in one, without that head.

- **three.js:** bind its `SkinnedMesh`es to the figure's bones, `mesh.bind(new THREE.Skeleton(bonesOfTheFigureByName, mesh.skeleton.boneInverses), mesh.bindMatrix)`: a compressed file keeps its scale in its own inverse bind matrices, so two files do not share a `Skeleton` (`addBeside` in [`viewer/src/engine/model.ts`](../../viewer/src/engine/model.ts)). Leave structures out by dropping their triangles from the index (`leaveOut` there); then no view mode has to know of it.
- **RealityKit:** its `Rig` is a `ModelEntity` of its own with a material for each part; set `jointTransforms` on both entities. Leave structures out with an opacity mask that is black in their cells and an `opacityThreshold` of 0.5, as isolate does ([Display modes](display.md#display-modes)). The smooth head is all of the figure's part `shell`: hiding that by its material does as well (`blending = .transparent(opacity: .init(scale: 0))`, `opacityThreshold = 0.5`). Not run on a device or by the checks.

The whole face follows the joint of the head: the mouth stays closed and the eyes open, and a muscle of the face can be highlighted, not contracted. It has 28 teeth, no wisdom teeth.

The figure is placed by its own layers: leave the face out wherever you look for its lowest point or what touches the floor or a prop.
