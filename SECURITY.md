# Security

## Reporting a vulnerability

**Please don't open a public issue.** Report it privately through GitHub:
[Report a vulnerability](https://github.com/imagine-art/CreativeWorkshop-for-Agents/security/advisories/new)
(repository → Security → Report a vulnerability).

Include what you found, how to reproduce it, and what an attacker could do with it. We'll confirm
we received it, keep you updated, and credit you in the advisory unless you'd rather stay anonymous.

## What's in scope

CreativeWorkshop runs third-party tools on files people give it, so these matter most:

| Area | Examples |
|---|---|
| **Escaping the sandbox** | a provider reaching the network or files outside its workspace despite `network: none` |
| **Malicious input files** | a crafted image, video, PDF or font that makes a provider run code, or the engine misbehave |
| **Supply chain** | an unpinned or tampered dependency, model weights that execute code (we only accept safetensors/ONNX) |
| **Recipes and manifests** | a recipe or `machine.yaml` that makes the engine read or write outside the project |

Vulnerabilities in an upstream tool itself (FFmpeg, Pillow …) should also be reported to that
project. Tell us too, so we can pin a fixed version.

## Supported versions

Until the first stable release, only the latest commit on `main` receives security fixes.
