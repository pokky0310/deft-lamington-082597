"""WORLD159 batch patch shortcuts; compatible with world159-one-action.yml.

A future world159-next.py needs only:
    BASE_RUN = 47848148371  # use latest verified snapshot; never blindly reuse old ID
    LABEL = "WORLD159 public: describe the current change"
    QA = "visual"  # visual / movement / syntax (nonvisual only)
    from world159_batch import patch_many, qa_page, write_qa
    patch_many([(old1,new1),(old2,new2)])
    qa_page(anchor, hook_source)
    write_qa("import {withGame} from './world159-qa-shortcuts.mjs'; ...")

The actual game is not edited until every requested anchor is verified.
The QA hook is injected into a temporary copy only, never the public HTML.
"""
from pathlib import Path
import os
import tempfile

GAME = Path("_site/world159-preview.html")
QA_PAGE = Path("_site/world159-qa.html")

def _checked_replace(source, replacements):
    for index, (old, new) in enumerate(replacements, 1):
        if not isinstance(old, str) or not isinstance(new, str) or not old or old == new:
            raise ValueError(f"Invalid or unchanged replacement #{index}")
        count = source.count(old)
        if count != 1:
            raise ValueError(f"Replacement #{index} must match exactly once; got {count}: {old[:100]!r}")
        source = source.replace(old, new, 1)
    return source

def _atomic_write(dest, value):
    dest = Path(dest)
    with tempfile.NamedTemporaryFile(mode="wb", dir=dest.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(value.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)

def patch_many(replacements):
    """One full HTML read/write for a batch. Anchors checked sequentially in memory."""
    pairs = list(replacements)
    if not pairs:
        raise ValueError("No replacements")
    original = GAME.read_bytes().decode("utf-8")
    result = _checked_replace(original, pairs)
    if result == original:
        raise ValueError("Patch did not change the game")
    _atomic_write(GAME, result)
    print(f"WORLD159: applied {len(pairs)} verified replacements")

def qa_page(anchor, hook_source):
    """Insert a diagnostic hook before an exact anchor into the temporary QA page."""
    if not hook_source.strip():
        raise ValueError("Empty QA hook")
    public = GAME.read_bytes().decode("utf-8")
    qa = _checked_replace(public, [(anchor, hook_source + "\n" + anchor)])
    _atomic_write(QA_PAGE, qa)
    return QA_PAGE

def write_qa(source):
    """Write the short feature-specific browser test using the shared QA launcher."""
    if not source.strip():
        raise ValueError("Empty browser test")
    _atomic_write(Path("qa.mjs"), source)
