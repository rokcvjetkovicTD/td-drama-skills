# Product, Meta policy and filter rules (from the team onboarding, Nov 2026)

Source: "Onboarding - AI Content Creators" (Masa, 1 Nov 2026), added by the editor on 4 Dec 2026. Only what changes
how a drama ad is planned, prompted or checked is kept here; what drama-ad already says is not repeated.
Read it at stage 1 (script analysis) and before writing the first clip prompt of an ad. `preflight.py` checks the
prompt-word parts automatically (`policy` lines); the rest is checked by eye with the QA additions at the end.

Why it matters: a clip that breaks Meta's rules cannot be published by the media buyers, so the whole ad is wasted.
A prompt that trips the generator's filter is refunded, but costs time.

## 1. Every shot: literal, direct, nothing invented
- A shot shows literally what the script and the brief say. Nothing is invented. If a shot would need something the
  script and brief do not give (a new action, a new prop, a new place), ask the editor first, also in automatic mode.
  (Reordering shots and choosing the opening line for the hook stays allowed, standing step 8.)
- For every shot ask: what does the viewer understand in 3 seconds? An ad must be more direct than a film: one clear
  idea per shot, the important object or reaction readable at once.
- Do not add anything the script does not ask for. Unclear means ask before spending credits.
- The benchmark (restaurant clip, `drama-ad/assets/benchmark/`) is the quality bar in every mode: compare the pilot
  with it before approving, also in automatic mode.

## 2. Characters
- New script, new characters: never reuse sheets or references from earlier ads.
- The characters look like the people whose pain point the ad addresses (age, life situation, look of the target
  viewer): our target viewer is middle-aged mothers. Real people, never like an actor or another real person, no
  stock-photo look. Exception decided by the editor: the transformed lead's after look is a striking, perfect
  10/10 (L62), see section 8.
- Describe accessories positively: "plain earlobes without jewellery", "bare ring finger", never "no earrings":
  a negated item is often generated.
- Camera movement fits the format (drama: calm TV drama camera, as in the template).

## 3. Products (Coffee 2.0)
In our setup (Comfy Router) a product is an image reference (`refs/`, `drama-ad/assets/product/`); on Higgsfield it is
an element `@NAME`. The rules are the same.
- Exactly as on the reference: front side only, real size, the same size in every shot. Never oversized.
- In clips without products write "no coffee products of any kind". On Higgsfield never "no @COFFEE" (it attaches the
  element, and with it every element).
- Product placement: at the end of the story and on the final card with the CTA (for Coffee 2.0 the country CTA video
  from Drive, L10).
- Flavour bags: check the exact name of the flavour (Salted Caramel, Dark Roast, ...) and pass that bag, not the
  generic one.
- **Tumbler** (`@TUMBLER`): black matte thermo cup shaped like a stemless wine glass, silver rim, white "Tasty Dose"
  lettering, no handle, the size of a normal cup. Never use the word "body" for it.
- **Handle rule:** where the tumbler is in the shot, nothing has a handle (no mugs, kettles, pots). Ordinary coffee is
  a white paper cup. Warm water comes from a glass jug without a handle.
- Never foreign cups, bottles or thermoses next to our products (the model puts our logo and a handle on them).
- **Frother** (`@FROTHER`): only lies on the table. Never "switched on", "used", "turned on", "lies still" (filter).
- **Spoon** (`@SPOON`): measuring spoon.
- **"3 gifts"** = tumbler + frother + spoon next to the bag, as a gift set.
- **Preparation:** one level spoon of powder, then warm water, then stirring. No milk unless the script asks for it.
  Powder and drink are the same colour; no spilling, no sudden colour change.
- **Logos:** no brands except ours. Write "(NO BRAND)" after every other object that could carry one.
  Laptop: grey with a blank lid. Phone: thick black case, screen facing away from the camera.
- Claymation (other formats): products stay photoreal, held in clay hands.

## 4. Meta: never in a clip (show this instead)
| Never | Show instead |
|---|---|
| Text of any kind: captions, numbers, labels, clocks, readable screens | Nothing; subtitles and the final card are added in the edit. Printed product packaging is allowed. |
| Body: belly, waist, legs, thighs in focus; scales, measuring tapes, tight clothes, fitness | People from the shoulders up, hands, or from a distance, in long loose knitwear |
| Before/after and transformations | Onboarding: face keeps its shape, only the mood changes. Overridden for our drama ads by the editor (section 8): the change is striking, but shown through face, hair, makeup, styling and confidence, never through body-focus shots. |
| Bed, bedroom, lying down | Armchair or sofa, sitting, fully dressed |
| Mirrors | Only when the script needs one, and then it shows only the face from the shoulders up |
| Medicine: pills, capsules, injections, blood, doctors, labs | Closed unlabelled jars pushed away by a hand, or swapped for coffee |
| Creams: applying, rubbing in | A hand pushes unlabelled jars away |
| Anatomy animations: veins, nerves, see-through skin, skin layers, organs, brain | Not used |

Risky claims in the script (weight, fat, hormones, timelines of results, "clinical"): flag them in one short line at
script analysis (stage 1) so the editor knows. Never change the script text and do not discuss it (L1). Our own texts
follow the standing rules ("functional" or "adaptogenic", never "clinical").

Where the script itself needs a forbidden thing (a doctor, a bedroom scene, a belly), say so at stage 1 with the
"show instead" option from the table and let the editor decide before any sheet or still is made.

## 5. Filter words (generator refuses them, even negated)
Higgsfield refuses these; BytePlus Seedance on Comfy Router has its own content policy, so we avoid them everywhere.
| Avoid | Use instead |
|---|---|
| legs, thighs, waist, belly, body shape, chest, bare neck, bare wrists, bodies | "shot from the shoulders up", "wearing long loose knitwear" |
| flesh | pulp |
| see-through, x-ray, skin layers, anatomy, organs | leave out |
| estrogen | pink molecules |
| split open | opened |
| from behind | "seen from a distance"; for a walk away use "her back to the camera, walking away from the camera" (L30) |
| tripod, stand, phone stand | "locked-off shot", "static camera" |
| bed, lying down, rubbing cream into skin | seated in an armchair, a hand pushes the jars away |
| frother + switched on / used / turned on / lies still | "the frother lies on the table" |
| throws her head back, sturdy, light bounce, rosy flush, sparkling | a plain, neutral description |
Also risky as a combination: relaxing on a sofa + a device in the hand.

When a generation is refused (NSFW / "Failed" / content_policy_violation):
1. Try once more unchanged (once).
2. Remove the trigger words from the table.
3. Remove the risky element from that shot (for example the frother).
(First check L19: a refusal of every clip with sheets can be the key's permissions, not the words.)
Every time a prompt changes, show the editor the whole updated prompt and one short line on what changed and why,
never only the changed part.

## 6. Money: fix in the edit first
Before a regeneration, try the edit: a cut, a crop, a blur, extending the neighbouring shot, a speed change. A
regeneration is the last option (with standing step 12). As few prompts as possible, whole seconds only, no clip
nobody will use.

## 7. Localization and delivery
- Originals are made in German (DE), then localized; the markets change often (NL, ES, PL, HU, CZ ...), take them
  from Command Center.
- Higgsfield dubbing covers only ES, so it is not the basis. A localized version is a layer on the main version:
  the adapted market script, native voices, clips made from the main version's key frames, the speech check, and the
  market's rules.
- **Currency is always the local currency of the market** (editor, 4 Dec 2026), in every ad and every version:
  end card, on-screen text, report, anything we write, in the market's own symbol and format. This replaces the euro
  sign of the team standing rule for non-euro markets. Euro markets (DE, AT, NL, ES, FR, IT ...): "29,90 €";
  PL: "zł" (PLN, "119,99 zł"); HU: "Ft" (HUF, "11 990 Ft"); CZ: "Kč" (CZK, "749 Kč"); RO: "lei"; other markets:
  check the local symbol and format before use. Never convert a price ourselves: take the amount from the market
  script or brief. If a market script shows a foreign currency (for example € in the HU script), keep its words
  (L1) but flag it to the editor in one line at stage 1.
- Delivery: the final video goes to Command Center under the right script (it names itself). Watch for corrections;
  fix and deliver again before publication.

## 8. Conflicts with our lessons
- **Transformation look (decided by the editor, 4 Dec 2026):** the transformation must be striking, a perfect look,
  so it grabs our target viewer, middle-aged mothers. L62, L11, L13, L23 and L63 stay: a 10/10 after sheet (younger,
  sculpted face, slim, glam hair and makeup, flattering outfit) and a mid look in between. In the clips, show the
  change through the face, hair, makeup, outfit, posture and confidence in medium and medium close shots; never a
  close-up or camera move that focuses on the belly, waist, legs or thighs, no scales or measuring tapes (section 4).
  Do not flag this at stage 1 any more.
- **Doctors and clinics:** forbidden by Meta (section 4), but scripts have had a clinic and a surgeon (C20_FUENFZIG).
  Flag at stage 1 with the "show instead" option.
- **Bedroom and body words in approved prompts:** the team's approved benchmark has a bedroom scene with a bed and
  a glance at the waist (Szene_05, Szene_04a), and "from behind" in over-the-shoulder shots; Comfy Router accepted
  them. The Meta rule still applies to what is published: keep people standing or sitting, fully dressed, never
  lying, no body focus. "From behind" alone is flagged by preflight; "over-the-shoulder from behind X" is not.

## QA additions (checklist 6, on top of drama-ad)
- [ ] No handle anywhere in a shot with the tumbler; products not oversized, the same size in every shot.
- [ ] Our logo only on our products; no foreign logos; every other object without a brand.
- [ ] No repeated or merged shots; no tripod or camera in the shot.
- [ ] Objects do not vanish or teleport; hands have five fingers.
- [ ] Nothing from the section 4 table in any frame (body focus, bed, mirror, medicine, cream, anatomy).
- [ ] Preparation is right: level spoon, warm water, stirring, same colour, no spill, no milk unless scripted.
- [ ] Phone screen facing away; laptop lid blank.
