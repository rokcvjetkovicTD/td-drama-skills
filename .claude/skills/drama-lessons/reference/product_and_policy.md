# Product, Meta policy and filter rules

From the team onboarding (1 Nov 2026), trimmed 7 Dec 2026 (original in `archive/`). Read at stage 1 and before the
first clip prompt. preflight checks the words of clip prompts (`policy` lines); image prompts and the picture are
checked by eye with the QA list. A clip that breaks Meta's rules cannot be published.

## 1. Every shot literal
- A shot shows literally what the script and brief say. A shot that needs a new action, prop, place or light source
  is asked first, also in automatic mode (R5). Reordering shots and choosing the opening line stay allowed (R3, R29).
- For every shot ask: what does the viewer understand in 3 seconds? One clear idea per shot.
- The benchmark (`drama-ad/assets/benchmark/`) is the quality bar in every mode: compare the pilot with it.

## 2. Characters
Our viewer, real faces, positive accessory words and the after look: craft.md section 2.

## 3. Products (Coffee 2.0)
A product is an image reference (`refs/`, `drama-ad/assets/product/`).
- Exactly as the reference: front side only, real size, the same size in every shot, never oversized.
- Clips without products: "no coffee products of any kind".
- Placement: at the end of the story; no CTA video and no end card any more (R32).
- Unbranded shop products (L125): varied like real supplement packaging (opaque tubs with lids, tall powder canisters,
  cardboard boxes, pouches), matte solid colours, no words, no logos, nothing transparent (tablets, capsules or powder
  never visible), never rows of identical white boxes. Define the hero products once in a tight prop image on a plain
  background and reuse it in every clip that shows them, at the shop and later at home.
- Cupboards, shelves and fridges that open on screen: name their contents as plain packages, boxes and tins in soft
  pastel colours (pale pink, mint green, powder blue, ivory, lilac) with no writing, pictures or labels, and add to
  RULES that no packaging with printed words or pictures appears anywhere. A label that got in is never blurred or
  painted out: the clip is regenerated with the contents named, priced and asked (editor 2026-12-17, L443).
- Flavour bags: check the flavour's exact name and pass that bag, not the generic one.
- The cup: only the brushed silver, egg-shaped, handle-free Tasty Dose cup, with its lock line (Product locks below).
  The black matte tumbler of the onboarding is no longer used (editor, 8 Dec 2026): never write, show or plan it.
- Coffee marks all NOT MARKED, a plain cup asked for until the product is named, but our pouch already on screen before
  that line: ask the cup once at stage 1 with both options. The editor chose the silver cup beside the pouch from the
  first drink on (R24, O14, L706).
- Handle rule: where the silver cup is in shot, nothing has a handle. Ordinary coffee is a white paper cup; warm water
  comes from a glass jug without a handle. No foreign cups, bottles or thermoses next to our products.
- Frother: only lies on the table. Scoop: the polished steel measuring scoop. "3 gifts" = the silver cup, the frother
  and the scoop by the bag, each with its lock line and reference.
- Preparation: one level spoon of powder, then warm water, then stirring. No milk unless the script asks for it.
  Powder and drink are the same colour; no spilling.
- The drink stands ready-made unless the script asks to see the preparation: the silver cup, full, beside the pouch
  from the first shot that shows the table; the person lifts it in both hands, sets it down, the other one drinks. No
  scooping, pouring or stirring on camera. The cup has its own reference image and lock line, and the negative prompt
  names "a second silver cup, a mug, a cup with a handle, a spoon in the cup, milk, pouring" (L364).
- Logos: only ours. Write "(NO BRAND)" after every other object that could carry one. Laptop: grey with a blank lid.
  Phone: thick black case, screen facing away from the camera.

- Coffee in a cup is dark brown-black, foam only slightly lighter brown: "dark brown-black coffee with a thin layer of
  slightly lighter brown foam" in every prompt that shows the drink; never "milky", "light-brown" or "creamy" (L197).
  When the brief or the script calls the drink a creamy latte, it is a light brown creamy latte in the silver cup, the
  same shade in every shot; flag it at stage 1 and ask (editor, L310).
- Every held drink has its real size: "a slim champagne flute of normal real-life size, about as tall as her hand".
  A glass that still comes out oversized is fixed by editing the first frame with Seedream and generating from it
  (L258, models.md 3).
- Coffee 2.0 is spoken "Coffee two point oh". A transcript shows "2.0" either way: transcribe the phrase with the prompt
  "Coffee two point oh. Coffee two point zero." in English and read the last word; a "zero" is swapped for the
  speaker's own "two point oh" from another line (L202).
- A readable number the brief allows (a bank notification) is a clean overlay in the edit inside the safe zone; the
  clip shows the phone with no readable text (L214).

### Product locks (from a colleague's tested skill, `comfy-short-drama-screenwriter/locks.md`, Dec 2026)
- The original file is the lock: the client's photo is never regenerated, edited, recoloured, cropped or "improved";
  the only change allowed is a JPEG copy under 10 MB for sending (process.md 3). Attach it in every clip and every
  start frame where the product is on screen: a product described only in words drifts.
- Paste the product's lock line below into KEY PROP word for word (after the team's "exactly as in @imageN, label
  facing away or out of focus"), then add only where it stands and who holds it; repeat its key shape words once in
  RULES ("handle-free", "egg-shaped").
- Restate the hold in every storyboard row where someone holds it ("the object in her hands is the ... held upright,
  front to camera; she holds only the ..."): a hold left out of a close row turned a product into a paper slip.
- A close shot or a push-in on a person who holds the cup and cries names the cup's shape in that row itself ("the
  egg-shaped, handle-free silver cup held upright in both hands round its body"), not only in KEY PROP: in C20 S29 it was a
  straight mug with a handle from the first frame. When a clip's last frame shows a wrong prop, the next clip gets a crop
  of it without the prop (the face), never the whole frame (L540).
- A push-in on products that stand on a table ends with their bases below the 1:1 zone: they grow from the table up. Write
  where they sit when it stops ("when the camera stops, the pouch and the cup lie between 30 and 72 percent of the frame
  height, clear table below them") and move about a tenth closer, or hold the frame and let only the steam move (L551).
- A hand on a product: "one anatomically correct hand with exactly five digits", and where the fingers and the thumb
  are. "Fingers and thumb wrapped around it" gave an extra thumb. preflight warns when a held product has no hand line.
- Holds that work: in both hands round the body; on an open palm; standing upright on a surface, front to camera;
  lying flat on a surface. Holds that fail: a side grip with fingers hooked as through a handle (a handle grows),
  "reads the label" or "holds it at reading distance" (it turns into a leaflet).
- No competing objects: nothing that looks like a variant of the product in the same shot (it merges into ours);
  others hold different-looking things or nothing.
- A wrong product in a good clip: video edits keep the wrong hold. Edit the first frame of that shot with Seedream
  into the locked product in a correct hold, show it zoomed for approval, then generate the shot from that frame
  (craft.md 6, start frame).
- Check every take with a product: zoom on the product and every hand holding it at 6 to 12 points across the clip,
  side by side with the locked file (shape, colour, logo, no added parts, five digits).

Lock lines (the colleague's Tasty Dose ads; files in their `refs/`, ours from Drive, process.md 2):
- **Coffee 2.0 bag:** "the Coffee 2.0 pouch: dark brown matte stand-up pouch, white 'Tasty Dose' script logo top left,
  large white 'Coffee 2.0', bronze seal lower right. 100% matches the reference." Works standing front to camera on a
  surface, or held upright in both hands, front to camera.
- **Frother:** "a handheld milk frother exactly as in the reference: a long smooth matte black body shaped like an
  elongated egg, a small silver button cap at the top, a white 'Tasty Dose' script logo along the body, a thin steel
  shaft ending in a small coiled-spring whisk head. 100% matches the reference." Lying flat, logo up. In words only it
  came out as a black plunger standing upright: never name a frother without its reference image (preflight warns).
- **Measuring scoop:** "a polished stainless-steel coffee measuring scoop exactly as in the reference: a long flat
  straight handle with an oval hole at its end and a small engraved 'Tasty Dose' script, and a deep round bowl. 100%
  matches the reference." Lying flat, bowl up.
- **Silver cup:** "brushed silver stainless-steel cup exactly as in the reference: a smooth egg-shaped body, wider in
  the middle and tapering to a narrower rim and a narrower rounded base, a perfectly smooth unbroken outline all the
  way round, handle-free, and a small engraved grey 'Tasty Dose' script logo low on the front. 100% matches the
  reference." Held in both hands round the body, on an open palm, or upright on a surface, logo to camera; never a
  side grip; never with a handled mug in shot.
- **Decision (editor, 8 Dec 2026):** only the silver cup is used; the black tumbler is retired from the rules and from
  every prompt. A brief or an old file that still shows the tumbler is flagged at stage 1 and made with the silver cup.
- When a line counts more ingredients than the script names and the pouch lists, the picture shows only those spoken by name; the number stays in
  the speech and nothing is invented to fill it (editor, C20_MUSEUM_DE, L754).

## 4. Meta: never in a clip (show this instead)
| Never | Show instead |
|---|---|
| Text: captions, numbers, labels, clocks, readable screens | nothing; subtitles come in the edit (printed packaging is fine) |
| Body focus: belly, waist, legs, thighs; scales, measuring tapes, tight clothes, fitness | shoulders up, hands, or from a distance in long loose knitwear |
| Before and after | editor exception: a striking change through face, hair, makeup, styling and confidence, never body focus (craft.md 2) |
| Bed, bedroom, lying down | armchair or sofa, sitting, fully dressed; on the editor's explicit pick (R5) people in bed are covered: sitting upright against the headboard, the duvet up to just under the shoulders, each top named and visible, one short shot from the doorway, the Meta risk in report.md (L309) |
| Mirrors | only when the script needs one, showing the face from the shoulders up |
| Medicine: pills, capsules, injections, blood, doctors, labs | closed unlabelled jars pushed away by a hand, or coffee instead |
| Creams: applying, rubbing in | a hand pushes unlabelled jars away |
| Anatomy: veins, nerves, see-through skin, organs, brain | not used |

- Risky claims in the script (weight, fat, hormones, timelines of results, strong health words): flag them in one
  line at stage 1; never change or discuss the script (R1). Our own texts follow the team's standing rules on wording.
- At stage 1 read the reviewer's rules the task carries (td_task creativeRoles: PRED the picture, CS the spoken and written
  words, PO what is no error) beside the table above, and flag every rule the script or the brief touches with its
  show-instead option: obesity as mockery, before and after bodies, a tape measure on the body, profanity (also masked),
  "free" in the UK. What the approved script or its brief orders is not the editor's error (PO): the flag says that the
  brief orders it, so the editor chooses knowing it (L549).
- Where the script needs a forbidden thing (a doctor, a surgeon, a bedroom, a belly), flag it at stage 1 with its
  show-instead option and let the editor decide before any sheet or still (R5).
- Editor exception (L89): an object may lie on a bed with nobody on it; people are never on a bed, and the bed stays
  out of frame in scenes with people.
- "over-the-shoulder from behind X" is fine (the team's benchmark uses it); "from behind" alone is flagged.

- A line about taking in a belt or clothes plays at a tailor's, shoulders up (the jacket at shoulders and sleeves),
  never a belt, waist or mirror shot (L215).
- The editor's knowing choice against the body-focus rule (a sexier after outfit, a brief's montage of a flatter top
  or closing jeans): flag the Meta risk once at stage 1; if the editor picks it, make it on the after dress variant
  or as the brief says, keep clip prompts free of filter words (legs, thighs, waist, body shape), show it clothed,
  brief, in MS and MCU, and name the risk in report.md (L219, L247).

- A brief's symbolic body cut-in (an alarm light, a coloured glow around the belly, water under the skin) is never
  painted on the person: no glow, highlight, tint or drawn overlay on a face or body, in the edit or generated (editor,
  C20 2026-12-21: 'to ni realistično serija still, tega se nesme počet'; L508 replaces L272's edit overlay). A light
  can be a generated prop insert next to the story objects; the mechanism itself is shown with real footage: the
  speaker explaining, the person's own close-up in natural light, a real prop insert (tools.md, Overlays).

## 5. Filter words (refused even when negated)
A video model's content filter can refuse these words even when negated (the list comes from BytePlus Seedance,
models.md 3; HappyWan's filter is not measured, models.md 2): avoid them in every clip prompt, and in image prompts
too, except the body wording of a character sheet (L92), which Seedream accepted.
| Avoid | Use instead |
|---|---|
| legs, thighs, waist, belly, body shape, chest, bare neck, bare wrists, bodies | "shot from the shoulders up", "wearing long loose knitwear" |
| flesh | pulp |
| see-through, x-ray, skin layers, anatomy, organs | leave out |
| estrogen | pink molecules |
| split open | opened |
| from behind | "seen from a distance"; walking away: "her back to the camera, walking away from the camera" |
| tripod, stand, phone stand | "locked-off shot", "static camera" |
| bed, lying down, rubbing cream into skin | seated in an armchair, a hand pushes the jars away |
| frother switched on, used, turned on, lies still | "the frother lies on the table" |
| throws her head back, sturdy, light bounce, rosy flush, sparkling | a plain, neutral description |

Also risky together: relaxing on a sofa with a device in the hand.

When a generation is refused (content_policy_violation, "Failed"): if every job with sheets is refused, check the key
first (tools.md, cc_comfy.py and Command Center jobs). Otherwise try once more unchanged, then remove the trigger words, then remove the risky
element from that shot. Show the editor every changed prompt whole, with one line on what changed and why.

## 6. Currency, markets and delivery
Always the market's local currency in its own symbol and format, in everything we write (editor, L78; this replaces
the team's euro-sign rule outside the euro zone):

| Market | Format |
|---|---|
| Euro markets (DE, AT, NL, ES, FR, IT) | 29,90 € |
| PL | 119,99 zł |
| HU | 11 990 Ft |
| CZ | 749 Kč |
| RO | lei |
| Other | check the local symbol and format first |

Never convert an amount; take it from the market script or brief. A foreign currency in a market script keeps its
words and is flagged at stage 1 (R1). Markets come from Command Center; the final goes there under the right script.

- UK: the word "free" is forbidden in any form, in speech, captions and graphics (also "sugar-free"): "three free gifts"
  is "three gifts"; no prices, no discounts, no "£" or "% off" (the task's creativeRoles CS 19, PRED 5, PO 8, UK:DRAMA
  version 26, 2026-12-28). Approved UK scripts still carry it: name it at stage 1, before the voices are recorded.
- Germany: a married man's wedding band is on his RIGHT ring finger ("plain gold wedding band on his right ring
  finger" in every prompt it shows in; a ring scene gets its own close-up reference) (L225).

## QA list (checklist 6, on top of drama-ad)
- [ ] No handle in a shot with the silver cup; no black tumbler anywhere; products not oversized and the same size in every shot.
- [ ] Our logo only on our products; every other object without a brand.
- [ ] No repeated or merged shots; no tripod or camera in the shot.
- [ ] Objects do not vanish or teleport; hands have five fingers.
- [ ] Nothing from the section 4 table in any frame.
- [ ] Preparation right: level spoon, warm water, stirring, same colour, no spill, no milk unless scripted.
- [ ] Phone screen facing away; laptop lid blank.
- [ ] No subtitle on a held product: move that line's subtitle just above the product (inside 1:1, well below the mouth)
  in an extra subtitle pass, and say so in the report (L146, L320).
