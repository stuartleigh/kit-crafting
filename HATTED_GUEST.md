# The Hatted Guest · Bedrock 1.0.0

This standalone Bedrock adaptation uses RekerCraft’s Forge 0.11.0 mod with permission. The original assets remain All Rights Reserved. The resource pack includes the [original sound credits](hatted_guest_rp/SOUND-CREDITS.md).

## First visit

1. Open [The Hatted Guest download](https://stuartleigh.github.io/kit-crafting/#hatted-guest) with Minecraft Bedrock 26.0 or later. Let both packs finish importing.
2. Create a test world or copy an existing world. Activate **The Hatted Guest • Behaviour** and confirm **The Hatted Guest • Resources** is active. The pack uses stable scripting APIs and requests no experimental features.
3. Play in Survival in the Overworld on Easy, Normal or Hard. A Worn Programme appears in your inventory. Use it to read the four pages. Paper and red dye craft a replacement.
4. Stay near a house with a wooden door, windows, stairs or a ladder. Leave an open area outside. The first automatic visit is due after 90 seconds of active play and may be sound alone. Finishing the programme for the first time can trigger an earlier scare.

The Guest can open wooden doors. Glass breaking is off by default. To enable it, run `/scriptevent hattedguest:control glass on`. A window reach can then remove one glass block or pane in Survival when mob griefing is enabled. Use `glass off` to reverse the setting.

## Story and co-op

The opening act focuses on distant appearances and music. House visits, parcels and breathing unlock after 15 minutes. Trials and hunts join the rotation at 30 minutes. At 55 minutes the next suitable encounter starts the finale. Survival is required for trials. In Adventure the other encounters still work.

All participating players share one story. Stay within 32 blocks of one another when an encounter starts. The story waits for missing, sleeping or dead partners. If someone leaves permanently, run `/function hattedguest/regroup` with the remaining players present. This keeps completed rounds. Reloading the world clears the current encounter and preserves story progress.

- **Hide and seek** gives you 12 seconds to hide and 24 seconds to stay hidden. Use a solid wall. Stay within 40 blocks of the starting point.
- **Statues** lets you move while the waltz plays. Freeze when it stops. You can turn your head. Two broken freezes across the party lose the round.
- **Stare** requires everyone to look at the Guest’s face together for six continuous seconds. Keep more than three blocks away.

A lost trial starts a hunt. Break line of sight for eight seconds to escape. Hitting the Guest starts the chainsaw. Completing the three final rounds awards each player the Last Ticket and ends automatic visits.

## Optional testing commands

Run these as a player with commands enabled. Forced scenes replace the current encounter. Use a disposable world for testing the finale.

| Command | Effect |
| --- | --- |
| `/function hattedguest/status` | Show story time, party size, scene and final rounds |
| `/function hattedguest/behind` | Try an immediate appearance in open terrain |
| `/function hattedguest/window` | Scratch at nearby glass |
| `/function hattedguest/door_entry` | Knock three times and try to enter |
| `/function hattedguest/rage` | Begin a chainsaw chase |
| `/function hattedguest/finale` | Begin or resume the final three rounds |
| `/function hattedguest/stop` or `/function hattedguest/start` | Pause or resume the story |
| `/function hattedguest/reset` | Erase shared story progress and return to the opening grace period |
| `/scriptevent hattedguest:control time 30` | Set active minutes to 30 without clearing previous wins |
| `/scriptevent hattedguest:control pace 15` | Set the ordinary encounter interval to 15 seconds. Use 0 for normal timing |
| `/function hattedguest/help` | List all scene names and controls |

## How this adaptation differs

The Bedrock model uses fitted cuboids, projected original textures, the 42 original bones and an extra bone for the saw. The six original animation clips drive the main poses. Crawling, swimming, reaching and chainsaw handling use additional Bedrock poses. [Model preview](site/hatted-guest.png)

Native Bedrock navigation and scripted movement approximate the Forge AI. Doorways, ladders, water, high ground, climbing and low ceilings may behave differently. The special Java boat-cutting sequence is omitted. The programme uses Bedrock forms and a sound and title reveal. A title and ticket replace the custom Java advancement. The English and Russian text and the 33 active audio recordings come from the JAR.

The automated checks cover pack contents, scripts, timing, trial rules and a simulated world. Actual Bedrock import, visuals, audio playback, pathfinding and multiplayer networking still need an in-game check.

## Local build

Run `python3 scripts/package_hatted_guest.py` to validate and package the existing source folders. Run `node --test tests/hatted_guest.test.mjs` to exercise the story and simulated world.

To regenerate the art, animations, audio and localisations from the original file, run these commands from the project root.

```sh
uv run --with numpy --with pillow --with scipy scripts/hatted_guest_assets.py ~/Downloads/hatted-guest-forge-1.20.1-0.11.0.jar
uv run --with numpy --with pillow --with scipy scripts/hatted_guest_render.py
python3 scripts/package_hatted_guest.py
```
