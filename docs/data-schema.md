# Lesion record data schema (draft v0.2)

Status: draft for team review validation (Jira: "Design lesion record data schema", "Validate schema and vocabularies").

v0.2 aligns the schema with the experts' recording template `Template_UK_English.xlsx` (121 columns, one row per trauma, plus a "Sources and legend" sheet per record) and the 11 records filled in `Trauma_UK_English.xlsx`. Section 8 maps every template column; section 9 lists what changed since v0.1 and what the code must follow.

## 1. Purpose and scope

The database links published images, lesion features, measurements and interpretations, one record per lesion. The same schema stores:

- **published cases**: lesions taken from the literature, used for keyword search and comparison images;
- **user cases**: lesions described by a user through the guided form.

Both share one structure so that a user's answers can be matched directly against published cases. The guided form is generated from this schema: every controlled vocabulary below becomes a choice in the form, and every free-text field becomes a notes box.

Out of scope for this version: ML/LLM suggestions, user accounts, report templates. They will reference `Lesion` by id and do not change the tables below.

## 2. Conventions

**Missing values.** Literature often omits information, and a photograph does not show everything. These states must be kept apart, because search and evaluation treat them differently:

| State | Meaning | Stored as |
|---|---|---|
| reported | the source gives a value, or it is clearly visible | the value |
| `NR` | not reported by the source | `"NR"` (vocabulary fields) or `status = "NR"` (measurements, observations) |
| `NA` | does not apply (e.g. callus size when there is no healing) | `"NA"` / `status = "NA"` |
| `NE` | not evaluable: the source is silent and the available text and images do not allow a judgement (e.g. the medullary canal in an external photograph) | `"NE"` / `status = "NE"` |
| empty | not yet entered by the curator | `null` |

The template uses all four of `NR`, `NA`, `NE` ("Not assessable") and a value, often in the same row, so `NE` is not merged into `NR`. Every vocabulary field and every `yes | no | NR` field also accepts `NA` and `NE`.

**Certainty.** Sources and curators hedge: "probably perimortem", "possible initial-stage spondylolysis", "probably incomplete". The value is stored as such and the hedge goes into a `certainty` field (`certain`, `probable`, `possible`) next to it, instead of adding "probably X" entries to every vocabulary. Search can then include or exclude hedged values.

**Where a value comes from.** Every value in the template carries an "Information basis" (article page, figure, or the curator's reason it cannot be assessed). These are stored in Field source (4.8), one row per field that needs it.

**Units.** Lengths in millimetres, angles in degrees, areas in mm², volumes in mm³, relative positions in percent of bone length, counts as plain numbers. Values are stored as numbers; the unit lives in the measurement row.

**Vocabularies.** Fields marked *(vocab)* take values from section 5. Fields marked *(multi)* take a list. Vocabularies are stored as data (lookup tables), not hard-coded, so experts can extend them without a code change.

**Verbatim text.** Most sections keep a `*_text` field with the source's own wording. Structured fields support search; the verbatim text preserves meaning when the vocabulary is too coarse.

## 3. Entity overview

```mermaid
erDiagram
    PUBLICATION ||--o{ INDIVIDUAL : describes
    INDIVIDUAL  ||--o{ LESION : has
    LESION      ||--o{ MARK : "consists of"
    MARK        ||--o{ MEASUREMENT : has
    LESION      ||--o{ MEASUREMENT : "has (lesion-level)"
    LESION      ||--o{ OBSERVATION : "scored for"
    MARK        ||--o{ OBSERVATION : "scored for (mark-level)"
    LESION      ||--o{ IMAGE : "documented by"
    PUBLICATION ||--o{ IMAGE : "figure from"
    LESION      ||--o{ FIELD_SOURCE : "values justified by"
```

- **Publication**: the source paper. User cases have no publication.
- **Individual**: one skeleton, as identified in the source (e.g. "116 Da").
- **Lesion**: one trauma (or suspected trauma) at one anatomical location. This is the unit of search, comparison and classification.
- **Mark**: an individual cut, puncture or fracture line inside a lesion. Needed because one lesion can have several marks with their own morphology and measurements (116 Da has two cut marks).
- **Measurement**: one quantity, for a mark or for the lesion as a whole.
- **Observation**: one feature scored as present, absent, not reported, not applicable or not evaluable, for a lesion or a mark (e.g. periosteal callus absent, hinging not reported, sclerosis not evaluable). Same idea as Measurement, for features instead of quantities.
- **Image**: one image file, with its licence and annotation status.
- **Field source**: where one field's value came from (article page, figure, curator's assessment), as in the template's "Sources and legend" sheet.

## 4. Fields

### 4.1 Publication

| Field | Type | Notes |
|---|---|---|
| id | id | |
| citation | text | Full reference, as shown in the app |
| authors | text | |
| year | integer | |
| title | text | |
| journal | text | |
| doi | text | Unique when present |

### 4.2 Individual (brief category: *Source and individual*)

| Field | Type | Notes |
|---|---|---|
| id | id | |
| publication_id | ref, nullable | Null for user cases |
| label | text | Identifier used in the source, e.g. `116 Da` |
| sex | vocab `sex` | |
| age_category | vocab `age_category` | |
| age_text | text | Verbatim, e.g. `>50 years` |
| site | text | e.g. `Spina necropolis, Ferrara` |
| country | text | |
| chronology_text | text | Verbatim, e.g. `5th–3rd c. BC` |
| chronology_start_year / chronology_end_year | integer, nullable | Negative for BC. Enables date-range filters |
| other_trauma | text | Other skeletal trauma reported for this individual, or `NR` |

### 4.3 Lesion

| Field | Type | Brief category | Notes |
|---|---|---|---|
| id | id | | |
| individual_id | ref | | |
| record_source | `published` \| `user_case` | | |
| case_ref | text | Source | Curator's record identifier, e.g. `T002` (template: "Trauma ID"). The figure goes in Image `figure_ref` |
| **Anatomical location** | | | |
| bone | vocab `bone` | Location | |
| element_text | text | Location | Specific element when `bone` is not precise enough, e.g. `L3`, `C4`, `5th rib` |
| side | vocab `side` | Location | |
| portion | vocab `portion` | Location | Long bones; `NA` for others |
| aspects | multi vocab `aspect` | Location | Posteromedial = `[posterior, medial]` |
| joint_involvement | `yes` \| `no` \| `NR` | Location | |
| location_text | text | Location | Relative position, verbatim |
| **Documentation** | | | |
| examination_methods | multi vocab `examination_method` | Documentation | |
| preservation_text | text | Documentation | e.g. `diaphyseal segment lacking the articular ends` |
| record_basis | multi vocab `record_basis` | Documentation | What the curator used to fill this record, e.g. `[source text, source figure]` |
| **Morphology** | | | |
| lesion_pattern | vocab `lesion_pattern` | Morphology | |
| mark_count / mark_count_status | integer, nullable / `reported` \| `NR` \| `NA` \| `NE` | Morphology | Number of cut marks; value only when status is `reported` |
| event_count / event_count_status | integer, nullable / `reported` \| `NR` \| `NA` \| `NE` | Morphology | Number of traumatic events |
| fragmentation | `yes` \| `no` \| `NR` | Morphology | Comminution |
| deformation | `yes` \| `no` \| `NR` | Morphology | Plastic deformation |
| fracture_completeness | `complete` \| `incomplete` \| `NR` \| `NA` \| `NE` | Morphology | Fractures only; `NA` for cut marks |
| fracture_configuration | multi vocab `fracture_configuration` | Morphology | Transverse, oblique, spiral, ... |
| fracture_mechanism | vocab `fracture_mechanism` | Morphology | Compression, avulsion, depression |
| morphology_text | text | Morphology | Includes case-specific remarks the template adds as extra columns (e.g. convergence of two marks, breaks at the ends) |
| *other features* | Observation rows | Morphology | Visible cut marks, associated fracture lines, impaction, crushing, hinging, peeling, segmental fracture, colour differences (4.6) |
| **Timing and healing** | | | |
| timing | vocab `timing` | Timing | As reported / assessed |
| timing_certainty | vocab `certainty` | Timing | "probably perimortem" = `perimortem` + `probable` |
| healing_present | `yes` \| `no` \| `NR` | Timing | |
| healing_stage | vocab `healing_stage` | Timing | `NA` when no healing |
| *timing evidence and healing indicators* | Observation rows | Timing | Replaces v0.1 `timing_features`; one row per feature with its state (4.6) |
| complications_text | text | Timing | Complications not covered by an Observation feature |
| **Classification and interpretation** | | | |
| trauma_category | vocab `trauma_category` | Interpretation | |
| trauma_subtype | vocab `trauma_subtype` | Interpretation | Main subtype. Valid subtypes depend on category. When several injury types apply at once (e.g. cut and stab-and-cut), each is also an `injury type` Observation |
| classification_certainty | vocab `certainty` | Interpretation | Applies to category and subtype |
| differential | multi vocab `differential` | Interpretation | Pseudopathology / variation / disease considered |
| instrument_text | text | Interpretation | e.g. `sword or dagger` |
| dynamics_text | text | Interpretation | e.g. `right-handed opponent, blow from behind` |
| vascular_involvement_text | text | Interpretation | |
| cause_of_death | `yes` \| `possible` \| `no` \| `uncertain` \| `NR` | Interpretation | |
| sequence_text | text | Interpretation | Relationship and order between marks/lesions |
| interpretation_by | `source_authors` \| `expert` \| `user` | Interpretation | Who made the interpretation. Never the ML/LLM |
| interpretation_text | text | Interpretation | Verbatim conclusion (template: "Descriptive diagnosis") |
| alternative_diagnosis_text | text | Interpretation | Alternatives considered and why rejected. Structured alternatives stay in `differential` |

### 4.4 Mark (brief category: *Lesion morphology*, per mark)

| Field | Type | Notes |
|---|---|---|
| id | id | |
| lesion_id | ref | |
| label | text | e.g. `main mark`, `second mark` |
| orientation_text | text | e.g. `oblique, proximal/superior to distal/inferior` |
| cross_section | vocab `cross_section` | Cut marks |
| floor_text | text | e.g. `deep bottom` |
| margins | multi vocab `margin` | |
| flaking | `yes` \| `no` \| `NR` | Cortical splintering / flake detachment |
| description_text | text | e.g. `sharp upper edge, roughened lower edge` |
| production_order | integer, nullable | 1 = produced first. Null when the order is not established |
| relationship_text | text | Relationship to other marks, e.g. `converges with main mark` |

### 4.5 Measurement (brief category: *Measurements*)

One row per quantity. A reported-as-missing quantity is still a row with `status = "NR"`, so we can count how often sources omit it.

Why a separate table rather than columns on Lesion or Mark:

- **Fewer columns:** about 22 quantities, each with a value, status and note, would mean about 66 mostly empty columns.
- **Both levels:** one table holds quantities for a single mark and for the whole lesion.
- **Easy to extend:** a new quantity is one new vocabulary entry, with no change to the database or the form.
- **Counts gaps:** "not reported" rows show how often papers leave a quantity out.

If the experts name only a fixed 3–4 quantities that matter (open question 4), plain columns with a status each would be simpler, and this decision should be revisited.

| Field | Type | Notes |
|---|---|---|
| id | id | |
| lesion_id | ref | |
| mark_id | ref, nullable | Null for lesion-level quantities |
| quantity | vocab `quantity` | |
| value | number, nullable | Null unless status is `reported` |
| unit | `mm` \| `deg` \| `mm2` \| `mm3` \| `percent` \| `count` | |
| status | `reported` \| `NR` \| `NA` \| `NE` | |
| note | text | e.g. `maximum` |

### 4.6 Observation (brief categories: *Lesion morphology*, *Timing and healing*, *Classification*)

One row per scored feature. The template scores about 40 features (periosteal callus, sclerosis, hinging, cut injury, ...) as present, absent, not reported, not applicable or not assessable, usually with a short qualifier. v0.1 stored only a list of features present (`timing_features`), which cannot tell "absent" from "nobody looked". The reasons for a separate table are the same as for Measurement: few columns, lesion and mark level in one place, new features are a vocabulary entry, and `NR` rows show what sources leave out.

| Field | Type | Notes |
|---|---|---|
| id | id | |
| lesion_id | ref | |
| mark_id | ref, nullable | Null for lesion-level features |
| feature | vocab `feature` | Grouped by `timing evidence`, `healing`, `morphology`, `injury type` |
| status | `present` \| `absent` \| `NR` \| `NA` \| `NE` | |
| certainty | vocab `certainty`, nullable | e.g. "probably present" |
| note | text | Verbatim qualifier, e.g. `external callus on posterior surface` |

One row per (lesion, mark, feature). A feature with no row has not been scored yet (empty).

### 4.7 Image (brief category: *Documentation*)

| Field | Type | Notes |
|---|---|---|
| id | id | |
| lesion_id | ref | |
| publication_id | ref, nullable | |
| photo_ref | text | Curator's photo identifier, e.g. `T002`, `T010A` (template: "Photo ID") |
| figure_ref | text | e.g. `Fig. 5A` (template: "Associated image") |
| bucket / object_key | text | Location in object storage; unique together |
| file_path | text | Path as stored at upload |
| view | vocab `image_view` | |
| has_scale | `yes` \| `no` | |
| has_annotations | `yes` \| `no` | Arrows, circles, labels drawn on the image |
| clean_version_id | ref to Image, nullable | Version with annotations masked. Only clean versions are used for similar-image search and ML training, so a model cannot learn the arrows as a shortcut |
| licence | vocab `licence` | |
| licence_note | text | Permission details, attribution text |
| usable | `display_and_ml` \| `display_only` \| `ml_only` \| `none` | Derived from licence; enforced by the app |

### 4.8 Field source

Where a value came from. Optional: only fields whose source matters get a row. The template fills it for every field ("Sources and legend" sheet).

| Field | Type | Notes |
|---|---|---|
| id | id | |
| lesion_id | ref | |
| field | text | A field name from 4.2–4.5 (e.g. `timing`, `individual.age_text`), `measurement:<quantity>`, `observation:<feature>`, `mark <label>: <field>`, or `template: <column>` for template columns with no schema field |
| basis | vocab `basis` | |
| basis_text | text | e.g. `Article pp. 6–7`, `Figure 4C`, `not assessable from a single oblique photograph` |

## 5. Controlled vocabularies (first proposal)

All vocabularies also accept `NR`, `NA` and `NE`.

- **sex**: male, probable male, female, probable female, indeterminate
- **age_category**: fetus, infant, child, adolescent, young adult, middle adult, old adult, adult (unspecified)
  (proposed ranges in years: infant 0–2, child 3–12, adolescent 13–19, young adult 20–34, middle adult 35–49, old adult 50+)
- **bone**: frontal, parietal, occipital, temporal, sphenoid, zygomatic, maxilla, nasal, mandible, hyoid, cervical vertebra, thoracic vertebra, lumbar vertebra, sacrum, coccyx, rib, sternum, clavicle, scapula, humerus, radius, ulna, carpal, metacarpal, hand phalanx, os coxae, femur, patella, tibia, fibula, tarsal, metatarsal, foot phalanx
- **side**: left, right, midline, bilateral
- **portion**: proximal epiphysis, proximal metaphysis, diaphysis proximal third, diaphysis middle third, diaphysis distal third, diaphysis (unspecified), distal metaphysis, distal epiphysis
- **aspect**: anterior, posterior, medial, lateral, superior, inferior, proximal, distal, ectocranial, endocranial, internal, external
- **examination_method**: macroscopic, magnification (lens), stereomicroscope, SEM, radiograph, CT, micro-CT, histology
- **lesion_pattern**: cut mark, chop mark, puncture, depressed fracture, linear fracture, comminuted fracture, radiating fracture, concentric fracture, penetrating defect, projectile wound, perforation, other
- **timing**: antemortem, perimortem, postmortem, uncertain
- **healing_stage** (after Scianò et al. 2020): none, 1 hematoma, 2 cellular proliferation / periostitis, 3 soft callus, 4 hard callus, 5 remodelling
- **certainty**: certain, probable, possible
- **record_basis**: source text, source figure, supplementary material, direct examination, user photograph
- **fracture_configuration**: transverse, oblique, spiral, longitudinal, butterfly
- **fracture_mechanism**: compression, avulsion, depression
- **feature** (Observation; replaces v0.1 `timing_feature`):
  - timing evidence, perimortem: irregular edges, cortical flakes along margins, smoothed margins, radiating fractures, concentric fractures, staining preserved along margins
  - timing evidence, postmortem: lighter-coloured margins, regular fragments, gnawing / carnivore punctures, other taphonomic evidence
  - timing evidence, antemortem: periosteal reaction, rounded/remodelled margins
  - healing: periosteal callus, endosteal callus, cortical bridging, margin resorption, cortical cavity healing, cortical continuity restored, remodelling, medullary canal reorganisation, medullary canal obliteration, sclerosis, malunion, non-union, pseudoarthrosis, secondary infection
  - morphology: visible cut marks, visible fracture line, associated fracture lines, impaction, crushing, hinging, peeling, segmental fracture, colour differences
  - injury type: puncture, chop, cut, stab-and-cut, patterned blunt-force, spider-web blunt-force, projectile

  v0.1's `callus`, `bridging`, `hinging fragments` and `plastic deformation` are now `periosteal callus`, `cortical bridging`, `hinging` and the `deformation` field. The template's "blunt-force injury to the vertebral column / post-cranium" flags are not stored: they follow from `trauma_category` and `bone`.
- **trauma_category**: blunt force, sharp force, sharp-blunt, projectile, stress fracture, not trauma, uncertain
- **trauma_subtype**:
  - sharp force: cut (incised), stab/puncture, stab-and-cut, saw
  - sharp-blunt: chop
  - blunt force: depressed fracture, patterned depressed fracture, spider-web fracture, linear fracture, comminuted fracture, butterfly fracture, parry fracture, other
  - projectile: gunshot, arrowhead, other
  - stress fracture: spondylolysis, other
- **basis**: source text, source figure, source table, supplementary material, curator assessment, derived
- **differential**: taphonomic (carnivore gnawing), taphonomic (rodent gnawing), taphonomic (root etching), taphonomic (excavation damage), taphonomic (dry-bone breakage), taphonomic (weathering), anatomical variation, bone disease
- **cross_section**: V-shaped, U-shaped, flat-bottomed, W-shaped, irregular
- **margin**: sharp, irregular, roughened, smoothed, bevelled, polished
- **quantity**: length, width, depth, diameter, area, fracture line extent, longitudinal extent, callus length, callus width, normal diameter, diameter at callus, shortening, displacement, angulation, rotation, distance from landmark, total bone length, lesion position, lesion position (% of bone length), circumference involved, volume, fragment count
- **image_view**: overview, detail, cross-section, radiograph, CT slice, 3D render, micrograph
- **licence**: CC BY, CC BY-NC, CC BY-NC-ND, publisher permission, all rights reserved, unknown

## 6. Example: individual 116 Da

Full record: [`data/seed/case_116Da.json`](../data/seed/case_116Da.json). Mapping from the brief:

| Brief category | Stored as |
|---|---|
| Source and individual | Publication (Manzon et al. 2024) + Individual `116 Da`: male, old adult, `>50 years`, Spina necropolis, -500 to -201, no other trauma |
| Anatomical location | femur, right, diaphysis (unspecified), aspects `[posterior, medial]`, joint involvement NR |
| Documentation | macroscopic + magnification; radiograph/CT not reported; preservation text; record basis `[source text, source figure]` |
| Lesion morphology | Lesion: cut mark, `mark_count = 2`, `event_count_status = NE` (one or two events cannot be decided). Mark 1: oblique, V-shaped, flaking, sharp + roughened margins. Mark 2: proximal–distal. Observations: visible cut marks present, associated fracture lines NR, colour differences NE |
| Measurements | Mark 1 depth 1.4 mm (reported, maximum); length, width NR. Mark 2 depth, length, width NR |
| Timing and healing | perimortem (certain), healing `no`, stage `NA`; healing observations (periosteal callus, cortical bridging, margin resorption, remodelling, ...) `absent` |
| Classification | sharp force / cut; sword or dagger; dynamics, vascular involvement, sequence as text; cause of death `uncertain`; by source authors |

Nothing in the brief's example is lost. Two items needed free text (dynamics, mark sequence); that is acceptable because they are interpretations, not search keys.

## 7. How the app uses the schema

- **Guided form**: one step per brief category, in the order of section 4.3. Choices come from vocabularies; `uncertain` / `NR` / "cannot tell" (`NE`) is always offered. Observations are shown per group as present / absent / cannot tell.
- **Keyword search and filters**: filter on bone, side, portion, timing, trauma category/subtype, lesion pattern, observations marked present; full-text search on `*_text` fields and citation. Hedged values (`probable`, `possible`) can be included or excluded.
- **Similar cases**: compare a user case with published cases by overlap of structured fields and of observations scored `present` or `absent` on both sides (score per matching field), shown with their clean images.
- **Evaluation (Sprint 3)**: train/test split by `individual_id` and `publication_id`, label = `trauma_category` + `timing` where `interpretation_by` is `source_authors` or `expert`.

## 8. Mapping from the recording template

Column numbers refer to `Template_UK_English.xlsx`, sheet "Trauma". Template cells often hold a state and a qualifier in one cell ("Present — external callus on the posterior surface", "Not assessable — original fracture margins remodelled"); on import the state goes to the value or `status`, and the qualifier to `note`, the matching `*_text` field, or Field source.

| Template columns | Stored as |
|---|---|
| 1 Trauma ID | Lesion `case_ref` |
| 2 Case ID, 8 Individual | Individual `label` |
| 3 Article/Book, 4 Authors, 5 DOI, 7 Reference | Publication `title`, `authors`, `doi`, `citation` |
| 6 Photo ID | Image `photo_ref` |
| 9 Sex, 10 Age at death, 11 Site, 12 Chronology | Individual `sex`, `age_category` + `age_text`, `site`, `chronology_*` |
| 13 Bone and side | `bone`, `element_text`, `side` |
| 14 Anatomical portion, 15 Surface, 16 Position along the bone | `portion`, `aspects`, `location_text` |
| 17–32 Total bone length … Volume | Measurement rows. Fracture-line length = `fracture line extent`; surface area involved = `area`; the others have a quantity of the same name |
| 33 Joint involvement | `joint_involvement` |
| 34 Preservation of the photographed specimen | `preservation_text` |
| 35 Authors' observation method, 37 Radiograph / CT of the lesion | `examination_methods` |
| 36 Documentation used for this record | `record_basis` |
| 38 Associated image, 39 Photographic scale | Image `figure_ref`, `has_scale` |
| 40 Lesion timing | `timing` + `timing_certainty` |
| 41 Macroscopic healing, 42 Healing stage | `healing_present`, `healing_stage` |
| 43–51, 53–57 Periosteal callus … Secondary infection | Observation, group `healing` |
| 52 Visible fracture line, 60 Visible cut marks, 61 Associated fracture lines, 65 Impaction, 67 Crushing, 68 Hinging, 69 Peeling, 71 Segmental fracture, 77 Colour differences | Observation, group `morphology` |
| 58 Number of cut marks, 59 Number of traumatic events | `mark_count`, `event_count` (with status) |
| 62 Complete / incomplete fracture | `fracture_completeness` |
| 63 Transverse / oblique / spiral / longitudinal | `fracture_configuration`; for cut marks, Mark `orientation_text` |
| 64 Comminution, 66 Number of fragments or flakes | `fragmentation`; Measurement `fragment count` |
| 70 Plastic deformation | `deformation` |
| 72 Compression / avulsion / depression | `fracture_mechanism` |
| 73 Orientation of marks, 74 Margins, 75 Surface / floor, 76 Flaking, 78 V-shaped cross-section | Mark `orientation_text`, `margins`, `floor_text`, `flaking`, `cross_section` (for fractures without marks: `morphology_text`) |
| 79 General category, 80 Specific subtype | `trauma_category`, `trauma_subtype`, `classification_certainty` |
| 81–86, 89 Puncture … Projectile injury | Observation, group `injury type` |
| 87, 88 Blunt-force injury to the vertebral column / post-cranium | Not stored; derived from `trauma_category` + `bone` |
| 90 Proposed weapon/tool | `instrument_text` |
| 91 Proposed mechanism, 92 Proposed assailant handedness | `dynamics_text` |
| 93 Possible vascular involvement, 94 Established cause of death | `vascular_involvement_text`, `cause_of_death` |
| 95 Other skeletal trauma in the same individual | Individual `other_trauma` |
| 96–101 Case-specific columns (convergence of the two marks, ...) | `morphology_text`, Mark `relationship_text` |
| 102–119 S01 / S02 — Mark ID … Number of events | Mark `label`, `orientation_text`, `cross_section`, `relationship_text`, `production_order`; Measurement `length`, `width`, `depth` per mark; number of events goes to the lesion's `event_count` |
| 120 Descriptive diagnosis, 121 Alternative diagnosis | `interpretation_text`, `alternative_diagnosis_text` (+ `differential`) |
| "Sources and legend" sheet, column "Information basis" | Field source |

## 9. Changes since v0.1

Added:

- Missing-value state `NE` (not evaluable), and `certainty` fields (`timing_certainty`, `classification_certainty`, Observation `certainty`).
- Lesion: `element_text`, `record_basis`, `event_count` / `event_count_status`, `fracture_completeness`, `fracture_configuration`, `fracture_mechanism`, `alternative_diagnosis_text`. `mark_count_status` (already in the database) is now documented.
- Mark: `production_order`, `relationship_text`.
- Image: `photo_ref`. `bucket` / `object_key` (already in the database) are now documented.
- Tables: Observation (4.6), Field source (4.8).
- Vocabularies: `stress fracture` category; subtypes stab-and-cut, patterned depressed fracture, spider-web fracture, butterfly fracture, parry fracture, spondylolysis; 10 new quantities; units `mm3`, `percent`, `count`; image view `3D render`; new `certainty`, `record_basis`, `fracture_configuration`, `fracture_mechanism`, `feature` and `basis` vocabularies.

Removed:

- Lesion `timing_features`: replaced by Observation rows, which also record `absent` and `NE`.

Implemented in `init-db/02-create.sql`, `API/src/models/` and `frontend/src/types/publication.ts`. The API accepts `observations` and `field_sources` lists on a lesion, and `observations` on a mark, next to the existing `measurements`. Two v0.1 code bugs were fixed on the way:

- `timing_enum` lacked a comma after `'probably perimortem'`, so PostgreSQL joined it with the next line into the single value `probably perimortempostmortem` and `postmortem` was not a valid timing. "probably perimortem" is gone in favour of `timing_certainty`.
- `stress fracture` was in the database enum but not in `TraumaCategory` in `enums.py`.

`init-db` scripts run only on an empty database volume, so existing local databases must be recreated after the enums change.
