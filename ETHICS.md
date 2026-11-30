# Ethics

## Consent record
No real person's face, likeness or voice appears. The characters are an illustrated lion and mouse. The narrator voice is a stock Gemini TTS voice ("Kore"), not a clone of any person. If this changes (for example a relative records the narration), record their name, date and written/recorded consent here before generating anything.

## Source story
Aesop's fable "The Lion and the Mouse" (traditional, public domain). The English subtitles follow a standard public-domain retelling. The Amharic narration was written for this film. A native-reader proof-pass is still outstanding.

## Licences (checked 30 Nov 2026)

| item | licence | checked on | source |
|---|---|---|---|
| FLUX.1 schnell weights | Apache 2.0 | 2026-11-30 | Hugging Face / Black Forest Labs model card |
| FLUX.1 schnell via Workers AI | Apache 2.0 weights + Cloudflare Workers AI terms; Workers AI page marks this model zero data retention | 2026-11-30 | https://developers.cloudflare.com/workers-ai/models/flux-1-schnell/ |
| FLUX.2 klein | not used | — | — |
| Gemini 3.8 Flash TTS output | Google Gemini API / AI Studio terms (free tier may use prompts to improve services; no private family data was sent) | 2026-11-30 | Google AI Studio terms |
| ACE-Step 1.5 | not run yet; brief: open weights, outputs usable commercially | — | — |
| Wan 2.2 | not run yet; brief: Apache 2.0 | — | — |
| FFmpeg | LGPL or GPL depending on the local build | 2026-11-30 | FFmpeg legal |
| This repository's code | see the GitHub repo licence if set; treat pipeline scripts as the author's unless otherwise marked | 2026-11-30 | — |

## Data sent to hosted endpoints
Only storyboard prompts and Amharic narration lines (a public-domain fable). No private family names, faces, or recordings.

## Labelling plan
- End card shows "Made with AI" plus `end_card_text` from the storyboard on both exports.
- Platform AI / altered-content label switched on when posting.
- SynthID / C2PA metadata left intact where the providers add it.
- Style prompts describe qualities (black ink, bold contour lines, cross-hatching, white paper) and do not name a living artist. The look was chosen from a reference pen-and-ink drawing of a fox and crow, but that image is not fed to any model and is not copied; the prompts describe technique only.
