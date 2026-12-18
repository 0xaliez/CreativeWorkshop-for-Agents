# Image AI: model-powered image utilities

Five projects cover 32 of 34 utilities. **Transformers** (understanding: segmentation, captions, detection, depth, embeddings), **Diffusers** (generation and editing with FLUX.2 [klein] 4B) and **Spandrel** (one loader for upscaling and restoration models) are the anchors. **rembg** handles background removal and matting, and **MediaPipe** handles faces and pose. Every chosen checkpoint has weights that allow commercial use. Two need care: GFPGAN and DDColor (see Projects).

Facts verified 2026-12-18 from the GitHub API, PyPI and Hugging Face model cards.

## Utilities

### background / segment
| Utility | Priority | Covered by | How |
|---|---|---|---|
| image.background.remove | P0 | rembg | `rembg i -m birefnet-general` (BiRefNet, MIT). Pin the model: the default `bria-rmbg` is non-commercial |
| image.segment.subject | P0 | rembg | `rembg i -om -m birefnet-general` (mask only) |
| image.segment.matte | P1 | rembg | `rembg i -vm`: ViTMatte small-distinctions-646 (Apache-2.0) refines the edges |
| image.segment.prompt | P1 | Transformers | `Sam2Model` with points or boxes, `facebook/sam2.1-hiera-large` (Apache-2.0) |
| image.segment.text | P1 | Transformers | `grounding-dino-base` finds the boxes, then SAM 2.1 masks each box (both Apache-2.0) |
| image.segment.everything | P2 | Transformers | SAM 2.1 automatic mask generation (point grid) |

### geometry
| Utility | Priority | Covered by | How |
|---|---|---|---|
| image.geometry.crop-to-subject | P1 | rembg | Take the bounding box of the BiRefNet mask, then do a classic crop |

### enhance / restore
| Utility | Priority | Covered by | How |
|---|---|---|---|
| image.enhance.upscale | P0 | Spandrel | `RealESRGAN_x4plus` (BSD-3-Clause), tiled |
| image.enhance.low-light | P2 | Spandrel | HVI-CIDNet, `Fediory/HVI-CIDNet-Generalization` (MIT) |
| image.restore.remove-object | P0 | Spandrel | LaMa `big-lama` with image and mask (Apache-2.0) |
| image.restore.face | P1 | Spandrel | `GFPGANv1.4` on aligned 512 px face crops, pasted back into the image |
| image.restore.denoise | P1 | Spandrel | SCUNet `scunet_color_real_psnr` (Apache-2.0) |
| image.restore.deblur | P2 | Spandrel | NAFNet `GoPro-width64` (MIT) |
| image.restore.compression-artifacts | P2 | Spandrel | FBCNN `fbcnn_color` (Apache-2.0) |
| image.restore.colorize | P1 | Spandrel (extra arches) | DDColor `ddcolor_modelscope` (Apache-2.0 per model card) |

### generate
| Utility | Priority | Covered by | How |
|---|---|---|---|
| image.generate.from-text | P0 | Diffusers | `Flux2KleinPipeline`, `black-forest-labs/FLUX.2-klein-4B` (Apache-2.0), 4 steps |
| image.generate.edit | P0 | Diffusers | `Flux2KleinPipeline(prompt=instruction, image=[input])` |
| image.generate.variation | P1 | Diffusers | Same model, reference image plus prompt, different seeds |
| image.generate.inpaint | P1 | Diffusers | `Flux2KleinInpaintPipeline` (image, mask, prompt) |
| image.generate.outpaint | P1 | Diffusers | Pad the canvas, mask the new area, then `Flux2KleinInpaintPipeline` |
| image.generate.restyle | P2 | Diffusers | Multi-reference: `image=[content, style_ref]` plus a style instruction (low confidence) |
| image.generate.from-structure | P2 | Diffusers | `ZImageControlNetPipeline`, Z-Image-Turbo + Fun-Controlnet-Union (Apache-2.0) |
| image.generate.relight | P2 | — (gap) | — |

### analyze
| Utility | Priority | Covered by | How |
|---|---|---|---|
| image.analyze.caption | P0 | Transformers | `Florence-2-large` (MIT), `<MORE_DETAILED_CAPTION>` |
| image.analyze.ask | P1 | Transformers | `Qwen/Qwen3-VL-4B-Instruct` (Apache-2.0) |
| image.analyze.tags | P1 | Transformers | Qwen3-VL-4B prompted for a JSON list of tags |
| image.analyze.detect-objects | P1 | Transformers | `zero-shot-object-detection`, `grounding-dino-base` (Apache-2.0) |
| image.analyze.depth | P1 | Transformers | `depth-estimation`, `Depth-Anything-V2-Small-hf` (Apache-2.0; Base and Large are NC) |
| image.analyze.embed | P1 | Transformers | `get_image_features`, `google/siglip2-so400m-patch14-384` (Apache-2.0) |
| image.analyze.normals | P2 | Diffusers | `MarigoldNormalsPipeline`, `prs-eth/marigold-normals-v1-1` (OpenRAIL++-M) |
| image.analyze.detect-faces | P1 | MediaPipe | `FaceDetector`, BlazeFace short- or full-range (Apache-2.0) |
| image.analyze.face-landmarks | P2 | MediaPipe | `FaceLandmarker`: 478 points and blendshapes (Apache-2.0) |
| image.analyze.pose | P2 | MediaPipe | `PoseLandmarker` full (Apache-2.0) |
| image.analyze.face-embed | P2 | — (gap) | — |

Count: 34 utilities (7 P0, 16 P1, 11 P2). 32 are covered and 2 are gaps.

## Projects

| Name | Code license | Weights license | Activity | Role | Reason |
|---|---|---|---|---|---|
| Transformers | Apache-2.0 | Apache-2.0 (SAM 2.1, Grounding DINO, Qwen3-VL, DA-V2-Small, SigLIP 2), MIT (Florence-2) | 170k stars, push 2026-12-18, v5.27.1 | chosen (9) | One runtime with native ports of all the understanding models, using safetensors |
| Diffusers | Apache-2.0 | Apache-2.0 (FLUX.2-klein-4B, Z-Image), OpenRAIL++-M (Marigold) | 35.1k, 2026-12-18, v0.43.0 | chosen (8) | The reference diffusion library. One Apache model covers generation, editing and inpainting |
| Spandrel | MIT | BSD-3 / Apache-2.0 / MIT per model. GFPGAN and DDColor: see risks | 321, 2026-04-12, v0.4.2 | chosen (8) | One loader for 40+ restoration architectures. Used by ComfyUI and A1111 |
| rembg | MIT | MIT (BiRefNet), Apache-2.0 (ViTMatte) | 26.3k, 2026-12-17, v2.0.93 | chosen (4) | The standard background-removal CLI: ONNX, CPU, batch and server modes |
| MediaPipe | Apache-2.0 | Apache-2.0 | 38.2k, 2026-12-18, v1.4.0 | chosen (3) | Fast CPU face, face-mesh and pose models, with wheels for macOS arm64 and Linux |

**Risks**
- **rembg:** the default model `bria-rmbg` needs a paid BRIA licence for commercial use, so always pin `birefnet-general`.
- **Diffusers:**
  - FLUX.2-klein-9B, FLUX.2-dev and FLUX.1-dev are non-commercial, so pin the 4B model.
  - Klein 4B needs about 13 GB of VRAM and is slow on CPU or MPS.
  - Marigold's OpenRAIL++-M licence adds use restrictions.
- **Spandrel:**
  - Most weights are pickle `.pth` files. Convert them to safetensors and pin their hashes.
  - The maintainer base is small.
  - The GFPGAN licence includes NVIDIA StyleGAN2 and CC BY-NC-SA DFDNet components.
  - DDColor is Apache-2.0 upstream and on its model card, but Spandrel's vendored copy says "academic and non-commercial use only". Clarify before shipping.
- **Transformers:** Depth Anything V2 Base and Large are CC-BY-NC, so use Small only.

## Gaps

- **image.generate.relight:** IC-Light is a Gradio demo with an unstated weights licence and no activity since 2025-02. Instruction editing with FLUX.2 klein is an untested stopgap.
- **image.analyze.face-embed:** the reference face-recognition models (InsightFace) are non-commercial, and no permissive model of similar quality was found.

## Considered, not chosen

- **ComfyUI** (GPL-3.0): could run every generative workflow as a service. It is GPL and a graph runtime, and Diffusers covers the same models.
- **InvokeAI** (Apache-2.0): an app-first UI and server built on Diffusers.
- **IOPaint** (Apache-2.0): a good object-removal CLI, but archived. LaMa runs through Spandrel instead.
- **Real-ESRGAN** (BSD-3): the source of the upscale weights. Inactive since 2024.
- **GFPGAN** (Apache-2.0 plus third-party components): the source of the face weights. Inactive since 2024.
- **CodeFormer** (S-Lab): better face restoration, but non-commercial.
- **SAM 3** (SAM License): single-model text segmentation. Custom licence with gated weights, so it needs legal review.
- **SAM 2** (Apache-2.0): upstream of the chosen checkpoint. The Transformers port is used.
- **BiRefNet** (MIT): upstream of the background model. rembg ships it as ONNX.
- **Depth Anything V2** (Apache code): Base and Large weights are CC-BY-NC.
- **Depth Anything 3** (Apache code): metric and multi-view depth. DA3-BASE is Apache and a possible upgrade; it needs its own package.
- **Depth Pro** (Apple): sharp metric depth, but the weights are research-only (apple-amlr).
- **IC-Light** (Apache code): the known relighting model. Unclear weights licence, demo only, inactive.
- **DSINE** (custom): strong normal estimation. Custom licence, inactive.
- **InsightFace** (MIT code): face detection and recognition, but the weights are non-commercial.
- **Ultralytics YOLO** (AGPL-3.0): detection, segmentation and pose. AGPL.
- **stable-diffusion.cpp** (MIT): GGUF generation on CPU or Metal without Python. A possible low-resource generation option.
- **mflux** (MIT): MLX generation for Apple Silicon. macOS only.
- **Upscayl** (AGPL-3.0): a desktop GUI, not headless.
- **chaiNNer** (GPL-3.0): a node GUI. Spandrel is its headless model loader.
- **transparent-background** (MIT): an InSPyReNet CLI. rembg offers more models.
- **OpenCLIP** (MIT): CLIP embeddings. SigLIP 2 already runs in Transformers.
- **Recognize Anything** (Apache-2.0): a dedicated tagger, inactive since 2025-02.
- **OpenCV Zoo** (Apache-2.0): YuNet face detection. MediaPipe also covers landmarks and pose.
- **DeOldify** (MIT): a colorizer, archived.
