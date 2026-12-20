"""
Flower Guide - Oxford Flowers 102 gardening reference database.

Important:
- The 102 display labels match the Oxford Flowers 102 class vocabulary.
- Care guidance is a horticultural starting point grouped by plant habit,
  not a substitute for cultivar/species-level local advice.
- Some dataset labels are ambiguous common names or cultivars. Scientific
  names are marked "needs verification" where the label is not taxonomically
  precise.
- For hot, dry climates (e.g. Biskra), use the climate notes and monitor soil;
  do not apply fixed watering calendars blindly.
"""

from copy import deepcopy
import re

FLOWER_CLASSES = ['pink primrose', 'hard-leaved pocket orchid', 'canterbury bells', 'sweet pea', 'english marigold', 'tiger lily', 'moon orchid', 'bird of paradise', 'monkshood', 'globe thistle', 'snapdragon', "colt's foot", 'king protea', 'spear thistle', 'yellow iris', 'globe-flower', 'purple coneflower', 'peruvian lily', 'balloon flower', 'giant white arum lily', 'fire lily', 'pincushion flower', 'fritillary', 'red ginger', 'grape hyacinth', 'corn poppy', 'prince of wales feathers', 'stemless gentian', 'artichoke', 'sweet william', 'carnation', 'garden phlox', 'love in the mist', 'mexican aster', 'alpine sea holly', 'ruby-lipped cattleya', 'cape flower', 'great masterwort', 'siam tulip', 'lenten rose', 'barbeton daisy', 'daffodil', 'sword lily', 'poinsettia', 'bolero deep blue', 'wallflower', 'marigold', 'buttercup', 'oxeye daisy', 'common dandelion', 'petunia', 'wild pansy', 'primula', 'sunflower', 'pelargonium', 'bishop of llandaff', 'gaura', 'geranium', 'orange dahlia', 'pink-yellow dahlia?', 'cautleya spicata', 'japanese anemone', 'black-eyed susan', 'silverbush', 'californian poppy', 'osteospermum', 'spring crocus', 'bearded iris', 'windflower', 'tree poppy', 'gazania', 'azalea', 'water lily', 'rose', 'thorn apple', 'morning glory', 'passion flower', 'lotus', 'toad lily', 'anthurium', 'frangipani', 'clematis', 'hibiscus', 'columbine', 'desert-rose', 'tree mallow', 'magnolia', 'cyclamen', 'watercress', 'canna lily', 'hippeastrum', 'bee balm', 'ball moss', 'foxglove', 'bougainvillea', 'camellia', 'mallow', 'mexican petunia', 'bromelia', 'blanket flower', 'trumpet creeper', 'blackberry lily']

CARE_PROFILES = {'aquatic': {'light': 'Full sun to partial sun (species-dependent)', 'water': 'Grow in a pond or consistently water-saturated aquatic medium; do not let roots dry.', 'soil': 'Heavy loam or aquatic planting substrate; keep contained in a suitable pond basket.', 'temperature': 'Warm growing conditions; protect tropical aquatic species from cold.', 'planting': 'Plant in a pond basket at the depth recommended for the species; avoid introducing invasive plants into natural waterways.', 'feeding': 'Use only pond-safe aquatic plant fertilizer at label rates.', 'pruning': 'Remove dead leaves and spent flowers; divide crowded plants when appropriate.', 'bloom': 'Usually spring to summer, varying by species and climate.', 'caution': 'Do not release cultivated aquatic plants into natural waterways.'}, 'orchid': {'light': 'Bright, indirect light; avoid harsh midday sun.', 'water': 'Water when the growing medium is nearly dry; drain completely and never leave roots standing in water.', 'soil': 'Airy orchid bark or species-appropriate epiphytic medium; ordinary garden soil is unsuitable.', 'temperature': 'Warm to intermediate temperatures; exact range depends strongly on orchid species.', 'planting': 'Use a ventilated orchid pot and keep the crown/rhizome at the correct level.', 'feeding': 'Use dilute orchid fertilizer during active growth; periodically flush the medium with plain water.', 'pruning': 'Remove only dead roots and spent flower spikes; sterilize cutting tools.', 'bloom': 'Varies by orchid species and growing conditions.', 'caution': 'Do not apply generic terrestrial-flower watering schedules.'}, 'tropical': {'light': 'Bright light; many species prefer morning sun or filtered afternoon light in hot climates.', 'water': 'Water thoroughly during active growth, then allow the surface or upper medium to dry as appropriate; avoid waterlogging.', 'soil': 'Rich, airy, well-draining medium with organic matter.', 'temperature': 'Warm conditions; protect from cold and sudden temperature drops.', 'planting': 'Plant after cold risk has passed; use a container if winter protection is needed.', 'feeding': 'Feed lightly during active growth with a balanced fertilizer; reduce during dormancy.', 'pruning': 'Remove damaged leaves and spent blooms; use clean tools.', 'bloom': 'Usually warm-season or year-round in suitable climates; species-dependent.', 'caution': 'Some tropical species are toxic or irritating; identify the plant before handling or ingesting.'}, 'succulent': {'light': 'Very bright light and some direct sun; acclimate gradually to stronger sunlight.', 'water': 'Water deeply, then let the growing medium dry substantially before watering again.', 'soil': 'Very free-draining gritty cactus/succulent mix.', 'temperature': 'Warm, frost-free conditions; protect from cold and prolonged wet.', 'planting': 'Use a pot with drainage holes; avoid burying the stem or caudex.', 'feeding': 'Feed sparingly during active growth with diluted succulent fertilizer.', 'pruning': 'Remove dead growth; avoid unnecessary cuts to the stem or caudex.', 'bloom': 'Season varies by species and climate.', 'caution': 'Overwatering is a common cause of decline; some species have toxic sap.'}, 'mediterranean': {'light': 'Full sun; provide light afternoon shade during extreme heat where needed.', 'water': 'Water deeply while establishing; once established, water when the soil has dried between waterings.', 'soil': 'Well-drained soil; avoid persistently wet roots.', 'temperature': 'Generally suited to sun and warm conditions; frost tolerance varies by species.', 'planting': 'Plant in a sunny, well-drained position; improve drainage rather than creating a water-retentive bed.', 'feeding': 'Use modest fertilizer; excessive nitrogen can cause weak leafy growth.', 'pruning': 'Remove dead or spent growth; prune at the season appropriate to the species.', 'bloom': 'Often spring through summer; exact season depends on species and local climate.', 'caution': 'In very hot, dry climates, establish with regular deep watering and mulch the root zone.'}, 'bulb': {'light': 'Usually full sun to partial shade, depending on species.', 'water': 'Keep lightly moist during active growth; reduce watering after foliage naturally dies back during dormancy.', 'soil': 'Loose, well-drained soil; bulbs and corms rot in waterlogged ground.', 'temperature': 'Many need a seasonal cool or dry rest; heat and cold tolerance differ by species.', 'planting': 'Plant bulbs/corms at species-appropriate depth and orientation; do not assume one depth fits all.', 'feeding': 'Feed during active leaf growth with a balanced bulb fertilizer.', 'pruning': 'Allow foliage to yellow naturally before removing it; leaves recharge the bulb.', 'bloom': 'Often seasonal and linked to dormancy; varies by species.', 'caution': 'Some bulbs are poisonous if eaten; keep away from children and pets.'}, 'woodland': {'light': 'Partial shade or filtered light; protect from intense afternoon sun.', 'water': 'Keep evenly moist but not waterlogged, especially during active growth.', 'soil': 'Humus-rich, moisture-retentive but well-drained soil.', 'temperature': 'Many prefer cool to moderate conditions; heat tolerance varies.', 'planting': 'Plant in a sheltered bed with organic mulch; avoid hot reflected surfaces.', 'feeding': 'Top-dress with compost in the growing season; avoid heavy feeding.', 'pruning': 'Remove dead leaves and spent flowers; avoid cutting back healthy foliage too early.', 'bloom': 'Often spring or autumn depending on species.', 'caution': 'May struggle in hot, exposed sites; provide shade and monitor moisture.'}, 'temperate': {'light': 'Full sun to partial shade; check the species-specific preference.', 'water': 'Water regularly while establishing; thereafter water according to soil moisture and weather.', 'soil': 'Fertile, well-drained soil; incorporate compost where needed.', 'temperature': 'Best growth in mild to moderate conditions; heat and frost tolerance vary.', 'planting': 'Plant in a position matching mature size and light needs; allow airflow.', 'feeding': 'Apply a balanced, moderate fertilizer during active growth if soil fertility is low.', 'pruning': 'Deadhead as needed; prune at the correct season for the plant type.', 'bloom': 'Season varies by species, cultivar, and climate.', 'caution': 'Avoid assuming all plants in this broad group share identical needs.'}}

GROUP_BY_FLOWER = {'water lily': 'aquatic', 'lotus': 'aquatic', 'watercress': 'aquatic', 'hard-leaved pocket orchid': 'orchid', 'moon orchid': 'orchid', 'ruby-lipped cattleya': 'orchid', 'desert-rose': 'succulent', 'ball moss': 'succulent', 'bird of paradise': 'tropical', 'giant white arum lily': 'tropical', 'fire lily': 'tropical', 'red ginger': 'tropical', 'siam tulip': 'tropical', 'poinsettia': 'tropical', 'cautleya spicata': 'tropical', 'anthurium': 'tropical', 'frangipani': 'tropical', 'hibiscus': 'tropical', 'canna lily': 'tropical', 'hippeastrum': 'tropical', 'bromelia': 'tropical', 'tiger lily': 'bulb', 'yellow iris': 'bulb', 'peruvian lily': 'bulb', 'fritillary': 'bulb', 'grape hyacinth': 'bulb', 'daffodil': 'bulb', 'sword lily': 'bulb', 'spring crocus': 'bulb', 'bearded iris': 'bulb', 'crocus': 'bulb', 'blackberry lily': 'bulb', 'monkshood': 'woodland', 'globe-flower': 'woodland', 'lenten rose': 'woodland', 'japanese anemone': 'woodland', 'toad lily': 'woodland', 'columbine': 'woodland', 'cyclamen': 'woodland', 'foxglove': 'woodland', 'primula': 'woodland', 'pink primrose': 'woodland', 'king protea': 'mediterranean', 'globe thistle': 'mediterranean', 'spear thistle': 'mediterranean', 'alpine sea holly': 'mediterranean', 'cape flower': 'mediterranean', 'silverbush': 'mediterranean', 'californian poppy': 'mediterranean', 'osteospermum': 'mediterranean', 'gazania': 'mediterranean', 'common dandelion': 'mediterranean', 'pelargonium': 'mediterranean', 'gaura': 'mediterranean', 'geranium': 'mediterranean', 'wallflower': 'mediterranean', 'marigold': 'mediterranean', 'english marigold': 'mediterranean', 'sunflower': 'mediterranean', 'tree poppy': 'mediterranean', 'bougainvillea': 'mediterranean', 'blanket flower': 'mediterranean', 'mexican aster': 'mediterranean', 'canterbury bells': 'temperate', 'sweet pea': 'temperate', 'snapdragon': 'temperate', "colt's foot": 'temperate', 'purple coneflower': 'temperate', 'balloon flower': 'temperate', 'pincushion flower': 'temperate', 'corn poppy': 'temperate', 'prince of wales feathers': 'temperate', 'stemless gentian': 'temperate', 'artichoke': 'temperate', 'sweet william': 'temperate', 'carnation': 'temperate', 'garden phlox': 'temperate', 'love in the mist': 'temperate', 'great masterwort': 'temperate', 'barbeton daisy': 'temperate', 'bolero deep blue': 'temperate', 'buttercup': 'temperate', 'oxeye daisy': 'temperate', 'petunia': 'temperate', 'wild pansy': 'temperate', 'bishop of llandaff': 'temperate', 'orange dahlia': 'temperate', 'pink-yellow dahlia?': 'temperate', 'black-eyed susan': 'temperate', 'windflower': 'temperate', 'azalea': 'temperate', 'rose': 'temperate', 'thorn apple': 'temperate', 'morning glory': 'temperate', 'passion flower': 'temperate', 'clematis': 'temperate', 'tree mallow': 'temperate', 'magnolia': 'temperate', 'bee balm': 'temperate', 'camellia': 'temperate', 'mallow': 'temperate', 'mexican petunia': 'temperate', 'trumpet creeper': 'temperate'}

SCIENTIFIC_NAMES = {'sunflower': 'Helianthus annuus', 'rose': 'Rosa spp.', 'english marigold': 'Calendula officinalis', 'marigold': 'Tagetes spp. (commonly)', 'common dandelion': 'Taraxacum officinale', 'bird of paradise': 'Strelitzia reginae (commonly)', 'water lily': 'Nymphaea spp.', 'lotus': 'Nelumbo nucifera (commonly)', 'hibiscus': 'Hibiscus spp.', 'bougainvillea': 'Bougainvillea spp.', 'frangipani': 'Plumeria spp.', 'anthurium': 'Anthurium spp.', 'poinsettia': 'Euphorbia pulcherrima', 'desert-rose': 'Adenium obesum', 'foxglove': 'Digitalis purpurea (commonly)', 'daffodil': 'Narcissus spp.', 'tiger lily': 'Lilium lancifolium', 'carnation': 'Dianthus caryophyllus', 'sweet pea': 'Lathyrus odoratus', 'petunia': 'Petunia × atkinsiana', 'purple coneflower': 'Echinacea purpurea', 'black-eyed susan': 'Rudbeckia hirta', 'gaura': 'Oenothera lindheimeri', 'passion flower': 'Passiflora spp.', 'morning glory': 'Ipomoea spp.', 'clematis': 'Clematis spp.', 'magnolia': 'Magnolia spp.', 'camellia': 'Camellia spp.', 'azalea': 'Rhododendron spp. (azalea group)', 'garden phlox': 'Phlox paniculata (commonly)', 'snapdragon': 'Antirrhinum majus', 'canterbury bells': 'Campanula medium', 'sweet william': 'Dianthus barbatus', 'balloon flower': 'Platycodon grandiflorus', 'columbine': 'Aquilegia spp.', 'canna lily': 'Canna indica hybrids (commonly)', 'hippeastrum': 'Hippeastrum spp.', 'bee balm': 'Monarda didyma / Monarda spp.', 'californian poppy': 'Eschscholzia californica', 'osteospermum': 'Osteospermum spp.', 'gazania': 'Gazania rigens (commonly)', 'watercress': 'Nasturtium officinale', 'artichoke': 'Cynara cardunculus var. scolymus', 'thorn apple': 'Datura stramonium (commonly)', 'mallow': 'Malva spp.', 'tree mallow': 'Malva / Lavatera spp.', 'mexican petunia': 'Ruellia simplex', 'blackberry lily': 'Iris domestica', 'spring crocus': 'Crocus spp.', 'bearded iris': 'Iris germanica hybrids', 'globe thistle': 'Echinops spp.', 'king protea': 'Protea cynaroides', 'red ginger': 'Alpinia purpurata', 'grape hyacinth': 'Muscari armeniacum (commonly)', 'fritillary': 'Fritillaria spp.', "colt's foot": 'Tussilago farfara', 'yellow iris': 'Iris pseudacorus'}

def _key(name):
    """Normalize class names for reliable lookup."""
    return re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()

# Build a complete record for every Oxford Flowers 102 label.
FLOWER_DATABASE = {}
for flower_name in FLOWER_CLASSES:
    group = GROUP_BY_FLOWER.get(flower_name, "temperate")
    record = {
        "common_name": flower_name,
        "scientific_name": SCIENTIFIC_NAMES.get(
            flower_name, "Species identification varies; verify the exact botanical species."
        ),
        "scientific_name_status": (
            "common-name mapping; verify cultivar/species"
            if flower_name not in SCIENTIFIC_NAMES
            else "commonly used botanical mapping; verify exact cultivar"
        ),
        "plant_group": group,
        "description": (
            f"{flower_name.title()} is one of the flower categories recognized "
            "by the Oxford Flowers 102 image dataset."
        ),
        **deepcopy(CARE_PROFILES[group]),
        "hot_dry_climate": (
            "In very hot, dry weather, check soil moisture frequently during establishment, "
            "water at the root zone in the cooler part of the day, and use mulch where "
            "appropriate. Provide afternoon shade for plants that prefer cool or filtered "
            "conditions. Species-specific needs override this general note."
        ),
        "safety_note": (
            "Do not eat any plant based on an image identification. Some ornamental "
            "plants are toxic to people or pets; confirm the species before handling."
        ),
        "care_confidence": "general group-level guidance; verify for exact species/cultivar"
    }
    FLOWER_DATABASE[_key(flower_name)] = record

def get_flower_information(flower_name):
    """Return a copy of the gardening record for a model class name."""
    key = _key(flower_name)
    if key not in FLOWER_DATABASE:
        return {
            "common_name": str(flower_name),
            "scientific_name": "Not verified",
            "description": "No matching Oxford Flowers 102 gardening record was found.",
            "care_confidence": "unavailable"
        }
    return deepcopy(FLOWER_DATABASE[key])

def get_all_flowers():
    """Return all 102 records in the original dataset order."""
    return [get_flower_information(name) for name in FLOWER_CLASSES]

def validate_database(class_names=None):
    """Check coverage against the exact class_names saved in the checkpoint."""
    expected = FLOWER_CLASSES if class_names is None else list(class_names)
    missing = [name for name in expected if _key(name) not in FLOWER_DATABASE]
    extra = [name for name in FLOWER_CLASSES if _key(name) not in {_key(x) for x in expected}]
    return {
        "expected_count": len(expected),
        "database_count": len(FLOWER_DATABASE),
        "missing": missing,
        "not_in_checkpoint": extra,
        "complete": len(missing) == 0
    }

if __name__ == "__main__":
    report = validate_database()
    print("Oxford Flowers 102 gardening database")
    print("Records:", report["database_count"])
    print("Complete:", report["complete"])
    for index, name in enumerate(FLOWER_CLASSES, start=1):
        item = get_flower_information(name)
        print(f"{index:03d}. {item['common_name']} | {item['scientific_name']} | {item['plant_group']}")
