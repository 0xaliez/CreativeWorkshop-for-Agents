# 2D character rigging and turnaround: utility map

A professional After Effects animator asked for two things:

1. **"This is a character, rig it for me, properly."** Body parts on separate layers, joints placed, IK and FK controls, the way Duik, Limber or Joystick 'n Sliders rigs look.
2. **A turnaround**, like Illustrator's Turntable: the same 2D character from the 3/4, side and back, so a walking character can turn and still read as a drawn 2D character.

Five upstream projects cover it. Two new ones carry the weight: **See-through** splits a character into body-part layers, and **Duik Ángela** builds the After Effects rig through its scripting API. **Animated Drawings** finds joints on drawings and retargets mocap. **Stretchy Studio** maps layers to bones. **Diffusers** (already in the catalog) generates the other views.

Facts verified 2026-12-21 from the GitHub API, GitLab API, PyPI and Hugging Face model cards. Machine-readable version: `animation-rigging.json` (research scratchpad).

## Pipeline

```
image ──► image.segment.character-parts ──► layered PSD (hair, face, arms, legs... hidden areas filled)
  │                                             │
  └──► image.analyze.character-pose ──► 17 keypoints
                                                ▼
                       animation.rig-2d.from-layers ──► Rig2D (bones, pivots, layer→bone)
                       (flat image, no layers: animation.rig-2d.from-image)
                                                ▼
        animation.rig-2d.after-effects ──► rig.jsx + character.oco + character.psd
                                           (run once in After Effects: bones, IK/FK, controllers)
        animation.animate.from-motion ──► per-frame joint angles from a BVH clip
        animation.export.lottie / animation.export.spine ──► other targets

turnaround: image ──► image.generate.turnaround ──► 8 views ──► each view through the same rig steps
            ──► animation.rig-2d.after-effects with views: one controller dropdown switches the view
```

| Step | Utility | Chosen | What runs |
|---|---|---|---|
| 1. Split into parts | `image.segment.character-parts` | See-through | `inference/scripts/inference_psd.py --save_to_psd` |
| 2. Find joints | `image.analyze.character-pose` | Animated Drawings | torchserve `drawn_humanoid_detector` + `drawn_humanoid_pose_estimator` |
| 3a. Rig layered art | `animation.rig-2d.from-layers` | Stretchy Studio | `armatureOrganizer.js`: `analyzeGroups`, `buildArmatureNodes` |
| 3b. Rig a flat image | `animation.rig-2d.from-image` | Animated Drawings | `image_to_annotations()` → `char_cfg.yaml`, mask, texture |
| 4. After Effects rig | `animation.rig-2d.after-effects` | Duik Ángela | generated `.jsx` calling the Duik API on a generated `.oco` |
| 5. Other angles | `image.generate.turnaround` | Diffusers | `QwenImageEditPlusPipeline` + Multiple-Angles LoRA |
| 6. Apply mocap | `animation.animate.from-motion` | Animated Drawings | `Retargeter.get_retargeted_frame_data(t)` |
| 7. Lottie | `animation.export.lottie` | python-lottie | `lottie.objects` + `export_lottie` (already chosen for `animation.lottie.convert`) |
| 8. Spine (P2) | `animation.export.spine` | Stretchy Studio | `exportSpine.js` |

Input formats: a flat PNG/JPG goes through step 1. A layered PSD from the artist skips step 1. An SVG is rasterized first (existing vector utilities), then step 1.

## Phase 1 result

Built: `animation.rig-2d.from-layers`, `animation.rig-2d.after-effects` and the recipe
`animation.character.rig-after-effects`. Joints come from Stretchy Studio's estimate, and where a limb
is drawn in pieces (upper arm, forearm, hand) each joint sits where two pieces meet.

![PSD layers, bones on the joints, posed](../assets/rig-results.png)

![The rig posed frame by frame](../assets/rig-wave.gif)

The pictures are posed in Python through the rig's bones. The After Effects script itself still needs a
first run inside After Effects.

## Joints found on the art

`animation.rig-2d.find-joints` sits between building the rig and exporting it. It shows the whole drawn
character to RTMW, OpenMMLab's whole-body pose model (133 points, run on CPU through rtmlib), and moves
the shoulders, elbows, wrists, hips, knees, ankles, toes, neck and head onto the art. Pivots the artist
drew (where two pieces of a limb meet, tails, hair) stay where they are. A point the model is unsure of,
or one that falls off the drawing, keeps its first guess, and the rig says so in its warnings.

![Before and after: joints guessed from layer boxes, then found on the art](../assets/rig-joints-ai.png)

Why RTMW: we ran five pose models on four drawn characters (anime, flat vector, painted). RTMW was the
only one that found every joint on all four, in about 50 ms. The model is downloaded once, on first
use, and checked against a pinned SHA-256. It is never stored in the repo. Its weights were trained on
COCO-WholeBody and Human-Art, which are non-commercial research data: see NOTICE.

Known limit: a limb drawn as one piece (a whole leg in one layer) gets correct bones, but the art itself
only bends once someone adds puppet pins in After Effects, and After Effects scripts cannot add those.

## How the After Effects rig gets built

We never install After Effects plugins for the user and we never ship Duik inside the repo. The utility fetches Duik's API files at a pinned tag and writes three files:

- `character.psd`: the separated layers.
- `character.oco`: a JSON armature (Duik's Open Cut-Out format) with joint positions from step 2. Format: `name, height, width, centerOfMass, resolution, world, pixelsPerCm, limbs[{limb, type, side, location, armature:[{name, x, y, zIndex, attached, children}]}]`. Templates: `inc/oco/human_simple.oco`, `human_advanced.oco`.
- `rig.jsx`, which the animator runs once (File > Scripts > Run Script File):

```js
#include "Duik_api.jsxinc"
DuAEF.init("CreativeWorkshop rig", "1.0.0", "CreativeWorkshop");
DuAEF.enterRunTime();
// import character.psd as a composition (native AE: ImportOptions, ImportAsType.COMP)
var bones = OCODoc.fromFile(ocoFile).toComp(comp);          // bones at the detected joints
Duik.Bone.autoParent(artLayers, bones);                      // art follows bones
var ctrls = Duik.Rig.auto(true, true, true,
    Duik.Constraint.IKType.FK, Duik.Constraint.IKType.ONE_TWO, bones, true); // IK, controllers, master
// turnaround: Duik.Constraint.linkLayersToDropdown(viewDropdown, viewGroups)
```

Duik's two-layer IK effect carries an `IK / FK` switch, so the result has both. The API lives in `src/Scripts/ScriptUI Panels/inc/api/{bone,rig,constraint,controller,oco_extension}.jsx`; the shipped bundle is `dist/Duik_api.jsxinc` + `dist/libs/*.jsxinc`.

## Chosen projects

| Project | Code licence | Weights licence | Activity | Pin | Sparse paths | Entry point |
|---|---|---|---|---|---|---|
| [See-through](https://github.com/shitagaki-lab/see-through) | Apache-2.0 | OpenRAIL++-M (LayerDiff 3D, Marigold fine-tunes), Apache-2.0 (SAM body parsing) | 6.3k stars, push 2026-11-14 | `fc4440db7c07` | `inference/scripts/inference_psd*.py`, `heuristic_partseg.py`, `common/utils/`, `common/modules/{layerdiffuse,marigold,sam}/`, `common/modules/semanticsam.py`, `common/live2d/scrap_model.py`, `common/assets/bodytags_v3.json`, `requirements*.txt` | `inference_psd.py --srcp IMG --save_to_psd` (`apply_layerdiff` → `apply_marigold` → `further_extr`); masks only: `SemanticSam(class_num=19).inference(img)` |
| [Animated Drawings](https://github.com/facebookresearch/AnimatedDrawings) | MIT | MIT (`.mar` files, release v0.0.1) | 12.8k stars, **archived** 2025-09 | `b859684857519c` + release v0.0.1 | `examples/image_to_annotations.py`, `annotations_to_animation.py`, `torchserve/`, `animated_drawings/{__init__,config,utils,render}.py`, `animated_drawings/{model,controller,view}/`, `examples/config/{motion,retarget}/`, `examples/bvh/` | `image_to_annotations(img, out)`; `Retargeter(motion_cfg, retarget_cfg).get_retargeted_frame_data(t)`; `render.start(cfg)` with `USE_MESA: True` |
| [Stretchy Studio](https://github.com/MangoLion/stretchystudio) | MIT | Apache-2.0 (DWPose ONNX, unused) | 548 stars, push 2026-04-28 | `24a83a27ba43` | `src/io/armatureOrganizer.js`, `psdOrganizer.js`, `splitLR.js`, `exportSpine.js`, `psd.js`, `src/renderer/transforms.js` | `analyzeGroups`, `estimateSkeletonFromBounds`, `buildArmatureNodes`; `exportToSpine` |
| [Duik Ángela](https://github.com/RxLaboratory/Duik) | GPL-3.0 | none | 410 stars, push 2026-11-05, release v17.1.21 | `v17.1.21` (`d7f06b37b75e`) | `dist/Duik_api.jsxinc`, `dist/libs/*.jsxinc`, `inc/oco/human_*.oco` | `OCODoc.fromFile().toComp()`, `Duik.Bone.autoParent`, `Duik.Rig.auto`, `Duik.Constraint.linkLayersToDropdown` |
| [Diffusers](https://github.com/huggingface/diffusers) | Apache-2.0 | Apache-2.0 (Qwen-Image-Edit-2511, fal Multiple-Angles LoRA) | 35.1k stars, push 2026-12-21 | PyPI `0.43.0`, HF `6f3ccc0b`, `e3066224` | wheel only | `QwenImageEditPlusPipeline` + `load_lora_weights(...)`; prompt `<sks> right side view eye-level shot medium shot` |
| [python-lottie](https://gitlab.com/mattbas/python-lottie) | AGPL-3.0+ | none | 135 stars, activity 2026-04-15 | PyPI `0.7.2` | wheel only | `ImageLayer`, `parent_index`, `transform.rotation.add_keyframe`, `exporters.core.export_lottie` |

Compute: See-through needs an NVIDIA GPU (12-16 GB at 1280 px, about 8 GB with NF4). The turnaround model is about 58 GB of weights and needs a 24 GB+ GPU with offload or quantization. Pose, rigging, retargeting and export run on CPU.

## Considered, not chosen

- **MV-Adapter** (Apache-2.0 code and adapter weights, SDXL base OpenRAIL++-M): all 6 views generated together, so better cross-view consistency. Fixed azimuths and SDXL-level detail. The backup for `image.generate.turnaround`.
- **CharacterGen, StdGEN** (Apache-2.0 code and weights): force the character into an A-pose, so the artist's pose is lost.
- **TRELLIS then Blender turntable** (MIT, already in the catalog): free to compose, but the result looks like a 3D render, not a drawing.
- **Qwen-Image-Layered** (Apache-2.0): generic RGBA layers, not body parts.
- **SAM 2.1 + Grounding DINO** (already in the catalog): fallback part masks for non-anime styles, with no fill behind the parts.
- **rtmlib** (Apache-2.0, CPU, maintained): replacement for the Animated Drawings pose server if that legacy container becomes a burden. Photo-trained. Its art-aware detector was trained on Human-Art, which is released for non-commercial use only.
- **MediaPipe Pose** (already `image.analyze.pose`): unreliable on cartoon proportions, which is why a separate drawings utility exists.
- **iki, Anime2.5DRig, image2live2d**: VTuber and Live2D face rigs, not body rigs for After Effects.

Rejected: **Limber** and **Joystick 'n Sliders** (closed, paid aescripts products), **DrawingSpinUp** (no licence, needs Mixamo), **Zero123++** (CC-BY-NC weights), **SV3D / Stable Zero123** (non-commercial weights), **Wonder3D** (AGPL weights), **Era3D** (AGPL code), **Hunyuan3D 2** (licence excludes EU, UK, South Korea), **Stable Fast 3D** (revenue cap), **Bizarre Pose Estimator** (AGPL, inactive), **2DAutoRigger** (no clear licence), **Spine Runtimes** (proprietary), **DragonBones** (only the runtime is open).

## Gaps

- **Vector turntable.** Nothing open rotates a vector character and interpolates any angle the way Illustrator's Turntable does. We generate 8 raster views; in-between angles are a view switch, not a smooth turn.
- **Same parts in every view.** Each view is segmented and rigged on its own. Nothing guarantees the same layer set and bone lengths across views, so a human check is needed.
- **Non-anime styles.** See-through is trained on anime and VTuber art. Western cartoon and flat vector characters may split badly; the SAM fallback does not fill hidden areas.
- **Non-humanoids.** The drawings pose model only knows humanoids. Duik can rig animals from `.oco` templates, but nothing places their joints automatically.
- **Making new motion.** We apply existing BVH clips (Animated Drawings ships six; Mixamo and CMU skeletons have retarget configs). Text-to-motion and video-to-motion with commercial weights were not researched here.
- **Headless After Effects.** The `.jsx` runs inside the animator's own After Effects. There is no way to build the `.aep` without it.

## Risks

- **Weights.** OpenRAIL++-M (See-through's LayerDiff and Marigold models, and their SDXL/Animagine bases) allows commercial use, but its use restrictions must be passed on to users. See-through's body-part data came from scraped Live2D models: flag that provenance. The Qwen and fal turnaround weights are plain Apache-2.0.
- **Animated Drawings is archived.** That fails our "alive" rule. It stays only because it is the one drawings-trained pose model with MIT weights. Pin it, run its pose server in its own container (Python 3.8, mmcv-full 1.7), and own any fixes. rtmlib is the planned way out.
- **GPL.** Duik is GPL-3.0. Fetch its files at run time and never vendor them into the Apache repo. Licence the `.jsx` template GPL-3.0.
- **AGPL.** python-lottie stays behind a process boundary, as it already does in the catalog.
- **Young upstreams.** Stretchy Studio is a single-maintainer app, not a library. Pin a commit and shim its `@/` imports.
- **Turnaround drift.** Views are generated one at a time and can drift in costume details and colours. Feed the front view plus the neighbouring views as references. If drift is still too high, switch to MV-Adapter.
