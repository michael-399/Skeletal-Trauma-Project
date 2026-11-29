from enum import Enum


class Sex(str, Enum):
    male = "male"
    probable_male = "probable male"
    female = "female"
    probable_female = "probable female"
    indeterminate = "indeterminate"
    nr = "NR"
    na = "NA"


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


class Side(str, Enum):
    left = "left"
    right = "right"
    midline = "midline"
    bilateral = "bilateral"
    nr = "NR"
    na = "NA"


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


class CrossSection(str, Enum):
    v_shaped = "V-shaped"
    u_shaped = "U-shaped"
    flat_bottomed = "flat-bottomed"
    w_shaped = "W-shaped"
    irregular = "irregular"
    nr = "NR"
    na = "NA"


class Margin(str, Enum):
    sharp = "sharp"
    irregular = "irregular"
    roughened = "roughened"
    smoothed = "smoothed"
    bevelled = "bevelled"
    polished = "polished"
    nr = "NR"
    na = "NA"


class Timing(str, Enum):
    antemortem = "antemortem"
    perimortem = "perimortem"
    postmortem = "postmortem"
    uncertain = "uncertain"
    nr = "NR"
    na = "NA"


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


class TimingFeature(str, Enum):
    # perimortem
    irregular_edges = "irregular edges"
    hinging_fragments = "hinging fragments"
    cortical_flakes_along_margins = "cortical flakes along margins"
    smoothed_margins = "smoothed margins"
    radiating_fractures = "radiating fractures"
    concentric_fractures = "concentric fractures"
    staining_preserved_along_margins = "staining preserved along margins"
    plastic_deformation = "plastic deformation"
    # postmortem
    lighter_coloured_margins = "lighter-coloured margins"
    regular_fragments = "regular fragments"
    gnawing_carnivore_punctures = "gnawing / carnivore punctures"
    other_taphonomic_evidence = "other taphonomic evidence"
    # antemortem
    periosteal_reaction = "periosteal reaction"
    callus = "callus"
    rounded_remodelled_margins = "rounded/remodelled margins"
    bridging = "bridging"
    nr = "NR"
    na = "NA"


class TraumaCategory(str, Enum):
    blunt_force = "blunt force"
    sharp_force = "sharp force"
    sharp_blunt = "sharp-blunt"
    projectile = "projectile"
    not_trauma = "not trauma"
    uncertain = "uncertain"
    nr = "NR"
    na = "NA"


class TraumaSubtype(str, Enum):
    # sharp force
    cut_incised = "cut (incised)"
    stab_puncture = "stab/puncture"
    saw = "saw"
    # sharp-blunt
    chop = "chop"
    # blunt force
    depressed_fracture = "depressed fracture"
    linear_fracture = "linear fracture"
    comminuted_fracture = "comminuted fracture"
    other = "other"
    # projectile
    gunshot = "gunshot"
    arrowhead = "arrowhead"
    nr = "NR"
    na = "NA"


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


class Quantity(str, Enum):
    length = "length"
    width = "width"
    depth = "depth"
    diameter = "diameter"
    area = "area"
    fracture_line_extent = "fracture line extent"
    callus_length = "callus length"
    callus_width = "callus width"
    displacement = "displacement"
    angulation = "angulation"
    rotation = "rotation"
    distance_from_landmark = "distance from landmark"
    nr = "NR"
    na = "NA"


class ImageView(str, Enum):
    overview = "overview"
    detail = "detail"
    cross_section = "cross-section"
    radiograph = "radiograph"
    ct_slice = "CT slice"
    micrograph = "micrograph"
    nr = "NR"
    na = "NA"


class Licence(str, Enum):
    cc_by = "CC BY"
    cc_by_nc = "CC BY-NC"
    cc_by_nc_nd = "CC BY-NC-ND"
    publisher_permission = "publisher permission"
    all_rights_reserved = "all rights reserved"
    unknown = "unknown"
    nr = "NR"
    na = "NA"


class YesNoNR(str, Enum):
    yes = "yes"
    no = "no"
    nr = "NR"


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


class InterpretationBy(str, Enum):
    source_authors = "source_authors"
    expert = "expert"
    user = "user"


class MeasurementUnit(str, Enum):
    mm = "mm"
    deg = "deg"
    mm2 = "mm2"


class MeasurementStatus(str, Enum):
    reported = "reported"
    nr = "NR"
    na = "NA"


class ImageUsable(str, Enum):
    display_and_ml = "display_and_ml"
    display_only = "display_only"
    ml_only = "ml_only"
    none = "none"