// Guidance shown in the form (FR-12): how to fill each step, and what the
// controlled terms mean. Definitions follow the usual forensic-anthropology use
// of the terms and the healing stages of Scianò et al. (2020); the experts
// should review the wording before the tool is used for real cases.

/** Practical instructions per step, keyed by StepDef.key. */
export const STEP_GUIDES: Record<string, string[]> = {
  individual: [
    'Use your own reference as the case label: burial, inventory or case number.',
    'Sex and age come from the biological profile. Choose "probable" when the indicators do not all agree.',
    'Age categories: infant 0-2, child 3-12, adolescent 13-19, young adult 20-34, middle adult 35-49, old adult 50+ years. Type the exact estimate under "Age as written".',
    'Not reported: the source says nothing. Not assessable: you looked, but the remains do not allow an answer. Not applicable: the question does not apply. Leave a field empty only if you have not looked yet.',
  ],
  location: [
    'Put the bone in standard anatomical position before choosing side and aspects.',
    'Long bones: the shaft (diaphysis) is split into thirds; the metaphysis is the flared part next to the joint end (epiphysis).',
    'Select every surface the lesion reaches. One lesion often spans two aspects, e.g. posterior and medial.',
    'Joint involvement is "yes" when the lesion reaches an articular surface.',
  ],
  documentation: [
    'Photograph the whole bone first (overview), then the lesion close-up (detail).',
    'Put a scale bar in every photo, in the same plane as the lesion, and shoot perpendicular to the surface. Low, raking light shows cut marks best.',
    'Keep one clean photo without arrows or circles: annotated photos cannot be used for image comparison.',
    'List every examination method you used. Magnification helps to see striations, flakes and the floor of a cut.',
  ],
  morphology: [
    'Describe what you see, not what caused it: the cause is recorded in step 7.',
    'Count marks: each separate cut, puncture or fracture line is one mark. Several marks can come from one traumatic event.',
    'For fractures, record the configuration of the fracture line (see the definition under the field when you pick one).',
    'Add one mark card per cut or puncture below, with its cross-section, margins and flaking seen under magnification.',
  ],
  measurements: [
    'Use sliding calipers to 0.1 mm. Measure on the bone when you can; from a photo only with a scale bar in the same plane.',
    'Length: longest straight extent of the lesion. Width: perpendicular to the length, at the widest point. Depth: from the bone surface to the deepest point.',
    'Lesion position: distance from a fixed landmark (e.g. the proximal end). With the total bone length, it also gives the position as a percentage.',
    'If a value cannot be measured, leave it empty and choose Not assessable instead of guessing. Measurements of a single mark go in its mark card (step 4).',
  ],
  timing: [
    'Perimortem (fresh, wet bone): fracture edges the same colour as the surrounding bone, cortical flakes, hinging, plastic deformation, radiating or concentric fractures.',
    'Postmortem (dry bone): margins lighter than the surrounding surface, square or jagged edges, many small regular fragments.',
    'Antemortem: any sign of healing, such as woven bone, callus, or rounded and remodelled margins.',
    'No visible healing does not prove perimortem timing: healing is usually not visible in the first one to two weeks after injury.',
  ],
  classification: [
    'Sharp force: narrow defects with clean edges made by an edge or point (cuts, stabs, saw marks).',
    'Blunt force: an impact over a wider area, producing fractures, depressions or deformation.',
    'Sharp-blunt: a heavy edged tool (axe, machete) leaving a cut edge with crushing (chop).',
    'Projectile: gunshot or arrow wounds; look for bevelling on the entry and exit sides.',
    'Use certainty "probable" or "possible" rather than giving a confident answer you are unsure of, and list what you ruled out.',
  ],
  review: [
    'Check each block; "Edit" takes you back to that step.',
    'The similar published cases use only the fields you answered. Open a case to compare photos and interpretation.',
    'Publish when the description is complete: the case moves to Publications, where everyone can find and compare it.',
  ],
};

/** Short definitions of controlled terms, by vocabulary and value. */
export const DEFINITIONS: Record<string, Record<string, string>> = {
  portion: {
    'proximal epiphysis': 'Joint end closest to the trunk.',
    'proximal metaphysis': 'Flared zone between the proximal joint end and the shaft.',
    'diaphysis proximal third': 'Upper third of the shaft.',
    'diaphysis middle third': 'Middle third of the shaft.',
    'diaphysis distal third': 'Lower third of the shaft.',
    'diaphysis (unspecified)': 'Shaft, position along it not known.',
    'distal metaphysis': 'Flared zone between the shaft and the distal joint end.',
    'distal epiphysis': 'Joint end furthest from the trunk.',
  },
  lesion_pattern: {
    'cut mark': 'Linear groove made by an edge drawn across the bone.',
    'chop mark': 'Wide, deep notch from a heavy edged tool striking the bone, often with crushed margins.',
    puncture: 'Small, roughly round defect from a pointed object or tooth.',
    'depressed fracture': 'Area of bone pushed inward by an impact.',
    'linear fracture': 'Single fracture line without displacement.',
    'comminuted fracture': 'Bone broken into more than two fragments.',
    'radiating fracture': 'Fracture lines spreading outward from the impact point.',
    'concentric fracture': 'Fracture lines circling the impact point.',
    'penetrating defect': 'Object entered the bone without passing through.',
    'projectile wound': 'Defect made by a bullet, arrow or other projectile.',
    perforation: 'Defect passing through the whole bone wall.',
  },
  fracture_completeness: {
    complete: 'The fracture runs across the whole bone, separating it into parts.',
    incomplete: 'The fracture does not cross the whole bone (e.g. greenstick, crack).',
  },
  fracture_configuration: {
    transverse: 'Line perpendicular to the long axis of the bone.',
    oblique: 'Line at an angle (about 45°) to the long axis.',
    spiral: 'Line winding around the shaft; caused by twisting.',
    longitudinal: 'Line running along the long axis.',
    butterfly: 'A wedge-shaped fragment breaks away on the side opposite the impact.',
  },
  fracture_mechanism: {
    compression: 'Bone crushed along its axis (e.g. vertebral body).',
    avulsion: 'A fragment pulled off by a tendon or ligament.',
    depression: 'Surface pushed in by a focused impact.',
  },
  timing: {
    antemortem: 'Injury during life, with signs of healing.',
    perimortem: 'Injury at or around the time of death, while bone was still fresh; no healing.',
    postmortem: 'Damage after death, to dry bone.',
    uncertain: 'The evidence does not allow a decision.',
  },
  healing_stage: {
    none: 'No sign of healing.',
    '1 hematoma': 'Blood clot at the fracture site; not visible on dry bone.',
    '2 cellular proliferation / periostitis': 'Fine porous new bone on the surface near the injury.',
    '3 soft callus': 'Porous, woven-bone callus bridging the gap.',
    '4 hard callus': 'Dense, compact callus; fracture line still visible.',
    '5 remodelling': 'Callus reshaped toward the original contour; line faint or gone.',
  },
  cross_section: {
    'V-shaped': 'Narrow groove with sloping walls meeting at the floor; typical of a knife.',
    'U-shaped': 'Rounded floor; blunter edge or repeated strokes.',
    'flat-bottomed': 'Square floor, as from a saw tooth or a chisel.',
    'W-shaped': 'Two grooves side by side, e.g. a serrated blade.',
    irregular: 'No regular shape.',
  },
  margin: {
    sharp: 'Clean, well-defined edge.',
    irregular: 'Uneven, jagged edge.',
    roughened: 'Rough surface along the edge.',
    smoothed: 'Rounded, smooth edge; may indicate healing or wear.',
    bevelled: 'Edge sloping through the bone wall, typical of entry or exit wounds.',
    polished: 'Shiny, worn edge.',
  },
  trauma_category: {
    'blunt force': 'Impact over a wide area: fractures, depressions, deformation.',
    'sharp force': 'Edge or point: cuts, stabs, saw marks.',
    'sharp-blunt': 'Heavy edged tool, e.g. axe or machete (chop).',
    projectile: 'Bullet, arrow or other projectile.',
    'stress fracture': 'Fracture from repeated loading, not a single blow.',
    'not trauma': 'The lesion is not traumatic (e.g. taphonomic or disease).',
  },
  trauma_subtype: {
    'cut (incised)': 'Edge drawn along the bone; longer than deep.',
    'stab/puncture': 'Point driven into the bone; deeper than long.',
    'stab-and-cut': 'Point driven in, then drawn along.',
    saw: 'Repeated back-and-forth strokes; flat floor, striations.',
    chop: 'Heavy edged blow combining a cut and crushing.',
    'depressed fracture': 'Area pushed inward by an impact.',
    'patterned depressed fracture': 'Depression that keeps the shape of the weapon.',
    'spider-web fracture': 'Radiating and concentric lines around the impact point.',
    'linear fracture': 'Single straight fracture line.',
    'comminuted fracture': 'Many fragments.',
    'butterfly fracture': 'Wedge-shaped fragment breaking away opposite the impact on a long bone.',
    'parry fracture': 'Ulna shaft fracture from raising the forearm to block a blow.',
    gunshot: 'Bullet wound; bevelling shows direction.',
    arrowhead: 'Arrowhead wound or embedded point.',
    spondylolysis: 'Stress fracture of the vertebral arch (pars interarticularis).',
  },
};

/** Definitions of observation features shown in the present / absent rows. */
export const FEATURE_DEFINITIONS: Record<string, string> = {
  'irregular edges': 'Jagged fracture edges with the same colour as the surrounding bone.',
  'cortical flakes along margins': 'Small flakes of cortex lifted off at the edge of the defect.',
  'smoothed margins': 'Edges smooth to the touch, without sharp corners.',
  'radiating fractures': 'Lines spreading out from the impact point.',
  'concentric fractures': 'Lines circling the impact point.',
  'staining preserved along margins': 'Edges stained like the rest of the bone, so the break happened before burial.',
  'lighter-coloured margins': 'Edges paler than the surface: a fresh break in dry bone.',
  'regular fragments': 'Many small, square fragments, typical of dry-bone breakage.',
  'gnawing / carnivore punctures': 'Tooth pits, scores or punctures from animals.',
  'periosteal reaction': 'New bone laid on the surface in response to injury or infection.',
  'rounded/remodelled margins': 'Edges rounded off by healing.',
  'periosteal callus': 'Callus on the outer surface of the bone.',
  'endosteal callus': 'Callus inside the medullary canal.',
  'cortical bridging': 'New bone joining both sides of the fracture.',
  'visible cut marks': 'Linear grooves left by an edge.',
  'visible fracture line': 'A fracture line can be seen on the surface.',
  'associated fracture lines': 'Further fracture lines connected to the main lesion.',
  impaction: 'Fragments driven into each other.',
  crushing: 'Bone crushed at the point of contact.',
  hinging: 'A fragment bent but still attached, possible only in fresh bone.',
  peeling: 'Cortex peeled up like a lid, possible only in fresh bone.',
  'segmental fracture': 'Two fracture lines isolating a segment of shaft.',
  'colour differences': 'Margins differ in colour from the surrounding bone.',
};

/** Definition of one value, if known. */
export function definitionOf(vocab: string | undefined, value: string): string | undefined {
  return vocab ? DEFINITIONS[vocab]?.[value] : undefined;
}
