# Chapter 10 exercise: check an image edit request before it is sent

Trailhead's catalogue tool lets staff upload a product photo, an optional mask and a prompt. A rejected request
wastes time, and an accepted request with a wrong mask wastes money. Write the local check.

## Task
Finish `check_edit_request` in `starter_edit_request.py`. It returns a list of problem messages; an empty list
means the request can be sent. Report every problem, in the order of the rules.

| # | Rule | Message | Where the rule comes from |
|---|---|---|---|
| 1 | The prompt is not empty | `prompt is required` | The edit API modifies images "based on text prompts you provide" |
| 2 | 1 to 16 input images | `send 1 to 16 input images` | "You can provide up to 16 input images" |
| 3 | Every input image is a PNG or JPG file | `image 2 must be a PNG or JPG file` | "must be a PNG or JPG file" |
| 4 | `n` is between 1 and 10 | `n must be between 1 and 10` | "between one and 10 images in a single API call" |
| 5 | A mask is a PNG file | `mask must be a PNG file` | "The mask must be a PNG file" |
| 6 | A mask has an alpha channel | `mask has no alpha channel` | The edit area is marked by "fully transparent pixels (alpha of zero)" |
| 7 | A mask has the dimensions of the first image | `mask is 512x512 but the image is 1024x1024` | "have the same dimensions as the input image" |

Source of the quoted wording: <https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e> (sections
"Call the image edit API" and "Mask", page updated 2026-11-24). The documentation also limits each input image to
less than 50 MB; that rule is left out here.

One rule belongs to this exercise and not to the API: with a mask, the first image must be a PNG, so that both
headers can be compared (`with a mask, the first image must be a PNG`). The API itself also accepts JPG input.
Rules 6 and 7 are skipped when rule 5 fails.

## Run
From the repository root:
```
python -m pytest -q exercises/ch10
```
The 8 tests fail with `NotImplementedError` until you write the function. They build 33-byte PNG headers in memory;
no image file and no Azure resource is needed.

## Help
- `png_info(data)` in `src/python/trailhead_ai/ch10_image_request.py` returns `(width, height, has_alpha)`.
- `PNG_SIGNATURE` and `JPEG_SIGNATURE` are the first bytes of each file type.
- Reference solution: `solutions/ch10/edit_request.py`; its recorded test run is in `solutions/ch10/VERIFIED.md`.
