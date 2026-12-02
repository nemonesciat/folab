"""The hives' light made to show at night (the user, 1 Dec 2026: "we wanted the green bits to really glow from under the
paper when it's dark out. as of yet it still is rather invisible"). hiveset's glow pictures (crack, dark, comb) and the
crack's glow strength (`hiveset.CRACK_GLOW`) were made brighter; this writes the hive's files again among the mod's own.
Only the files whose bytes change are written (`changed`): the models differ only in the crack's glow strength, the
pictures in their glow. No record changes, so no Undo: a rebuild and install puts them in the game.

    changed(gd, pr)    {path: (old size, new size)} of the hive's files that differ from the mod's
    put(gd, pr)        writes them; the list
"""


def _ours(pr):
    import hiveset
    import library
    files, _info = hiveset.all_files(progress=None)
    return library.assets_dir(pr), files


def changed(gd, pr, made=None):
    import os
    root, files = made or _ours(pr)
    out = {}
    for rel, data in files.items():
        p = os.path.join(root, rel)
        old = open(p, 'rb').read() if os.path.isfile(p) else None
        if old != data:
            out[rel] = (None if old is None else len(old), len(data))
    return out


def put(gd, pr):
    import library
    root, files = made = _ours(pr)
    diff = changed(gd, pr, made)
    for rel in diff:
        library._put(root, rel, files[rel])
    return sorted(diff)
