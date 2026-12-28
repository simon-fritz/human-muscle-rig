# 5. Our own writers make the GLB and USDZ

Accepted 2026-11-12

RealityKit loads no glTF on iOS, so there are two formats. Both must hold the same skeleton, joint order and animation, load without third-party code on iOS, and repeat to the byte.

**Decision.** GLB and USDZ are written by this repository from one intermediate model. The compressed GLB is made from that GLB by glTF-Transform. Blender processes meshes, draws reference renders and checks imports, but never exports.

**Rejected.**
- Blender's USD and glTF exporters: one action per USD export, rest pose taken from the current pose, output not byte-stable.
- glTF to USDZ converters: lose joint names or skinning, or are unmaintained.
- A glTF loader on iOS (GLTFKit2): single maintainer, binary dependency, no morph targets.
- Draco: heavier decoder, no compression of animation.

**Consequences.** A new feature of a format is added to both writers. RealityKit plays one animation per file, so the clips share one timeline or are posed by the app.
