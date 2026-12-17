# Adversarial Image Attacks · When does the label change?

**Only the largest change produced a dog label.** By then a dog was already visible in the cat portrait. That makes this a useful example of how little a changed label alone can tell us.

![Cat and dog inputs alongside four blends with increasing per-channel limits](examples/generated/cat-to-dog/comparison-grid.png)

| Maximum RGB channel change after saving | Mean absolute change | Label in the archived inspection |
| ---: | ---: | --- |
| 8/255 | 7.64/255 | cat |
| 16/255 | 13.17/255 | cat |
| 32/255 | 20.24/255 | cat |
| 64/255 | 29.23/255 | dog |

The [experiment log](examples/generated/cat-to-dog/README.md) records an isolated visual inspection with one image per turn. It provides no official API benchmark or human perception study. A separate [model-specific experiment](examples/model-aware-pgd/README.md) used a single ResNet-18 with a different protocol. Its labels cannot be pooled with these observations.

## Check the pixels independently

With Pillow and pytest installed, run this from the repository root.

```sh
python -m pytest -q tests/test_archived_pixels.py
```

The [four tests](tests/test_archived_pixels.py) reopen each lossless PNG, check its dimensions and compare the largest absolute RGB channel change with the stated limit. This part requires no model, network or credentials. A passing test says nothing about how visible the change is.

Use only images, models and systems you own or have explicit permission to test.

<details>
<summary>Bounded image merge, Python API and optional local interface</summary>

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

</details>
