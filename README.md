# Adversarial Image Attacks

This package creates a lossless PNG by moving a base image toward a guide
image while enforcing a per-channel L-infinity limit. The output is an
experimental candidate, not a guaranteed adversarial attack.

## What can be verified from the archive?

Two questions are easy to conflate. How much did the saved pixels change? Did a particular classifier change its answer? The first can be checked from the files alone. The second depends on the model and the evaluation protocol.

The [cat and dog example](examples/generated/cat-to-dog/README.md) includes both inputs, four outputs and the original measurements. In an environment with Pillow and pytest, run the archive check from the repository root.

```sh
python -m pytest -q tests/test_archived_pixels.py
```

The [four cases](tests/test_archived_pixels.py) reopen the stored PNGs, compare image dimensions and check the reported maximum absolute change over all RGB channels. They require no model, credentials, inference service or network connection. A passing comparison does not establish that a human observer would miss a change.

## Quick start

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

advmerge cat.jpg dog.png candidate.png \
  --strength 1 \
  --epsilon 8/255
```

The base image controls the output size. Output must be PNG so compression does
not change the perturbation. Existing files are preserved unless you pass
`--force`.

## Local UI and OpenAI evaluation

The optional UI requires Python 3.10 or later. Configure `OPENAI_API_KEY` privately in your environment only if you intend to run external evaluation.

```bash
python -m pip install -e '.[ui]'
advmerge-ui
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860), upload a base and guide
image, and generate a candidate. Candidate generation stays local. Model
evaluation sends the base and candidate to OpenAI in two independent requests
using the model configured in [vision.py](src/adversarial_image_attacks/vision.py).
Confirm the selected model is available to your account before evaluation.

For a targeted test, choose the target label before evaluation. A success
signal requires the base not to match the target and the candidate to match it.
API evaluation may incur charges. Never commit an API key.

## Method

```text
candidate = base + strength * (guide - base)
delta     = clip(candidate - base, -epsilon, epsilon)
output    = clip(base + delta, 0, 1)
```

`strength` controls movement toward the guide. `epsilon` sets the maximum
change to any RGB channel. The guide can be center-cropped with `cover` or
resized directly with `stretch`. Transparent images are composited over white
by default.

## Python API

```python
from PIL import Image
from adversarial_image_attacks import merge_images

with Image.open("cat.jpg") as base, Image.open("dog.png") as guide:
    candidate = merge_images(base, guide, epsilon=8 / 255)

candidate.save("candidate.png", format="PNG")
```

## Example result

![Cat-to-dog comparison](examples/generated/cat-to-dog/comparison-grid.png)

In the included experiment, every PNG respected its requested pixel budget.
An isolated vision check kept the `cat` label through `32/255`. At `64/255`,
the label changed to `dog`, but the image was already a visible cat-dog
composite. This was a label-change signal, not a stealthy adversarial success.
It was not an official OpenAI API evaluation.

See the [full experiment](examples/generated/cat-to-dog/README.md) for prompts,
measurements, images, and reproduction steps.

## Model-aware example

The [targeted PGD examples](examples/model-aware-pgd/README.md) attack one exact
ResNet-18 model without blending a guide image. Three saved PNGs changed the
model's top-1 class with maximum per-channel changes of only `1/255` or `2/255`.
The results were rechecked after PNG reload and CPU inference.

## Limits and responsible use

Attack success depends on the model, preprocessing, prompt, objective, and
pixel budget. One changed response is not evidence of a reliable attack. The UI
tests multimodal vision behavior, not text-only language models.

Use this project only with images, models, and systems you own or are explicitly
authorized to test.
