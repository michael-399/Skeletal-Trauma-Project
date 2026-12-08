from enum import Enum


class Sex(str, Enum):
    male = "male"
    probable_male = "probable male"
    female = "female"
    probable_female = "probable female"
    indeterminate = "indeterminate"
    nr = "NR"
    na = "NA"
    ne = "NE"


class AgeCategory(str, Enum):
    fetus = "fetus"
    infant = "infant"
    child = "child"
    adolescent = "adolescent"
    young_adult = "young adult"
    middle_adult = "middle adult"
    old_adult = "old adult"
    adult_unspecified = "adult (unspecified)"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Bone(str, Enum):
    frontal = "frontal"
    parietal = "parietal"
    occipital = "occipital"
    temporal = "temporal"
    sphenoid = "sphenoid"
    zygomatic = "zygomatic"
    maxilla = "maxilla"
    nasal = "nasal"
    mandible = "mandible"
    hyoid = "hyoid"
    cervical_vertebra = "cervical vertebra"
    thoracic_vertebra = "thoracic vertebra"
    lumbar_vertebra = "lumbar vertebra"
    sacrum = "sacrum"
    coccyx = "coccyx"
    rib = "rib"
    sternum = "sternum"
    clavicle = "clavicle"
    scapula = "scapula"
    humerus = "humerus"
    radius = "radius"
    ulna = "ulna"
    carpal = "carpal"
    metacarpal = "metacarpal"
    hand_phalanx = "hand phalanx"
    os_coxae = "os coxae"
    femur = "femur"
    patella = "patella"
    tibia = "tibia"
    fibula = "fibula"
    tarsal = "tarsal"
    metatarsal = "metatarsal"
    foot_phalanx = "foot phalanx"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Side(str, Enum):
    left = "left"
    right = "right"
    midline = "midline"
    bilateral = "bilateral"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Portion(str, Enum):
    proximal_epiphysis = "proximal epiphysis"
    proximal_metaphysis = "proximal metaphysis"
    diaphysis_proximal_third = "diaphysis proximal third"
    diaphysis_middle_third = "diaphysis middle third"
    diaphysis_distal_third = "diaphysis distal third"
    diaphysis_unspecified = "diaphysis (unspecified)"
    distal_metaphysis = "distal metaphysis"
    distal_epiphysis = "distal epiphysis"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Aspect(str, Enum):
    anterior = "anterior"
    posterior = "posterior"
    medial = "medial"
    lateral = "lateral"
    superior = "superior"
    inferior = "inferior"
    proximal = "proximal"
    distal = "distal"
    ectocranial = "ectocranial"
    endocranial = "endocranial"
    internal = "internal"
    external = "external"
    nr = "NR"
    na = "NA"
    ne = "NE"


class ExaminationMethod(str, Enum):
    macroscopic = "macroscopic"
    magnification_lens = "magnification (lens)"
    stereomicroscope = "stereomicroscope"
    sem = "SEM"
    radiograph = "radiograph"
    ct = "CT"
    micro_ct = "micro-CT"
    histology = "histology"
    nr = "NR"
    na = "NA"
    ne = "NE"


class LesionPattern(str, Enum):
    cut_mark = "cut mark"
    chop_mark = "chop mark"
    puncture = "puncture"
    depressed_fracture = "depressed fracture"
    linear_fracture = "linear fracture"
    comminuted_fracture = "comminuted fracture"
    radiating_fracture = "radiating fracture"
    concentric_fracture = "concentric fracture"
    penetrating_defect = "penetrating defect"
    projectile_wound = "projectile wound"
    perforation = "perforation"
    other = "other"
    nr = "NR"
    na = "NA"
    ne = "NE"


class CrossSection(str, Enum):
    v_shaped = "V-shaped"
    u_shaped = "U-shaped"
    flat_bottomed = "flat-bottomed"
    w_shaped = "W-shaped"
    irregular = "irregular"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Margin(str, Enum):
    sharp = "sharp"
    irregular = "irregular"
    roughened = "roughened"
    smoothed = "smoothed"
    bevelled = "bevelled"
    polished = "polished"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Timing(str, Enum):
    antemortem = "antemortem"
    perimortem = "perimortem"
    postmortem = "postmortem"
    uncertain = "uncertain"
    nr = "NR"
    na = "NA"
    ne = "NE"


# Healing stages after Sciano et al. (2020)
class HealingStage(str, Enum):
    none = "none"
    hematoma_1 = "1 hematoma"
    cellular_proliferation_periostitis_2 = "2 cellular proliferation / periostitis"
    soft_callus_3 = "3 soft callus"
    hard_callus_4 = "4 hard callus"
    remodelling_5 = "5 remodelling"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Feature(str, Enum):
    """Features scored in the observation table, grouped as in docs/data-schema.md."""

    # timing evidence, perimortem
    irregular_edges = "irregular edges"
    cortical_flakes_along_margins = "cortical flakes along margins"
    smoothed_margins = "smoothed margins"
    radiating_fractures = "radiating fractures"
    concentric_fractures = "concentric fractures"
    staining_preserved_along_margins = "staining preserved along margins"
    # timing evidence, postmortem
    lighter_coloured_margins = "lighter-coloured margins"
    regular_fragments = "regular fragments"
    gnawing_carnivore_punctures = "gnawing / carnivore punctures"
    other_taphonomic_evidence = "other taphonomic evidence"
    # timing evidence, antemortem
    periosteal_reaction = "periosteal reaction"
    rounded_remodelled_margins = "rounded/remodelled margins"
    # healing
    periosteal_callus = "periosteal callus"
    endosteal_callus = "endosteal callus"
    cortical_bridging = "cortical bridging"
    margin_resorption = "margin resorption"
    cortical_cavity_healing = "cortical cavity healing"
    cortical_continuity_restored = "cortical continuity restored"
    remodelling = "remodelling"
    medullary_canal_reorganisation = "medullary canal reorganisation"
    medullary_canal_obliteration = "medullary canal obliteration"
    sclerosis = "sclerosis"
    malunion = "malunion"
    non_union = "non-union"
    pseudoarthrosis = "pseudoarthrosis"
    secondary_infection = "secondary infection"
    # morphology
    visible_cut_marks = "visible cut marks"
    visible_fracture_line = "visible fracture line"
    associated_fracture_lines = "associated fracture lines"
    impaction = "impaction"
    crushing = "crushing"
    hinging = "hinging"
    peeling = "peeling"
    segmental_fracture = "segmental fracture"
    colour_differences = "colour differences"
    # injury type
    puncture = "puncture"
    chop = "chop"
    cut = "cut"
    stab_and_cut = "stab-and-cut"
    patterned_blunt_force = "patterned blunt-force"
    spider_web_blunt_force = "spider-web blunt-force"
    projectile = "projectile"


class ObservationStatus(str, Enum):
    present = "present"
    absent = "absent"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Certainty(str, Enum):
    certain = "certain"
    probable = "probable"
    possible = "possible"


class RecordBasis(str, Enum):
    source_text = "source text"
    source_figure = "source figure"
    supplementary_material = "supplementary material"
    direct_examination = "direct examination"
    user_photograph = "user photograph"
    nr = "NR"
    na = "NA"
    ne = "NE"


class FractureCompleteness(str, Enum):
    complete = "complete"
    incomplete = "incomplete"
    nr = "NR"
    na = "NA"
    ne = "NE"


class FractureConfiguration(str, Enum):
    transverse = "transverse"
    oblique = "oblique"
    spiral = "spiral"
    longitudinal = "longitudinal"
    butterfly = "butterfly"
    nr = "NR"
    na = "NA"
    ne = "NE"


class FractureMechanism(str, Enum):
    compression = "compression"
    avulsion = "avulsion"
    depression = "depression"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Basis(str, Enum):
    source_text = "source text"
    source_figure = "source figure"
    source_table = "source table"
    supplementary_material = "supplementary material"
    curator_assessment = "curator assessment"
    derived = "derived"


class TraumaCategory(str, Enum):
    blunt_force = "blunt force"
    sharp_force = "sharp force"
    sharp_blunt = "sharp-blunt"
    projectile = "projectile"
    stress_fracture = "stress fracture"
    not_trauma = "not trauma"
    uncertain = "uncertain"
    nr = "NR"
    na = "NA"
    ne = "NE"


class TraumaSubtype(str, Enum):
    # sharp force
    cut_incised = "cut (incised)"
    stab_puncture = "stab/puncture"
    stab_and_cut = "stab-and-cut"
    saw = "saw"
    # sharp-blunt
    chop = "chop"
    # blunt force
    depressed_fracture = "depressed fracture"
    patterned_depressed_fracture = "patterned depressed fracture"
    spider_web_fracture = "spider-web fracture"
    linear_fracture = "linear fracture"
    comminuted_fracture = "comminuted fracture"
    butterfly_fracture = "butterfly fracture"
    parry_fracture = "parry fracture"
    # projectile
    gunshot = "gunshot"
    arrowhead = "arrowhead"
    # stress fracture
    spondylolysis = "spondylolysis"
    # any category
    other = "other"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Differential(str, Enum):
    taphonomic_carnivore_gnawing = "taphonomic (carnivore gnawing)"
    taphonomic_rodent_gnawing = "taphonomic (rodent gnawing)"
    taphonomic_root_etching = "taphonomic (root etching)"
    taphonomic_excavation_damage = "taphonomic (excavation damage)"
    taphonomic_dry_bone_breakage = "taphonomic (dry-bone breakage)"
    taphonomic_weathering = "taphonomic (weathering)"
    anatomical_variation = "anatomical variation"
    bone_disease = "bone disease"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Quantity(str, Enum):
    length = "length"
    width = "width"
    depth = "depth"
    diameter = "diameter"
    area = "area"
    fracture_line_extent = "fracture line extent"
    longitudinal_extent = "longitudinal extent"
    callus_length = "callus length"
    callus_width = "callus width"
    normal_diameter = "normal diameter"
    diameter_at_callus = "diameter at callus"
    shortening = "shortening"
    displacement = "displacement"
    angulation = "angulation"
    rotation = "rotation"
    distance_from_landmark = "distance from landmark"
    total_bone_length = "total bone length"
    lesion_position = "lesion position"
    lesion_position_percent = "lesion position (% of bone length)"
    circumference_involved = "circumference involved"
    volume = "volume"
    fragment_count = "fragment count"
    nr = "NR"
    na = "NA"
    ne = "NE"


class ImageView(str, Enum):
    overview = "overview"
    detail = "detail"
    cross_section = "cross-section"
    radiograph = "radiograph"
    ct_slice = "CT slice"
    render_3d = "3D render"
    micrograph = "micrograph"
    nr = "NR"
    na = "NA"
    ne = "NE"


class Licence(str, Enum):
    cc_by = "CC BY"
    cc_by_nc = "CC BY-NC"
    cc_by_nc_nd = "CC BY-NC-ND"
    publisher_permission = "publisher permission"
    all_rights_reserved = "all rights reserved"
    unknown = "unknown"
    nr = "NR"
    na = "NA"
    ne = "NE"


class YesNoNR(str, Enum):
    yes = "yes"
    no = "no"
    nr = "NR"
    na = "NA"
    ne = "NE"


class YesNo(str, Enum):
    yes = "yes"
    no = "no"


class RecordSource(str, Enum):
    published = "published"
    user_case = "user_case"


class CauseOfDeath(str, Enum):
    yes = "yes"
    possible = "possible"
    no = "no"
    uncertain = "uncertain"
    nr = "NR"
    na = "NA"
    ne = "NE"


class InterpretationBy(str, Enum):
    source_authors = "source_authors"
    expert = "expert"
    user = "user"


class MeasurementUnit(str, Enum):
    mm = "mm"
    deg = "deg"
    mm2 = "mm2"
    mm3 = "mm3"
    percent = "percent"
    count = "count"


class MeasurementStatus(str, Enum):
    reported = "reported"
    nr = "NR"
    na = "NA"
    ne = "NE"


class ImageUsable(str, Enum):
    display_and_ml = "display_and_ml"
    display_only = "display_only"
    ml_only = "ml_only"
    none = "none"