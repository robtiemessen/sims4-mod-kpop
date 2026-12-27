"""Creates the Sims and gives them the hair and skin tone listed for each star."""
import services
from sims.outfits.outfit_enums import BodyType
from sims.sim_info_types import Age, Gender, Species
from sims.sim_spawner import SimCreator, SimSpawner

from kpop_stars.log import guarded

HOUSEHOLD_SIZE = 8
COVERS = (BodyType.HAT, BodyType.FACIAL_HAIR)


def exists(star):
    return services.sim_info_manager().get_sim_info_by_name(star['name'], star['last']) is not None


def households_for(stars):
    """Split into households of at most eight. Teens cannot live alone, so each needs an adult."""
    adults = [s for s in stars if not s['teen']]
    teens = [s for s in stars if s['teen']]
    count = -(-len(stars) // HOUSEHOLD_SIZE)
    if len(adults) < count or not count:
        return []
    homes = [[] for _ in range(count)]
    for i, star in enumerate(adults + teens):
        homes[i % count].append(star)
    return homes


@guarded
def dress(sim_info, star):
    """Put the star's hair on every outfit. The lists in an outfit run in parallel, so edit them together."""
    message = sim_info.save_outfits()
    for outfit in message.outfits:
        parts, types = outfit.parts.ids, outfit.body_types_list.body_types
        parallel = [parts, types, outfit.part_shifts.color_shift, outfit.object_ids.object_id, outfit.layer_ids.layer_id]
        parallel = [p for p in parallel if len(p) == len(types)]
        for i in reversed(range(len(types))):
            if types[i] == BodyType.HAIR:
                parts[i] = star['hair']
            elif types[i] in COVERS:
                for p in parallel:
                    del p[i]
    sim_info.load_outfits(message)
    sim_info.resend_outfits()


@guarded
def tone(sim_info, star):
    sim_info.skin_tone = star['skin']


def create_household(name, stars):
    creators = [SimCreator(
        gender=Gender.FEMALE if star['female'] else Gender.MALE,
        age=Age.TEEN if star['teen'] else Age.YOUNGADULT,
        species=Species.HUMAN, first_name=star['name'], last_name=star['last']) for star in stars]
    sim_infos, household = SimSpawner.create_sim_infos(creators, creation_source='KpopStars')
    household.name = name
    for sim_info, star in zip(sim_infos, stars):
        tone(sim_info, star)
        dress(sim_info, star)
    # counts as one of the player's households, so the game does not clear it away
    household.set_played_household(True)
    return household


def create(name, stars):
    """Returns (new stars, number of households). Stars already in this save are skipped."""
    new = [s for s in stars if not exists(s)]
    homes = households_for(new)
    for number, members in enumerate(homes, 1):
        create_household(name if len(homes) == 1 else '{} {}'.format(name, number), members)
    return (new if homes else []), len(homes)
