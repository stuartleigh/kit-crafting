# Hatted Guest 0.4.4 — sound sources

The following source recordings are CC0 1.0 (public-domain dedication), as
declared on each creator's linked page, checked on 2026-09-06. They may be
modified and redistributed, including in commercial games and videos.
License: https://creativecommons.org/publicdomain/zero/1.0/

| Creator | Source | Used for | Processing |
| --- | --- | --- | --- |
| GboxMikeFozzy | https://opengameart.org/content/footsteps-0 | footstep_1–6; ladder_steps_2 | Mono conversion, filtering, level adjustment, assembly |
| Kenney | https://kenney.nl/assets/impact-sounds | footstep_wood_1–5; ladder_steps_1 | Wood footfalls, mono conversion, filtering, level adjustment, assembly |
| mikeask | https://opengameart.org/content/steps-in-wood-floor | ladder_steps_3 | Recorded wooden-floor walking, speed adjustment, filtering, fades |
| HunteR4708 | https://freesound.org/people/HunteR4708/sounds/256513/ | knock_1–3 | Three excerpts from real door knocks, slight pitch change, short room reflections |
| timtube | https://freesound.org/people/timtube/sounds/169826/ | giggle_1–2 | Human laugh excerpts, lowered pitch, quiet detuned layer, short reflections |
| Juhani Junkala / SubspaceAudio | https://opengameart.org/content/horror-atmosphere | sting_1–2 | Short excerpts under the existing original warning accent; filtering and fades |

Freesound inputs are the public high-quality MP3 previews linked on their
sound pages, not the login-only WAV downloads. The source hashes and download
URLs are recorded in asset-work/sfx-sources/downloads.json in the source kit.
No voice cloning or copyrighted character dialogue is used.

The original crooked_waltz, chase, glass_scratch and applause recordings from
this project remain unchanged. Original synthetic knock/giggle/steps/sting
files remain unused fallbacks in the assets; sounds.json selects the new files.

To rebuild just this pass: python tools/build_sfx_assets.py
Run it after the older build_assets.py / build_story_assets.py generators,
which otherwise regenerate the early procedural effects. Input recordings
are included in the source kit under asset-work/sfx-sources. This script
does not regenerate geometry, animation, music or gameplay.

## Breathing scene (0.5.3)

- primbal, **horror breathing** (2023), CC0 1.0. Source: https://opengameart.org/content/horror-breathing
  Download: https://opengameart.org/sites/default/files/horrorbreathing.zip
  Used for breath. Downmixed to mono, filtered, faded, level reduced, encoded to Vorbis.
- qubodup / Iwan Gabovitch, **Ghost breath** (2010), CC0 1.0. Source: https://opengameart.org/content/ghost-breath
  Download: https://opengameart.org/sites/default/files/ghostbreath.flac
  Used for close_exhale. Sped up 1.25x, downmixed to mono, filtered, faded, level reduced, encoded to Vorbis.

License: https://creativecommons.org/publicdomain/zero/1.0/
Original recordings are included in the source archive under asset-work/sfx-sources/breath.

## Chainsaw rage (0.6.0)

- Joseph SARDIN / BigSoundBank, **Chainsaw (Starting), 0982**, CC0 (public domain).
  Source: https://bigsoundbank.com/tronconneuse-allumage-s0982.html
  Download: https://bigsoundbank.com/UPLOAD/mp3/0982.mp3
  License: https://bigsoundbank.com/licenses.html
  Real Stihl MS 260 recording; cut startup, seam-crossfaded engine loop, mono 44.1 kHz,
  filtering, transient control and Vorbis encoding. No character dialogue sampled.

Source recording and the page stating CC0 are included under asset-work/sfx-sources/chainsaw.
Rebuild only this accessory and audio with tools/build_chainsaw_assets.py.

## Pursuit voice (0.6.1)

Three new chase_voice phrases reuse the CC0 recordings by timtube (Freesound 169826,
human laughter) and primbal (OpenGameArt horror breathing), linked above.
Processing: excerpt selection, modest pitch reduction, quiet detuned layer,
short reversed breath onset, close reflections, controlled dynamics, mono Vorbis.
The original recordings and their provenance remain in asset-work/sfx-sources.
No cloned voices, character dialogue or external music used.
Rebuild only these voices: tools/build_chase_voice.py.

## Book reveal (0.10.2)

book_reveal.ogg reuses the existing CC0 laughter by timtube (Freesound 169826)
and horror breathing by primbal (OpenGameArt, linked above). Pitch-shifted vocal
layers, a reversed breath fragment, original synthesized descending throat tone
and dry impact; bounded dynamics, short fade, mono Vorbis. No cloned speech.
Rebuild: tools/build_book_reveal.py. Existing horror sounds are unchanged.
