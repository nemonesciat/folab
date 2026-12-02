"""The Pink Pearl's bar restocked with the island's own food and plain drinks (pearllife.BAR_STOCK), for a mod that already
has the Pearl's people: their first version copied a Mojave barkeep's stock (Sunset Sarsaparilla, iguana, gecko, mantis,
cactus fruit...; the user, 26 Nov 2026: "no Mojave stuff"). One Undo; nothing spoken changes, so nothing to voice."""
import pearllife

LABEL = "The Pink Pearl's bar: island stock"


def plan(gd, pr):
    return {'rows': [{'stock': [e for e, _t, _n in pearllife.BAR_STOCK]}], 'skipped': []}


def ops(gd, pr, P=None):
    return pearllife.restock(gd, pr)
