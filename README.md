# Kit's Minecraft Mods

Pit Crew, World of Minecraft and The Hatted Guest target Bedrock. The other packs target Minecraft Education 26.32.

Each add-on has its own behavior pack, resource pack and version.

| Mod | Contents | Source directories |
| --- | --- | --- |
| Kit Crafting | Battleaxes, recipes, Chaos Crafting Table and Netherite Stairs | `kit_crafting_bp/`, `kit_crafting_rp/` |
| Horror Kids | Blantern, Toorantula Teerantula, the Kraken boss and The Light Saver | `horror_kids_bp/`, `horror_kids_rp/` |
| [Sea Horror Kids](#sea-horror-kids) | Grabaneeta Fabaneeta and El Gran Maja | `sea_horror_kids_bp/`, `sea_horror_kids_rp/` |
| [Sea Sea](#sea-sea) | Six sea creatures, five underwater bosses, the Bubble Gun, Diving Helmet and diver skin | `sea_sea_bp/`, `sea_sea_rp/`, `sea_sea_skins/` |
| Cat in the Hat: Deep Down Secrets | The Cat points by day and hunts players at night | `deep_down_secrets_bp/`, `deep_down_secrets_rp/` |
| Cat In the Hat: Horror Server | Kit’s scary Cat, Thing 1 and Thing 2 | `horror_server_bp/`, `horror_server_rp/` |
| Poppy Playtime Kit Version | PJ Pug-a-Pillar, both CatNaps, both Doeys, The Prototype, Kissy Missy, Huggy Wuggy, both versions of Mommy Long Legs, Miss Delight, The Doctor, Yarnaby, Bobby BearHug and DogDay | `poppy_playtime_kit_bp/`, `poppy_playtime_kit_rp/` |
| Harry Disease | Elder Wand, Cloak of Invisibility and Resurrection Stone | `harry_disease_bp/`, `harry_disease_rp/` |
| Folklore Legends | Curupira, Saci, Cuca and Mula sem Cabeça from Brazilian folklore | `folklore_legends_bp/`, `folklore_legends_rp/` |
| Kit-Pop Demon Hunters | Eight skins, three weapons, demon packs, Gwi-ma and the Encore disc | `kit_pop_bp/`, `kit_pop_rp/`, `kit_pop_skins/` |
| World of Minecraft | Bolt’s rescue, three quest givers and Elite challenges for Bedrock | `world_of_minecraft_bp/`, `world_of_minecraft_rp/` |
| [The Hatted Guest](HATTED_GUEST.md) | A survival horror story with house visits and three co-op trials for Bedrock | `hatted_guest_bp/`, `hatted_guest_rp/` |
| [Kit of Kitten](#kit-of-kitten) | Jumbo Josh, Hijacked BanBan and Zolfius | `kit_of_kitten_bp/`, `kit_of_kitten_rp/` |
| [Rainbow Friends](#rainbow-friends) | Red, Green, Blue, Orange, Purple and their spawn eggs | `rainbow_friends_bp/`, `rainbow_friends_rp/` |
| [Pit Crew](#pit-crew) | Copperback mining companions, lit tunnels and ore collection for Bedrock | `pit_crew_bp/`, `pit_crew_rp/` |

Use any combination of mods in the same world. Horror Kids does
not require Kit Crafting. From Horror Kids 1.3.0, its own stable
`@minecraft/server` 2.0.0 module handles midday swarms. Version 1.4.0 adds
Blantern fireball effects to the same module. Add future recipes to
`kit_crafting_bp/recipes/` and future horror mobs to `horror_kids_bp/entities/`.
All Horror Kids mobs use the `horror_kids:` namespace.

Toorantula now uses the `horror_kids:` namespace. Old Kit Crafting spider entities
and spawn eggs are not migrated; spawn a new Toorantula after switching packs.

## Pit Crew

[Animated preview](artifacts/pit-crew.gif) · [Model views](artifacts/pit-crew.png)

Copperback is an original cave beetle inspired by the mining jobs in
[RedDude’s worker video from 4:40](https://www.youtube.com/watch?v=HQVBCSVxztk&t=280s).
Open `dist/Pit-Crew-1.0.2.mcaddon` in Bedrock 1.26.0 or later and activate
**Pit Crew** in Behavior Packs. Check that its Resources pack is active.
No experimental toggles are required. Use a copy of your world for the first dig.
The scripts and archives have automated checks. Bedrock playtesting is still needed.

**Recruit a partner.** Use an iron pickaxe on a creeper before it explodes.
Survival spends the pickaxe, including any enchantments, so bring a spare.
On touch screens without a Use button, crouch and hit it once with the pickaxe.
In Creative, place a **Copperback Spawn Egg** or use
`/summon pit_crew:copperback ~ ~ ~3` with cheats, then interact once to claim it.

| Action | Result |
| --- | --- |
| Use a stick on the side of a stone wall | Dig a 3×3 tunnel straight into the wall at the height of the ground beside it. Copperback puts a torch at the floor edge every six blocks and stores the drops in its 27-slot pack. |
| Use a stick on ore | Collect up to 32 reachable, face-connected blocks of the same ore. The drops go straight to your inventory. |
| Tap a block with a stick in Survival | Give the same order if your device lacks a Use button. Empty-hand Use also works where supported. |
| Use an empty hand on a busy worker | Stop work and follow. Choose another wall to turn. |
| Interact while crouching | Sit and stay, or stand and follow. |
| Interact while idle, or hold a non-pickaxe item while digging | Access the backpack. Use any pickaxe on the worker to quick-collect what fits. |
| Hit a nearby monster | Active workers stop digging to help fight. They leave creepers alone. |

Each order goes to a free, standing partner within 16 blocks. For three parallel
tunnels, tap three wall blocks at least three blocks apart. Aim at one of the
bottom three blocks of a wall with room for Copperback to stand in front.

From 1.0.1, Copperback can walk over snow layers, grass, dirt paths and slabs,
hop up or down a one-block ledge and jump a one-block gap with a clear arc
and a safe landing. He tries another route if a block gets in the way. Keep
powder snow, liquids and low ceilings out of the route. High or enclosed ore
can still be out of reach. Workers use ordinary iron pickaxe drops without XP
or enchantments. A full destination leaves the next block intact.

**Sand and gravel.** From 1.0.2, Copperback pauses for falling sand, red sand
and gravel. He checks the space again, collects the fallen material in his
backpack and carries on without another tap. Ore still goes to your inventory.
If the column keeps moving for 15 seconds, he stops. Give a new order when
it settles. You can still stop him with an empty hand while he waits.

Mining requires Survival or Creative with mob griefing and tile drops enabled.
A tunnel ends after 48 rows or when it reaches open ground, an unsafe centre
floor, nearby liquid or a block outside the allowed list. **Loose ceiling**
warns of suspicious sand, suspicious gravel or pointed dripstone above the dig. **Stone and dirt in buildings can still be mined.**
Work stops when the owner leaves, changes dimension or moves over 56 blocks
away. After a reload, issue a new order. Sitting and stored cargo belong to the
entity and persist independently of the order.

## Rainbow Friends

[Download Rainbow Friends](https://stuartleigh.github.io/kit-crafting/#rainbow-friends).
Open the `.mcaddon` in Minecraft Education and activate both
packs. Search Creative for **Red Spawn Egg**, **Green Spawn Egg**,
**Blue Spawn Egg**, **Orange Spawn Egg** or **Purple Spawn Egg**. Use the eggs on open ground
with at least three blocks of headroom. None of the five spawns naturally.
With cheats on, use the commands below.

| Mob | Health | Base damage | Summon command |
| --- | --- | --- | --- |
| [Red](artifacts/rainbow-friends-red.gif) | 15 hearts | 2 hearts | `/summon rainbow_friends:red ~ ~ ~5` |
| [Green](artifacts/rainbow-friends-green.gif) | 20 hearts | 3 hearts | `/summon rainbow_friends:green ~ ~ ~5` |
| [Blue](artifacts/rainbow-friends-blue.gif) | 25 hearts | 9½ hearts | `/summon rainbow_friends:blue ~ ~ ~5` |
| [Orange](artifacts/rainbow-friends-orange.gif) | 12 hearts | 5 hearts | `/summon rainbow_friends:orange ~ ~ ~5` |
| [Purple](artifacts/rainbow-friends-purple.gif) | 18 hearts | 5 hearts | `/summon rainbow_friends:purple ~ ~ ~5` |

All five attack Survival and Adventure players on Easy or higher. Red chases
players he spots within 16 blocks. When he pulls his right glove back, dodge
the punch. It lands 0.45 seconds into the animation.

Green wanders blind. Stay more than two blocks away, even behind him.
A solid wall blocks his reach. He holds one player for 1.25 seconds,
squeezes once after 0.7 seconds and lets go. You can still fight back.
Killing Green breaks the grip. After release you have three seconds to
escape before any Green can grab you again.

Blue waves when idle. He chases players he sees within 20 blocks. Crouch
and stand still to hide from him. When he raises both arms, step away
before his slam lands. On Normal without armour or effects, a player at
10 hearts survives with half a heart. At 9½ hearts or less, the hit is
fatal. Armour, effects and difficulty can change the damage.

Orange wanders peacefully until a player comes within four blocks on
open ground. Watch for him to crouch. He jumps after 0.3 seconds and
snaps his jaws 0.4 seconds later. Sidestep or get behind a solid wall
to dodge. He rests for two seconds after each pounce.

Purple hides under a floor grate with just his eyes showing. His spawn
egg includes the vent and leaves your blocks intact. Get within 2¼ blocks
and the grate opens. Step sideways a full block before his hands close
0.55 seconds later, or he’ll pull you in and hit once. After he ducks
back inside, you have three seconds to get away.

## Kit of Kitten

[Download Kit of Kitten](https://stuartleigh.github.io/kit-crafting/#kit-of-kitten).
Open the add-on in Minecraft Education and activate both packs.

Search Creative for each mob’s **Spawn Egg** or use the commands below with
cheats enabled. None of the three spawns naturally.

| Mob | Health | Base damage per hit | Summon command |
| --- | --- | --- | --- |
| [Jumbo Josh](artifacts/jumbo-josh-attacks.gif) | 20 hearts | 2½ hearts | `/summon kit_of_kitten:jumbo_josh ~ ~ ~5` |
| [Hijacked BanBan](artifacts/hijacked-banban-attacks.gif) | 15 hearts | 1 heart | `/summon kit_of_kitten:hijacked_banban ~ ~ ~5` |
| [Zolfius](artifacts/zolfius-attacks.gif) | 20 hearts | 10 hearts | `/summon kit_of_kitten:zolfius ~ ~ ~5` |

Josh alternates a right hook with a two-handed slam. BanBan lashes out with
his tongue, then swipes with his left hand. [Zolfius drifts just above the ground](artifacts/zolfius-hover.gif).
This four-block-tall ghost alternates a dive with a sideways sweep.
Watch for the windup and step back before the hit lands 0.8 seconds into either attack. Each attack
hits one target. Difficulty, armour and effects can change the damage.

On Easy or higher, all three slowly pursue nearby Survival and Adventure players,
friendly mobs and neutral mobs. They ignore each other and hostile monsters,
even if hit. Targeting uses Minecraft Education's family tags, so other add-ons
can affect which mobs they recognise.

## World of Minecraft

[Download World of Minecraft](https://stuartleigh.github.io/kit-crafting/#world-of-minecraft)
and open the add-on in Minecraft Bedrock. Activate both packs. On open ground
in the Overworld, look for gold **!** marks. Talk to Tinker Pip to rescue Bolt,
Ranger Fern for adventures or Captain Flint for Elite challenges. Use **Find
quest givers** in the Quest Book to locate the camp. Friends can share a camp
while keeping their own progress and rewards.

Run `make publish MOD=world-of-minecraft` from a clean release on main.
Automated tests simulate gameplay. In-game compatibility still needs checking.

## Kit-Pop Demon Hunters

![The Hunters, three demons, Gwi-ma and the Saja Boys above the weapons and disc](site/kit-pop.png)

Open the Kit-Pop **.mcaddon** in Minecraft Education and activate both world packs.
Open the separate **SKINS .mcpack** to choose a Hunter (Zoey, Rumi or Mira) or one
of the Saja Boys (Romance, Baby Saja, Jinu, Abby or Mystery) in the skin picker.

![Zoey, Rumi and Mira from left to right, each shown from the front and back](artifacts/kit-pop-hunters.png)

[![Romance, Baby Saja, Jinu, Abby and Mystery from left to right](artifacts/kit-pop-saja-boys.png)](artifacts/kit-pop-saja-boys-views.png)

With cheats on, run `/function kitpop` for all three weapons, both kinds of
spawn egg, **Encore** and a jukebox. Place the jukebox and insert the disc
by hand. During the 48-second instrumental, any Kit-Pop demon within 12 blocks
of the jukebox centre dies,
including the boss. Players, pets and other monsters are safe. Eject the disc
to stop the effect, then put it back to play again.

For a local **Takedown** edition, run
`uv run scripts/kit_pop_takedown.py "/path/to/Takedown.mp3"`.
Open `dist/Kit-Pop-Demon-Hunters-Takedown-<version>.mcaddon` in Minecraft.
It uses the same pack and disc IDs, so existing Encore discs become Takedown
discs. The effect lasts for the recording's full duration unless you eject
the disc. Rebuild this edition after updates. The standard package and
website keep Encore and do not include the supplied recording.

![Three Jelly-inspired demon models wearing concert tees](artifacts/kit-pop-demons.png)

Look for long black hair, purple faces and concert shirts. On Easy or higher,
the demons appear outdoors after dark in groups of three to five.
Each has just one health point. Search Creative for **Kit-Pop** under Nature
or run `/function kitpop_eggs` for one **Gwi-ma Spawn Egg** and 24 **Demon
Spawn Eggs**. Each Demon egg picks one of Feedback, Static and Bass Drop
with equal odds. Only the Gwi-ma egg spawns the boss.

After updating from 1.0.8, activate both 1.0.9 world packs, reopen the world
and get fresh eggs. Use them on open ground away from a playing disc.
If `/function gwi_ma` is missing, check the behavior pack is active and try
`/summon kitpop:hollow_conductor ~ ~ ~8` with cheats enabled.
To summon a mob directly, use one of these commands.

| Command | Encounter |
| --- | --- |
| `/summon kitpop:feedback` | Follow the tears and two glowing pink lightsticks. Listen for a high chime when it falls. |
| `/summon kitpop:static` | The fastest demon wears a worried expression and waves one lightstick. |
| `/summon kitpop:bass_drop` | Look for raised claws on both sides of its face. The slowest demon hits hardest for 3 base damage. |
| `/function gwi_ma` | Gwi-ma appears eight blocks south of you. He has 90 hearts and calls up four Feedback Demons. Listen for rising notes before they appear and dodge when his grin opens. |

![Gwi-ma’s purple flames and snapping pink jaws, animated model preview](artifacts/kit-pop-gwi-ma.gif)

Give Gwi-ma room for his flames to spread about nine blocks across. Aim for
the centre of his grin. His outer flames extend beyond the hitbox. The original
`/summon kitpop:hollow_conductor` command still works at your location.

![Zoey's Throwing Knives, Rumi's Sword and Mira's Glaive](artifacts/kit-pop-weapons.png)

Try the boss outside the disc's range for a fight. Use **Rumi's Sword**
or **Mira's Glaive** up close. With **Zoey's Throwing Knives** equipped, aim at
a monster and press Use (right-click, left trigger or the touch Throw button).
Attack still swings them in melee. Each throw sends a spinning projectile
about 18 blocks, with a half-second cooldown. A hit deals 7 damage to monsters.
The script returns the knives to the used slot in Survival and Adventure.

Crafting table patterns use A for amethyst shard, D for diamond, S for stick,
I for iron ingot, R for redstone dust and a dash for an empty slot.

```text
Zoey's Throwing Knives    Rumi's Sword    Mira's Glaive    Encore
        I - I                - A -            - A D        - I -
        - A -                - D -            - S A        I A I
        I - I                - S -            S - -        - R -
```

Rebuild the skins, models and sprites with `uv run scripts/generate_kit_pop.py`.
Run `uv run scripts/compose_encore.py` for the original score, mob sounds and
a WAV preview in `dist/`. The record uses the standalone `ambient.tame` event
in `sounds.json` to route playback to `record.kitpop_encore`. No vanilla disc
files are replaced. The script checks the inserted disc and playback state
every four ticks after a player uses the jukebox. Hopper insertion doesn't
start the effect. Reinsert the disc after unloading the area or reloading the
world. Check audio routing, early ejection, skin import and combat in Education
26.32 in game. The automated tests use simulated gameplay events.

## Folklore Legends

![Curupira, Saci, Cuca and Mula sem Cabeça in the forest](site/folklore-legends.png)

[Watch Mula sem Cabeça gallop and rear](artifacts/mula-sem-cabeca.gif) · [Watch Curupira, Saci and Cuca](artifacts/folklore-legends-motion.gif)

Search Creative for each legend’s spawn egg or use the commands below with
cheats on. Mob and egg names are available in English and Brazilian Portuguese.

| Legend | Encounter | Command |
| --- | --- | --- |
| Curupira | Follow the flame crest in bright forests and jungles. His feet point backwards. He has 18 hearts, resists fire and strikes nearby monsters for 6 base damage. He leaves creepers alone. | `/summon folklore_legends:curupira` |
| Saci | Look for a red cap and swirling leaves in bright forests and jungles. He has 8 hearts and skips away on one leg when you come within 5 blocks. | `/summon folklore_legends:saci` |
| Cuca the Crocodile Witch | Look for white hair and yellow eyes in dark swamps on Easy or higher. She has 20 hearts and throws splash potions of Slowness at a distance and Harming up close. | `/summon folklore_legends:cuca` |
| Mula sem Cabeça (Headless Mule) | Look for glowing hooves in dark plains and savannas on Easy or higher. She has 24 hearts and charges players she spots within 20 blocks. When she rears up, dodge the 6-damage hoof strike. She is immune to fire and her flames leave the terrain untouched. | `/summon folklore_legends:mula_sem_cabeca` |

**[Watch Cuca brew a potion](artifacts/folklore-legends-brewing.gif)** (model preview).
Fill a cauldron with water and spawn Cuca beside it. Once a second she looks
for the nearest water-filled cauldron she can see within two blocks. When
she tips her gourd, watch the sparks above the cauldron for a clue. The
liquid keeps Minecraft’s own potion colour. **Jump into the centre of the
cauldron** to get the effect yourself, or collect a splash potion with a
glass bottle.

| Sparks | Potion | Chance per batch |
| --- | --- | --- |
| Blue | Slowness | 16% |
| Red | Healing | 16% |
| Green | Poison | 16% |
| Gold | Fire Resistance | 16% |
| Purple | Harming | 16% |
| Rainbow | Swiftness, Leaping, Regeneration, Strength or Water Breathing | 20% total, 4% each |

Each player gets the effect once per landing. Jump out and back in for
another dose. Jumping leaves the liquid in place, and everyone gets the
same effect, even with rainbow sparks. Healing and Harming act immediately.
After upgrading from 0.3.0, have Cuca brew a fresh batch to enable jumping.

Every bottle from one batch has the same effect. Empty the cauldron and
refill it with water for another roll. Cuca leaves empty cauldrons, lava,
powder snow and existing potions alone.

With mob spawning enabled, the legends can appear alone on the surface.
Wild legends can despawn at a distance. Eggs and summons give you persistent
legends. Keep Curupira away from Cuca and Mula sem Cabeça while inspecting
their models. He targets both as monsters.

Rebuild the four models and skins with `uv run scripts/generate_folklore_legends.py`.
Brewing uses the stable `@minecraft/server` 2.4.0 API. The lineup is a model
render. Natural spawns, movement, combat, brewing and cauldron landings
still need an in-game check in Minecraft Education.

## Harry Disease

![Elder Wand, Cloak of Invisibility and Resurrection Stone](site/harry-disease.png)

Craft each legendary item at a crafting table or find it under **Equipment**
in Creative. With cheats on, run `/function harry_disease` for the whole set.

```text
Elder Wand    Cloak of Invisibility    Resurrection Stone
D - -         W - W                    - - -
- S D         W W W                    - G -
- S -         W W W                    - - -
```

Use two diamonds (`D`) and two sticks (`S`) for the wand, eight blocks of
light blue wool (`W`) for the cloak and one gold nugget (`G`) for the stone.
Leave every `-` slot empty.

| Item | How to use it | Command |
| --- | --- | --- |
| Elder Wand | Use the wand to fire a wind charge wherever you aim. It recharges in half a second and needs no ammunition. | `/give @s harry_disease:elder_wand` |
| Cloak of Invisibility | Equip it in your chest slot. Your body vanishes, though other armour and held items remain visible. The cloak's effect fades within a second of removal. | `/give @s harry_disease:cloak_of_invisibility` |
| Resurrection Stone | Use the gold stone with an empty offhand to equip a Totem of Undying. Keep the totem in hand to survive a fatal hit. Using the stone consumes it outside Creative. | `/give @s harry_disease:resurrection_stone` |

The pack uses the stable `@minecraft/server` 2.0.0 API. Rebuild the original
item sprites and preview with `uv run scripts/generate_harry_disease.py`.
Both packs use the same standalone 256 × 256 `pack_icon.png` at their root.

## Poppy Playtime Kit Version

Use the **Spawn PJ Pug-a-Pillar** egg in Creative, or summon him with
`/summon poppy_playtime_kit:pj_pug_a_pillar` with cheats enabled.
Wild PJ is neutral. Use **one bone** on him to tame him. He follows his owner
and, on Easy or higher, bites mobs that hurt his owner or that his owner hits.
PJ can defend himself, too. His bite deals 4 base damage. Use a lead to take
either a wild or a tamed PJ for a walk.

**CatNap** pads around on four paws, swishes his tail and exhales red mist.
He nibbles for 1 base damage per hit, snapping his jaw twice and giving the
player Slowness for three seconds. **CatNap Hallucination** has
ash-grey fur, exposed ribs and a black mouth that tapers almost to his paws.
He chases faster. When his bite lands, his mouth stretches around you, his
ribs swell for a gulp, and he spits you forward. The bite inflicts Darkness
for three seconds.

Use their **Spawn CatNap** and **Spawn CatNap Hallucination** eggs in Creative,
or use `/summon poppy_playtime_kit:catnap` and
`/summon poppy_playtime_kit:catnap_hallucination` with cheats enabled.
Try each chase in Survival or Adventure on Easy or higher.

Use **Spawn Friendly Doey** and interact with him to play **Show hat trick**.
He lifts his bowler, squashes flat, springs upright and puts the hat back on.
Place him beside a closed door with a level floor and two air blocks on the
other side to see him slip underneath. In open space he performs in place.

Use **Spawn Monster Doey** to see his jaws open and three little dough heads
emerge one after the other. The reveal repeats in Creative. In Survival or
Adventure on Easy or higher, he pursues and bites players. The summon IDs are
`poppy_playtime_kit:friendly_doey` and `poppy_playtime_kit:monster_doey`.

**Kissy Missy** is a friendly, three-block-tall plush who swings her long arms as she walks.
Use **Spawn Kissy Missy** in Creative or `/summon poppy_playtime_kit:kissy_missy` with cheats enabled.

**Huggy Wuggy** chases players on Easy or higher and reaches out with both yellow mittens.
Use **Spawn Huggy Wuggy** or `/summon poppy_playtime_kit:huggy_wuggy`.

**Mommy Long Legs** wanders upright, then drops onto all fours to chase players
and stretches out a pink glove to strike. Use **Spawn Mommy Long Legs** in
Creative or `/summon poppy_playtime_kit:mommy_long_legs` with cheats enabled.
Try the chase in an open space in Survival on Easy or higher.

**Angry Mommy Long Legs** has a wide, toothy grin and longer arms. She reaches
with both hands at once. Use **Spawn Angry Mommy Long Legs** in Creative
or `/summon poppy_playtime_kit:angry_mommy_long_legs` with cheats enabled.

Use **Spawn Miss Delight** in Creative or `/summon poppy_playtime_kit:miss_delight`.
Switch to Survival or Adventure on Easy or higher. Keep her in view to freeze
her. Once everyone looks away, she can chase and lunge at players within 24 blocks.

Look for the **Toy Factory** in newly generated, flat plains. Spot the giant
duck on the roof, follow the assembly line and hunt for a hidden prize chest.
From 0.17.0, each new factory has one spot for each of the 15 characters. Come
within 12 blocks to wake a toy. Its floor tile lights up and stays lit, even
if you leave and return. Look for The Prototype in the tall hall at the back.
Previously placed factories keep their original layout.
In new factories from 0.14.0, head around the end of the workshop bookcase
and jump up the glowing steps near the prize chest to find the secret lab.
The Doctor wakes up on the lab level. His screen scans from side to side.
On Easy or higher, he chases visible Survival or Adventure players within
16 blocks and reaches out with his metal hand. Use **Spawn The Doctor**
in Creative or `/summon poppy_playtime_kit:doctor` with cheats enabled.

Follow the rainbow trail by Friendly Doey to the giant pink present.
**Yarnaby** hides inside. On Easy or higher he crawls after visible Survival
or Adventure players and splits his face open as he pounces. Use **Spawn Yarnaby**
in Creative or `/summon poppy_playtime_kit:yarnaby` with cheats enabled.
Rebuild his model and texture with `uv run scripts/generate_yarnaby.py`.

Climb the pink steps in Monster Doey’s room to find **Bobby BearHug** in
her bedroom. She's neutral and can't be led. On Easy or higher, she
fights back with a hug if you hit her. Use **Spawn Bobby BearHug**
in Creative or `/summon poppy_playtime_kit:bobby_bearhug` with cheats enabled.
Rebuild her model and texture with `uv run scripts/generate_bobby_bearhug.py`.

Look up above the orange and yellow sun beside the assembly line in a new
Toy Factory. **DogDay** hangs from the ceiling until you get within five
blocks. He drops onto his paws and chases visible Survival and Adventure
players on Easy or higher. Use **Spawn DogDay** in a room with 5 to 12
blocks of clear space between floor and ceiling to set up another ambush.
Tap the floor, a wall or the ceiling. Without a suitable ceiling, the
egg stays in your hand. The ceiling rule also applies to
`/summon poppy_playtime_kit:dogday`
with cheats enabled. Rebuild his model with `uv run scripts/generate_dogday.py`.

With cheats enabled, stand on level ground and run `/function toy_factory`.
It replaces blocks in a 29 × 37 area starting four blocks south (+Z) of you,
including two layers under the floor. Choose an empty spot away from builds.
To rebuild the structure file, run `uv run scripts/generate_toy_factory.py`.

**The Prototype (Experiment 1006)** tilts his jester mask, walks on eight jointed
metal legs and winds up a long claw before striking. Use **Spawn The Prototype**
in Creative or `/summon poppy_playtime_kit:prototype` with cheats enabled.
He stands nine blocks tall. Give him at least nine clear blocks overhead. On Easy or higher he pursues visible Survival
or Adventure players within 18 blocks.

## Cat In the Hat: Horror Server

From version 0.4.0, all three can spawn naturally in dark Overworld areas
where monsters spawn. Look on the surface at night or in an unlit cave,
with mob spawning enabled on Easy, Normal or Hard. Each spawns individually.
Thing 1 and Thing 2 each have twice the Cat's spawn weight. Natural spawns
can despawn when players move away.

Use the **Spawn Horror Server Cat in the Hat**, **Spawn Thing 1** and **Spawn Thing 2**
eggs in Creative to spawn the three characters. With cheats enabled, use
`/summon horror_server:cat_in_the_hat`, `/summon horror_server:thing_1` or
`/summon horror_server:thing_2`.

The Cat tilts his head while idle and walks with a long stride.
The Things sway in place and take quicker steps that bounce their hair.
All three wander until they spot a Survival or Adventure player within 32 blocks
on Easy, Normal or Hard. They pursue day and night, with a 40-block follow range
and up to 20 seconds of pursuit after losing sight. All three open wooden doors along their route.
The Cat and Thing 1 deal half a heart of base damage per hit. Thing 2 deals one
full heart. All three target players only, with 1.5 seconds between swings.
Version 0.3.0 adds a sweeping right-paw swipe for the Cat, a quick left jab for
Thing 1 and a two-handed shove for Thing 2.

[Attack preview](artifacts/horror-server-attacks.gif) · [Idle and walk preview](artifacts/horror-server-motion.gif) · [Model lineup](artifacts/horror-server-lineup.png)
The editable Bedrock geometry and PNG skins are under `horror_server_rp/models/entity/horror_server/`
and `horror_server_rp/textures/entity/horror_server/`. To regenerate them from the original
photo, run `python3 scripts/generate_horror_server.py portrait.jpg` with Pillow installed
and an upright, full-frame JPEG conversion of Kit’s IMG_3618.HEIC.

## Cat in the Hat: Deep Down Secrets

Use the **Spawn Cat in the Hat** egg in Creative or run
`/summon deep_down_secrets:cat_in_the_hat` with cheats enabled. By day the Cat strolls on land. Approach within six blocks and
he stops, turns toward a nearby player and raises his pointing glove. Once all
players are more than seven blocks away, he lowers his hand and wanders again. He fights back if a player hurts him.

At night he chases visible Survival or Adventure players within 16 blocks and
deals 1 base damage (half a heart) per melee hit. He has 60 HP (30 hearts). With mob loot enabled,
he drops 1–3 black wool and 1–3 white wool on death. At daylight he drops his night target.
When he raises his glove, the nearest player receives a private chat line.
When he acquires a target at night, the nearest Survival or Adventure player
within 16 blocks receives a chase line. Each encounter draws from short
excerpts of Dr. Seuss’s *The Cat in the Hat* collected on
[Goodreads](https://www.goodreads.com/work/quotes/267087-the-cat-in-the-hat).

To try both behaviours, use `/time set night` and then `/time set day` in a
Survival world on Normal difficulty.

[Animation preview](artifacts/cat-in-the-hat-motion.gif) · [Front and back views](artifacts/cat-in-the-hat-preview.png)

The editable Bedrock geometry and fitted PNG skin live in
`deep_down_secrets_rp/models/entity/` and `deep_down_secrets_rp/textures/entity/`.
To regenerate both from source, run `python3 scripts/generate_cat_in_the_hat.py`
with Pillow installed.

## Sea Sea

![The diver and the five bosses in campaign order](site/sea-sea.png)

Open **Sea-Sea-1.1.1.mcaddon** in Minecraft Education 26.32 and activate **Sea Sea**
and **Sea Sea Resources** in a world. Play in Survival near water. Import the
separate **Sea-Sea-SKINS-1.1.1.mcpack** and choose **Sea Sea Diver** in the skin
picker if you want the matching suit. The skin is cosmetic.

Start with a Bubble Gun and Diving Helmet. If you already wear a helmet, swap
it for the Diving Helmet in your inventory to breathe underwater. Aim and press
Use (right-click or **Fire bubble**) to shoot. The gun has unlimited shots, a
28-block range and a half-second cooldown. Hold it to see your progress.

![All six creatures and their original sprites](site/sea-sea-creatures.png)

Dive into water in any biome to start a wave. The first creature arrives after a few
seconds, with up to three at once per diver. In Coral Reef, watch for spiny
**puffers**, drifting **jellyfish** and **snappers** that lock on and charge.
Glowcap Grotto adds **eels** that coil and dash, **crabs** that bounce faster
after a hit, and **anglers** that flash their lure before firing a pearl. Pop
the pearl with your Bubble Gun or hide behind cover. Later stages mix these
creatures in faster waves. For practice, search Creative for **Sea Sea** and
use any of the six spawn eggs underwater, even after victory.

Each monster you defeat counts toward your goal. Cod, salmon, pufferfish and
tropical fish still count too. Reaching the goal clears your wave and summons one
boss near you. Coral reefs, kelp forests, flooded caves, rivers and shallow
pools all work. A boss can break the surface, but needs up to three blocks of
space in each direction. If a hint says there is no room, swim a few blocks.
The game retries without resetting the count. The stages follow the [original Sea Sea game](https://stuartleigh.github.io/sea-sea/)
in your own ocean. You can stay in the same biome for all five.

| Stage | Kills | Boss | Dodge | Core | Damage after pickup |
| --- | ---: | --- | --- | --- | ---: |
| Coral Reef | 5 | Grabalita Fabalita | Swim sideways out of the chain | Chain | 6 |
| Glowcap Grotto | 7 | Swaptopus | Leave the green ring before the tentacles strike | Kelp | 8 |
| Wreck Cove | 9 | Borbalimpa Bambalimpa | Escape the bubble trap before it slows you | Pearl | 10 |
| Starfall Deep | 11 | Shampafymalimpa | Swim away from the pulling eye | Star | 12 |
| Lava Trench | 13 | Follomanta | Swim out of the eruption zone | Lava | 16 |

Pick up the dropped core with the gun in your inventory to upgrade automatically.
The gun starts at 4 damage. If you lose a core, wait 30 seconds, then sneak and
use the gun to recover the upgrade. After Follomanta, the final gun is yours to
keep and the campaign stops.

Each player has their own counter and boss. Friends can help fight. The diver
who summoned the boss gets credit. Gear and progress survive death. Leaving the
fight by more than 40 blocks, unloading it or disconnecting can reset boss
health. Return to the water to retry without hunting more fish.

![Front and back of the Sea Sea Diver skin](artifacts/sea-sea-diver.png)

Run `make test site` to test and package the checked-in assets. To rebuild only
the artwork, install `@napi-rs/canvas` locally and run
`node scripts/sea_sea_art.mjs ~/src/personal/sea-sea`. The art script uses
the game's sprite renderer, palette and font. The pop effect is the game's
`assets/pop.wav` converted to Ogg Vorbis.

## Sea Horror Kids

Open the **Sea Horror Kids** add-on in Minecraft Education and activate both
packs. It runs independently of Horror Kids. Both monsters appear only by
spawn egg or command. Use a deep, open ocean and switch to Survival or
Adventure on Easy or harder to face them.

### Grabaneeta Fabaneeta

[Watch the swimmer fight back and break free](https://stuartleigh.github.io/kit-crafting/grabaneeta-break-free.mp4)

![Grabaneeta Fabaneeta swimming with three chain-wrapped tail fins](artifacts/grabaneeta-fabaneeta.gif)

Kit’s monster has two slit eyes, no mouth and red chains across his head and
fins. Search Creative for **Spawn Grabaneeta Fabaneeta** or use this underwater.

```mcfunction
/summon sea_horror_kids:grabaneeta_fabaneeta ~ ~ ~12
```

He rushes at a visible swimmer within 32 blocks. Once his red chains wrap
around you, you can still turn, use items and attack. Aim at his head or have
a friend help you take down his **20 hearts**. The chains have no timer and
stay locked on one swimmer until he dies. Watch your air supply!

The stable `@minecraft/server` 2.0.0 module handles the rush and chains.
Run `uv run scripts/generate_grabaneeta.py` to rebuild his model, animation
and textures. The chase and hold have simulation tests. In Minecraft, check
that you can land hits while chained and swim away as soon as he dies.

### El Gran Maja

![El Gran Maja swimming and snapping its jaws](artifacts/el-gran-maja.gif)

In Creative, use **Spawn El Gran Maja**. With cheats enabled you can also
summon it underwater, eight blocks south of you.

```mcfunction
/summon sea_horror_kids:el_gran_maja ~ ~ ~8
```

El Gran Maja hunts swimmers
within 32 blocks. When its jaws open, move out of reach before the snap deals
**10 base damage (5 hearts)**. Get out of the water to escape. Aim for its head
to fight back. The long, waving tail has no hitbox. The boss has **200 HP
(100 hearts)** and drops a **Heart of the Sea** with mob loot enabled.

Run `uv run scripts/generate_el_gran_maja.py` to rebuild the model, texture
and animations. The preview renders the pack geometry. Swimming, bite timing
and targeting still need an in-game check.

## Horror Kids mobs

### Automatic spawning (1.3.0)

With Horror Kids enabled, mob spawning on and difficulty above Peaceful:

| Mob | Automatic spawning |
| --- | --- |
| Toorantula Teerantula | Dark underground spaces in the Overworld, light level 0–7. Spawn weight 80 (ordinary spiders use 100), groups of 1–2, underground density limit 4. Its wide body needs room. |
| Kraken | Underwater in **Warm Ocean** biomes only, not Lukewarm Ocean. Spawn weight 3, one at a time, surface density limit 1 and no underground spawning. Spawn origins at Y 56 or below leave room below normal sea level for its body. |
| The Light Saver | One wave of **8–12** at Minecraft midday, near living Survival/Adventure players in the Overworld. Players within 48 blocks of a wave's centre share it. |

Natural rates depend on valid space, loaded chunks and Minecraft's other mob
population limits; weights are relative chances, not percentages or guaranteed
numbers per minute. Cave rules also allow suitable dark player-made underground
spaces. The warm-ocean filter uses the bundled Education biome tags `overworld`,
`ocean` and `warm` together.

The scheduler checks once per second in the first ten seconds after noon
(ticks 6000–6199). It chooses open air about 12–24 blocks horizontally from a
player, 1–3 blocks above their feet, including underground if there is room.
Candidates need two air blocks and must be at least 12 blocks from every
eligible player. Enclosed or unloaded areas can reduce the wave; if fewer than
eight valid positions are found within the bounded attempts, it is skipped.
Existing automatic Light Savers count toward limits of 12 within 48 blocks of
each wave centre and 48 loaded in the Overworld. A wave is skipped if there is
room for fewer than eight under these caps.

The day is saved before attempting waves, so reopening the world, holding the
clock at noon or a partial failure cannot repeat that day's event. Creative,
Spectator and dead players and other dimensions do not receive waves. Disabled
mob spawning, Peaceful, no eligible players, blocked locations or population
caps consume that day's attempt. Skipping past noon does not produce a late
catch-up swarm. Turning the calendar backwards will not produce another wave
until it passes the last attempted day.

**Cleanup applies only to automatic spawns.** Natural Toorantulas and Krakens
use Minecraft's distance, inactivity and simulation-edge despawning; their
configured distance ranges are 32–96 and 64–128 blocks respectively. Automatic
Light Savers use a 32–64 block range and also disappear after **five minutes of
simulated entity time**, even if still near a player. Native timers and component
groups travel with saved entities; an unloaded mob's timer resumes when it is
simulated again. Cleanup removes mobs without death loot or XP. Spawn eggs and
ordinary `/summon` specimens remain persistent and have no timed cleanup.
Existing manual specimens are not deliberately removed. Combat and death drops
are unchanged.

Offline tests cover wave sizes, placement rejection, shared waves, saved daily
limits, caps, spawn filters, cleanup events and packaged scripts. **No in-game
test was run for 1.3.0.** On the kids' laptop, import the new package and activate
both Horror Kids packs in a disposable Normal Survival world:

1. Explore roomy dark caves and a Warm Ocean. Check Toorantulas appear fairly
   regularly and Krakens remain rare; compare with a Lukewarm Ocean. Natural
   spawning needs mob spawning enabled and enough distance from the player.
2. Use `/time set noon` to check one 8–12 Light Saver wave near you. Stand with
   a second Survival player to check you share a wave; separate by well over
   48 blocks to check separate waves, subject to caps and valid space.
3. Reopen the world at the same noon and check there is no extra wave. Advance
   to the next day with `/time add 24000` to check a fresh wave. Repeat with
   mob spawning off, Peaceful and Creative to check suppression.
4. Stay near automatic Light Savers for five simulated minutes and check
   survivors disappear without sword drops or XP. Leave automatic mobs behind
   and return to check distance cleanup. Keep manually summoned specimens for
   comparison: they should remain. Check the Creator Content Log for errors.

### Blantern

![Blantern with a wide blue mouth, solid orange wings and two hanging lights](site/blantern.png)

Use **Spawn Blantern** in Creative or summon one outdoors with cheats enabled.
It stays in the world and has no natural spawn rule.

```text
/summon horror_kids:blantern ~ ~3 ~8
```

The Blantern has **16 HP (8 hearts)**. It hovers, tracks visible players
within 24 blocks and fires `minecraft:dragon_fireball` from up to 18 blocks
away about every six seconds. Its jaws open and a purple glow builds for
0.6 seconds before each shot. The mouth lines up with the projectile origin
9.5 model units above the base. The projectile keeps its dragon breath cloud.
On impact with a block or entity, Survival and Adventure players within
3 blocks receive **Slowness I and Darkness for 5 seconds**. Walking into
the cloud later does not reapply the two effects.

For an in-game check, switch to Survival on Normal difficulty. Move around it
and check that each shot leaves the open jaws as the glow disappears. Try both a
direct hit and a shot landing at your feet. Check that the effects wear off
between shots and that the two lamps swing against solid orange wings.
Run `uv run scripts/generate_blantern_model.py` to regenerate the checked-in
geometry, animation and emissive texture.

### The Light Saver

Added in Horror Kids **1.1.0**. A yellow zombie-style humanoid with red eyes
and a small golden sword in each hand. "40% smaller" means a 0.6 visual scale:
about 1.2 blocks tall, with a 0.36 × 1.2 collision/hit box. Both swords are part
of the model and inherit its scale and arm animations. They are visual weapons,
not equipment or additional damage modifiers. A separate loot table supplies
the two sword items on death.
The original lemon/ochre pixel atlas gives it mottled skin and yellow clothing;
it does not redistribute a recoloured vanilla skin.

It has **8 HP (4 hearts)** and deals **6 base melee damage** per charge hit,
matching the direct-impact value in Education's bundled ghast fireball. Actual
damage varies with armour and difficulty; this does not add explosion damage.
It awards 5 XP when last hit by a player. From Horror Kids **1.2.0**, each death
with mob loot enabled drops exactly **one Golden Sword and one Offhand Golden
Sword**, both undamaged and unenchanted. Looting does not increase the quantities.

The Offhand Golden Sword (`horror_kids:offhand_golden_sword`) reuses the game's
golden sword texture and held-tool rendering. It has the golden sword's 4 base
hit damage (3 item damage plus the player's 1), 32 durability, sword enchantments
and 22 enchantability; gold ingots repair 25% durability each. It appears under
Equipment in Creative and can be placed in the inventory's offhand slot while
holding the ordinary Golden Sword in the main hand. It also works as a main-hand
weapon. Offhand equipping uses Minecraft's native item support; it does not add
an offhand attack or extra damage to the main-hand sword. No Kit Crafting pack
is required. Horror Kids' own scripting module supplies midday waves.

It uses the `minecraft:vex` runtime and the bundled Vex movement/physics stack
for native flight, wandering, block phasing and charging. The documented
[charge attack goal](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_charge_attack?view=minecraft-bedrock-stable)
allows lunges up to its 24-block target range. The animation leans forward and
raises both swords while charging. Manual specimens are persistent; automatic
midday swarms use the cleanup described above. It has no owner. Unlike a zombie it
does not burn in daylight. Vex runtime inheritance is deliberate here because
its native flight and charge state drive this mob's behavior and animation.

Both proactive targeting and retaliation explicitly accept the `player` family
or entities with health, then exclude the `light_saver` family. The explicit
player branch was added in **1.1.1**: requiring a declared `minecraft:health`
component excluded players in 1.1.0, despite their native health.
It attacks passive, neutral and hostile mobs,
including the other Horror Kids bosses. Items and projectiles are not combat
targets; Creative/Spectator players and invulnerable entities remain protected
by Minecraft's normal combat rules. There is no player-only target whitelist.

Find **Spawn The Light Saver** in Creative, or use:

```text
/summon horror_kids:light_saver ~ ~ ~
```

`python3 scripts/generate_light_saver_model.py` regenerates its geometry,
animation and original texture. The build checks cover target exclusions,
packaged resources, sword attachment and proportions. **No in-game test was
run on this computer**, as requested. The user confirmed that 1.1.0 flies and
attacks other mobs, but ignores Survival players. Version 1.1.1 fixes the
player filter and needs a laptop retest. On the kids' laptop, import 1.2.0,
activate both Horror Kids packs, and check the appearance, free flight and
lunges in a Normal test world. Use Survival to check player attacks, then
spawn a chicken, zombie, Vex and another Light Saver: all except the other
Light Saver should be targeted. Check that it can be killed easily and that
both swords stay attached while it turns, charges and takes damage.
For 1.2.0, also kill one with mob loot enabled and check that both sword items
drop once, including with Looting. Equip the Offhand Golden Sword in the offhand
slot and the ordinary Golden Sword in the main hand; check their appearance in
first and third person. Compare main-hand damage and durability with a vanilla
golden sword, and check enchanting and gold-ingot repairs. These new item and
loot behaviors still need in-game verification.

### Toorantula Teerantula

The custom model combines **two spiders webbed together**, with two visible
heads (one with green eyes and one with red eyes), sixteen animated legs,
small fangs, and seven cobweb panels binding the
bodies together. The spiders angle apart slightly and their gait is staggered.
It keeps the prototype's **1.5× scale**, with a wider silhouette from the paired
bodies rather than a fixed 3×1×2 target. The 2.1-block-wide by 1.35-block-high
collision box, movement, combat, health and loot are unchanged by the model.
It has **100 health points (50 hearts)**, ten times the first prototype's health.

The model reuses the game's spider skin, glowing-eye material and actual cobweb
texture (`textures/blocks/web`). The cobweb panels use a separate render pass
with a two-sided cutout material so their gaps are transparent. They disappear
when the mob is invisible. The left head's green eyes are separate faces with
an isolated colour overlay, retaining the vanilla spider's emissive eye alpha;
the right head keeps its red eyes. No vanilla definitions are overridden.

The editable Bedrock geometry is in `horror_kids_rp/models/entity/`, with the
matching animation and web render-controller files in the resource pack.
`python3 scripts/generate_toorantula_model.py` regenerates these files from the
model's proportions and panel placements in that script; ordinary builds use
the checked-in JSON and need no extra dependencies. Regenerating overwrites
manual edits to those generated files. Spider proportions, UVs and gait are
adapted from the vanilla Education 26.32 assets; no blanket open-source license
is granted for those assets. This first paired model still needs in-game
verification of the web rendering, leg motion and overall shape.

Find **Spawn Toorantula Teerantula** in the Creative inventory, or enable cheats
in a test world and run:

```text
/summon horror_kids:toorantula_teerantula ~ ~ ~
```

The enlarged spider prototype was confirmed working in-game by the user. Manual
specimens remain persistent; from 1.3.0 it also spawns naturally in dark caves,
with cleanup as described above.

It now seeks visible targets within **16 blocks**, chases them with spider-style
navigation, and performs melee attacks with **10 base damage** and a one-second
cooldown. Damage against players can vary with difficulty, armour, and effects.
It attacks Survival/Adventure players and friendly or neutral mobs, including
chickens, sheep, villagers, goats, fish, pandas, wolves, golems, Endermen,
ordinary piglins, zombified piglins, and zombie nautiluses. Creative/Spectator
players are not ordinary combat targets.

The targeting filter excludes hostile monsters, hoglins, the Ender Dragon,
piglin brutes, other Toorantulas, and inanimate entities. Ordinary spiders and
cave spiders are left alone. Education NPCs are excluded because they are
non-combat characters. There is no unrestricted retaliation goal, so being hit
by a hostile mob does not make it attack that mob. The mob's own `monster`
family lets vanilla defenders recognise it as hostile. These classifications
were checked against the vanilla entity definitions bundled with Education
26.32; other add-ons depend on their own family tags.

With mob loot enabled, each death drops exactly **one Toorantula Teerantula
spawn egg and ten netherite ingots**. Looting does not increase either quantity.
The spawn egg uses `set_actor_id` with the custom entity identifier, rather
than a hardcoded numeric egg value. Combat and drops still need in-game
verification after reloading the updated development pack.

The intended boss design for later stages is:

| Feature | Definition |
| --- | --- |
| Name | Toorantula Teerantula |
| Appearance | Two spiders webbed together |
| Size | Keep the enlarged prototype's imposing scale; exact block dimensions are flexible |
| Purpose | Angry spider boss that attacks friendly and neutral mobs |
| Temperament | Hostile |
| Movement | “The same as a spider when it's digging” — exact digging behaviour to define before implementation |
| Health | 100 health points (50 hearts), increased tenfold from the initial ghast-level health |
| Attack strength | As strong as the Ender Dragon; the first melee implementation uses 10 base damage, without the dragon's special attack mechanics |
| Drops | One of its own spawn eggs and ten netherite ingots per death |

After `make install-dev`, leave and re-enter the test world and check the spawn
egg name, summon command, enlarged model, leg animations, climbing, collision,
and persistence after saving and reopening the world. Test combat on Normal
difficulty in Survival/Adventure: check chickens, sheep, villagers and neutral
mobs are attacked, while a zombie, creeper, hoglin, piglin brute, and a second
Toorantula are ignored. Include a goat, fish, panda, Enderman and baby zombified
piglin to cover the family-tag exceptions. With `doMobLoot` enabled, kill a
Toorantula, collect both drops and use its dropped egg to spawn another one.
Check the Creator Content Log for missing resources or invalid components.
Use `make` to build the current
development `.mcaddon`; use the release workflow below once it is verified.

### Kraken boss

Kraken is included in **Horror Kids**, alongside Toorantula Teerantula. Find
**Spawn Kraken** in Creative inventory, or enable cheats and summon one in a
deep, open ocean:

```text
/summon horror_kids:kraken ~ ~ ~
```

The model is squid-inspired, with a taller tapered mantle, small fins, large
side-facing eyes, and eight three-segment tentacles. Two opposing tentacles are
longer grasping arms. It has an original light-pink pixel texture with cream
suction cups, and a continuous swimming/curling animation that becomes faster
when it has a target. It does not use squid-only animation variables, AI goals,
or a vanilla runtime identifier. No vanilla squid definitions are overridden.
The navigation origin now sits at the mantle's base, and the collision box
covers the body (1.8 wide × 3.5 high) rather than the hanging tentacles. Its
mantle is about 3.4 blocks tall visually; the arms spread out and extend below
it. Use deep, open water with ample room around it for testing. Tentacles have
separate fixed radial joints so animation cannot fold all eight underneath it.

| Stat or behavior | First implementation |
| --- | --- |
| Health | 600 HP / 300 hearts, fixed across difficulties; based on the bundled Education Wither's base health |
| Boss HUD | Named “Kraken” health bar within 55 blocks |
| Attack | 8 base melee damage, plus Wither I for 10 seconds |
| Attack cooldown | 1.5 seconds; armour and difficulty affect actual damage |
| Target range | 32 blocks, with line of sight |
| Targets | Players and fish, squid, dolphins, turtles and axolotls in water; retaliates against underwater attackers except other Krakens |
| Movement | Free swimming and underwater wandering; no walking, flying or deliberate breaching |
| Breathing | A partly submerged body is safe, even with its head above water; 15 seconds fully out of water starts land damage |
| Persistence | Manual specimens stay; from 1.3.0 natural Warm Ocean spawns use distance cleanup |
| Resistance | Full knockback resistance; not immune to land suffocation |
| Rewards | Exactly 10 raw pork chops (with mob loot enabled); 50 XP when last hit by a player |

This borrows the Wither's base health and boss presentation, with a close-range
Wither-effect attack suited to tentacles. It does not reproduce the Wither's
projectiles, explosions, block breaking, summoning phase or half-health phases.
Health is fixed at 600; it does not reproduce the vanilla Wither's internal
difficulty-based health adjustments. Loot and encounter balance are initial
choices and can be tuned after playing.

`python3 scripts/generate_kraken_model.py` regenerates the checked-in geometry,
animation and original PNG texture using Python's standard library. The design
uses the vanilla squid's eight-arm layout as a reference, with new proportions,
geometry, UVs and texture. Ordinary builds do not regenerate these assets.

The boss uses the documented [boss HUD component](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_boss?view=minecraft-bedrock-stable),
[generic swimming navigation](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitycomponents/minecraftcomponent_navigation.generic?view=minecraft-bedrock-stable),
fish-style sway movement and gravity-free water physics. Head-based suffocation
is disabled. An `in_water` environment sensor starts a 15-second land timer;
after it expires, `damage_over_time` deals 2 HP each second. Reentering water
cancels the timer/damage and restores swimming physics; gravity applies on land.
Squid's [idle goal is restricted to the vanilla squid](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/entityreference/examples/entitygoals/minecraftbehavior_squid_idle?view=minecraft-bedrock-stable),
so the Kraken uses general swimming and melee components.

The first laptop test (1.0.0) confirmed spawning and close-range melee, but
found head-at-surface suffocation, bunched tentacles and no pursuit. The user
reported that 1.0.1 works better. Version 1.0.2 adds the pork-chop drop and a
separate orientation joint: native body yaw handles turns, and smoothed pitch
uses `query.ground_speed` and `query.vertical_speed` so the mantle leads while
swimming horizontally, climbing or diving. It holds its last pitch while idle
and returns upright on land. All tentacles inherit the orientation together.
The rendered orientation changes the model, not its navigation/collision box.
Automated checks exercise land/water transitions, motion-angle cases, the
fixed radial joints and exact loot contents. **The new swimming pose still
needs in-game verification.** After `make install-dev`, activate
Horror Kids and Horror Kids Resources and test in Normal Survival with cheats
available:

1. Summon it in deep open water. Check pink skin, eyes, suction cups and all
   eight tentacles. Check that it swims up and down rather than sitting on the
   bottom, and that its large collision box can move through the test area.
2. Approach within 55 blocks; damage it and check that the Kraken health bar
   falls. Move beyond 55 blocks to check the bar disappears.
3. Check it pursues and hits a Survival player in water, applies Wither, and
   attacks nearby fish or squid. Creative/Spectator players should be ignored.
4. Spawn a second Kraken and check they do not attack each other. Return after
   saving/reopening to check persistence.
5. Spawn it with the top of its head above water; check it remains healthy.
   Move it fully onto dry land; after about 15 seconds check that health decreases.
   Put it back in water and check suffocation stops. This is not an instant
   death: a boss-sized health pool takes longer to exhaust than a normal squid.
6. Kill one with mob loot enabled and check exactly 10 raw pork chops and XP. Check the Creator
   Content Log for missing resources, unknown components or Molang errors.

## Recipes

### Battleaxes

Added in Kit Crafting **1.4.0**. Seven double-bladed axes, with one blade on
each side of a wooden handle: Wooden, Stone, Copper, Iron, Golden, Diamond
and Netherite Battleaxes. Each deals twice its regular axe's unenchanted
base hit damage in Education/Bedrock:

| Material | Regular axe | Battleaxe (HP) | Crafting material (`M`) |
| --- | --- | --- | --- |
| Wood | 4 | 8 | Any planks |
| Stone | 5 | 10 | Stone tool materials (cobblestone, blackstone or cobbled deepslate) |
| Copper | 5 | 10 | Copper ingots |
| Iron | 6 | 12 | Iron ingots |
| Gold | 4 | 8 | Gold ingots |
| Diamond | 7 | 14 | Diamonds |
| Netherite | 8 | 16 | Netherite ingots |

All seven use this crafting-table pattern, yielding one Battleaxe from four
materials and two sticks (`S`); dots are empty slots:

```text
M . M
M S M
. S .
```

Netherite uses this direct recipe too. Battleaxes appear in Creative's Equipment
tab and support axe enchantments, tier durability and wood chopping speeds.
The Netherite Battleaxe resists fire and lava when dropped. Armour, critical
hits, enchantments and effects still apply Minecraft's usual combat rules;
the doubled value is the base hit, not a second scripted attack.
The [damage component](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/itemreference/examples/itemcomponents/minecraft_damage?view=minecraft-bedrock-stable)
adds to the player's one-point base attack, so each definition uses
`2 * regular_axe_damage - 1`. Item format 1.26.0 supports the higher values.

Find a Battleaxe by name in Creative, or use, for example:

```text
/give @s kit_crafting:diamond_battleaxe
```

`python3 scripts/generate_battleaxes.py` regenerates the item definitions,
recipes and original transparent pixel icons from an editable mask and tier
palettes. Builds check these files for drift; run `make chaos` after regenerating
recipes to update their Chaos Crafting Table equivalents.
Automated checks cover all seven damage values, exact recipe layouts, resources
and packaged contents. **In-game verification is still needed**: import 1.4.0,
activate both Kit Crafting packs, and check all icons in inventory and in hand,
craft each tier, compare ordinary unenchanted hits against regular axes on
unarmoured mobs, and check Survival durability, chopping and enchanting.

### Chaos Crafting Table

Combine **one crafting table and one amethyst shard**, in any arrangement, to
make a Chaos Crafting Table. Place it and use the usual 3×3 crafting grid.

Every craft spends the normal ingredients and rolls independently:

- **50%:** the normal output, including its normal quantity.
- **50%:** one random inventory item from the game's registered item types,
  excluding the intended output type, air and the internal Chaos Results.

All recipes use the same random pool. Sticks can turn into netherite armour;
diamond swords can turn into sticks. There are no value tiers. Bucket and bottle
returns still happen on either outcome.

The output preview shows **Chaos Result (reveals in inventory)**. Move it into
your inventory (or close the crafting screen) and it automatically becomes the
reward within a quarter of a second. Each Chaos Result represents one craft and
does not stack. A full inventory works if the result can occupy a slot; a result
held on the cursor waits until you put it in a slot. The roll is saved before
delivery, so a failed delivery cannot be used to reroll it. Ordinary crafting
tables retain their ordinary recipes.

The current generated set contains 1,186 bundled Education 26.32 shaped/shapeless
crafting recipe definitions plus Kit Crafting's eleven recipes. This is a pinned
recipe set, not automatic discovery of other add-ons or engine-only special
recipes such as tool repair and arbitrary fireworks. Some bundled definitions
may depend on game features unavailable in a particular world.

The table requires the stable `@minecraft/server` 2.0.0 scripting module.
No experimental Script API is used. Verified in Education 26.32: the table
registers and opens, consumes ingredients, and reveals normal and random rewards
in inventory. The stick recipe produced four sticks, a golden hoe and a spider
eye in separate crafts. Automated checks cover generated data and reward
transactions; the full recipe set has not been individually tested in-game.

### Blast furnace

The first recipe produces one blast furnace at a crafting table:

```text
I I I
I C I
I F I
```

- `I`: Iron Ingot
- `C`: Fire Charge
- `F`: Furnace

### Iron pickaxe

This alternative recipe produces one iron pickaxe:

```text
I I I
I S I
. S .
```

- `I`: Iron Ingot
- `S`: Stick
- `.`: Empty slot

### Netherite stairs

Netherite stairs use the normal six-block stair pattern and yield four stairs:

```text
N . .
N N .
N N N
```

- `N`: Netherite Block

## Build, version, and install

Requires Python 3.9+, Node 20+ for tests, Git for publishing, and `rsync` for
development installation. Builds use Python's standard library; no npm install
is needed. Development happens on the Mac; the Windows laptop needs only
Minecraft Education and a browser.

```sh
make                         # validate and build ALL mods
make site                    # build all downloads and the page in _site/
make install-dev             # synchronize all development packs
make chaos                   # regenerate chaos data after editing recipes
make test                    # reward logic, pack separation and release checks
make version                 # Kit Crafting version
make version MOD=horror-kids  # Horror Kids version
make bump-patch               # bump only Kit Crafting
make bump-minor MOD=horror-kids
make release-patch MOD=horror-kids  # bump Horror Kids, then build all
```

`MOD` defaults to `kit-crafting`. Version bumps and `release-patch`,
`release-minor`, and `release-major` change only the selected mod. Its behavior
and resource pack header/module versions and resource dependency stay in sync;
the other mods' versions stay unchanged. `make` always builds all mods:

- `dist/Kit-Crafting-<version>.mcaddon`
- `dist/Horror-Kids-<version>.mcaddon`
- `dist/Sea-Horror-Kids-<version>.mcaddon`
- `dist/Cat-in-the-Hat-Deep-Down-Secrets-<version>.mcaddon`
- `dist/Harry-Disease-<version>.mcaddon`
- `dist/Folklore-Legends-<version>.mcaddon`
- `dist/World-of-Minecraft-<version>.mcaddon`
- `dist/Pit-Crew-<version>.mcaddon`
- `dist/Hatted-Guest-<version>.mcaddon`
- `dist/Kit-Pop-Demon-Hunters-<version>.mcaddon`
- `dist/Kit-Pop-Demon-Hunters-SKINS-<version>.mcpack` (import separately)

Each `.mcaddon` contains that mod's two `.mcpack` files for one-step import.
Every build recreates its archives, removing files deleted or moved since a
previous build. Manifests have distinct UUIDs so the mods can coexist.

## Development workflow

Use `make install-dev` instead of importing each package while developing. It
synchronizes all source packs into these Minecraft Education directories:

```text
development_behavior_packs/KitCrafting/
development_resource_packs/KitCrafting-Resources/
development_behavior_packs/HorrorKids/
development_resource_packs/HorrorKids-Resources/
development_behavior_packs/SeaHorrorKids/
development_resource_packs/SeaHorrorKids-Resources/
development_behavior_packs/DeepDownSecrets/
development_resource_packs/DeepDownSecrets-Resources/
development_behavior_packs/HarryDisease/
development_resource_packs/HarryDisease-Resources/
development_behavior_packs/FolkloreLegends/
development_resource_packs/FolkloreLegends-Resources/
development_behavior_packs/KitPopDemonHunters/
development_resource_packs/KitPopDemonHunters-Resources/
development_behavior_packs/PitCrew/
development_resource_packs/PitCrew-Resources/
```

Stale files are deleted only inside these development-pack directories.
Leave and re-enter your test world after installation. Activate the behavior
and resource packs for the mods you are testing. Deactivate old imported copies
before switching to development packs. Replace existing prototype spiders with
new Horror Kids spawn eggs or `/summon horror_kids:toorantula_teerantula`.

The default Minecraft data path is for Education on macOS. Override it with:

```sh
make install-dev MINECRAFT_DATA_DIR="/path/to/games/com.mojang"
```

## Publish updates to Windows

Repository: https://github.com/stuartleigh/kit-crafting

Download page: https://stuartleigh.github.io/kit-crafting/

The download page hosts each published mod:

- https://stuartleigh.github.io/kit-crafting/Kit-Crafting.mcaddon
- https://stuartleigh.github.io/kit-crafting/Horror-Kids.mcaddon
- https://stuartleigh.github.io/kit-crafting/Cat-in-the-Hat-Deep-Down-Secrets.mcaddon
- https://stuartleigh.github.io/kit-crafting/Cat-In-the-Hat-Horror-Server.mcaddon

Allow `https://stuartleigh.github.io` in Microsoft Family Safety. The page and
all downloads use that hostname, with no external scripts, fonts, analytics,
or GitHub sign-in. Minecraft's own sign-in/services are separate.

After editing and testing, bump the changed mod's version (the initial split
uses Kit Crafting 1.3.0; The Light Saver sword loot update uses Horror Kids 1.2.0), commit the changes, then
publish from `main`:

```sh
# A future Kit Crafting update:
make release-patch
git add Makefile README.md kit_crafting_bp kit_crafting_rp horror_kids_bp horror_kids_rp scripts tests site .github
git commit -m "Describe the update"
make publish

# A future Horror Kids update:
make release-patch MOD=horror-kids
git add horror_kids_bp horror_kids_rp
git commit -m "Describe the mob update"
make publish MOD=horror-kids

```

`make publish` runs checks, requires a clean working tree on `main`, then pushes
`main` and the selected mod's tag atomically. Kit Crafting uses `vX.Y.Z` tags;
Horror Kids uses `horror-kids-vX.Y.Z`, Sea Horror Kids uses
`sea-horror-kids-vX.Y.Z`, Deep Down Secrets uses
`deep-down-secrets-vX.Y.Z`, Horror Server uses `horror-server-vX.Y.Z`, Poppy Playtime Kit Version uses
`poppy-playtime-kit-version-vX.Y.Z`, Harry Disease uses `harry-disease-vX.Y.Z`,
Folklore Legends uses `folklore-legends-vX.Y.Z`, Kit-Pop Demon Hunters uses
`kit-pop-demon-hunters-vX.Y.Z` and World of Minecraft uses `world-of-minecraft-vX.Y.Z`.
The Hatted Guest uses `hatted-guest-vX.Y.Z` and Kit of Kitten uses `kit-of-kitten-vX.Y.Z`.
Rainbow Friends uses `rainbow-friends-vX.Y.Z` and Pit Crew uses `pit-crew-vX.Y.Z`.
Each tag builds and deploys the complete page. Ordinary
pushes only run checks. If several mods changed, bump each changed mod and
publish once using any changed mod's new tag.

The workflow checks the tag against the selected mod's manifest. Never change a
mod's UUIDs for an update or reuse published version tags. If a push fails after
creating a local tag, retry `git push --atomic origin main <tag>`. Check the
Actions deployment result before downloading; CDN refresh can take a few minutes.

Download links include each mod's version for cache refresh. `_site/mods.json`
lists all versions, filenames and SHA-256 checksums. `version.json` contains
Kit Crafting's metadata; `horror-kids-version.json` contains Horror Kids' metadata.

On Windows, save and exit the world, download the desired `.mcaddon` files,
and open Pit Crew, World of Minecraft or The Hatted Guest in Bedrock. Open the other packs in Minecraft Education. In world settings activate the selected
mod's Behavior Pack and matching Resources pack. Use updated Kit Crafting 1.3.0
or later alongside Horror Kids; older Kit Crafting releases still include the
prototype spider. Back up important worlds before updating. No development
tools or GitHub account are needed on Windows.

## Hosting setup and verification

GitHub Pages must use **GitHub Actions** as its source. The `github-pages`
environment must allow deployment from the selected release tag. The repository's Actions tab shows checks and deployments.
Deployment uses GitHub's temporary workflow credentials.

`make site` builds a local preview in `_site/`. Validation checks JSON syntax,
unique pack/module UUIDs, version consistency and independent resource/script
dependencies. Automated tests inspect nested downloads, mob/resource separation,
model references, independent version bumps, download URLs and checksums.
These checks do not validate Minecraft runtime compatibility. Verify the renamed
Horror Kids and Kraken spawn eggs, summon commands, rendering, combat and loot
in-game, including the Kraken boss bar and land suffocation.

Netherite Stairs remain experimental: registration has not yet been confirmed
in Minecraft Education, and the current definition has fixed orientation and
full-block collision.

The Netherite texture originates from Minecraft's game assets; it is not an
original Kit Crafting asset. No blanket open-source license is granted for it.
