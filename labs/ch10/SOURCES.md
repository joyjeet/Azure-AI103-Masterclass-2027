# Chapter 10 sources (all fetched 2026-12-14)

| URL | Page date (`updated_at`) | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e | 2026-11-24 | `client.images.generate` call and arguments; `model` = deployment name; base64 `b64_json` output, no URL; options `size`, `quality`, `n`, `output_format`, `output_compression`, `background`, `stream` / `partial_images`; custom size limits; keyless client (`get_bearer_token_provider`, scope `https://ai.azure.com/.default`, `base_url .../openai/v1/`); image edit API (multipart form data, up to 16 input images, PNG or JPG, `mask` rules, `input_fidelity`); `contentFilter` error bodies; common errors (`DeploymentNotFound`, 429); the notice that `dall-e-3` was retired on 2026-03-04; typical generation time |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/video-generation | 2026-11-24 | Asynchronous job model; `client.videos.create`, `retrieve`, `download_content(variant="video")`, `remix(video_id, prompt)`; job states; `input_reference` and the size-match rule; accepted reference types; remix guidance (one adjustment); content restrictions; `pip install openai --upgrade` note; typical generation time; preview status |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses | 2026-08-18 | The `image_generation` tool of the Responses API (mentioned as further reading only) |
| https://learn.microsoft.com/en-us/azure/foundry-classic/foundry-models/concepts/content-filter | 2026-10-19 | Content filtering applies to prompts and outputs of image generation models; harm categories |
| https://learn.microsoft.com/en-us/azure/foundry-classic/openai/concepts/content-credentials | 2026-11-24 | Content Credentials (C2PA manifest) are applied automatically to generated images. Published under the classic documentation only |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/gpt-4-v-prompt-engineering | 2026-11-24 | Further reading on image prompts |

## Notes for the reviewer
- The video page is inconsistent with itself: the REST quickstart uses `/openai/v1/video/generations/jobs` with
  `n_seconds`, `width`, `height`, `inpaint_items` and the state `succeeded`; the API reference section uses the v1
  `videos` API with `seconds`, `size`, `input_reference` and the state `completed`. Its lists of supported
  resolutions and durations also differ between sections. The chapter teaches the v1 SDK shape and asks no question
  about durations or resolutions.
- The image page names two different roles for keyless access (`Cognitive Services User` in the prerequisites,
  `Cognitive Services OpenAI User` in troubleshooting). The chapter asks no question about the role name.
- The page shows the image edit call only as REST (`requests`), so `edit_image_mask.py` uses REST with a bearer
  token. `client.images.edit` of the OpenAI SDK was not verified from a Microsoft page and is not taught.
- `edit_image_mask.py`: auth not confirmed by documentation. The page's image edit examples use the `api-key` header
  only; the bearer token with scope `https://ai.azure.com/.default` on the `images/edits` route is untested. Settle it
  when the lab runs (fact check 2026-12-14, row 2.5). Resolution pass 2026-12-14: the image and audio REST reference
  (https://learn.microsoft.com/en-us/azure/foundry/openai/reference, 2026-06-24) says an API call can authenticate
  with a Microsoft Entra token in the `Authorization: Bearer` header, so the header form is documented in general.
  The scope on this route is still unconfirmed until the lab runs. `client.images.edit(..., mask=...)` exists in the
  `openai` package source (`src/openai/resources/images.py`, main on 2026-12-14); it is still not taught.
