"""Geometry-independent Crystal Run palette and lighting reference."""
from copy import deepcopy
RELEASE_VERSION='0.11.0-rush'
THEMES={'crystal':dict(base=(37,57,73),rock=(57,75,90),surface=(217,231,229),
    side=(177,201,182),landing=(167,215,186),accent=(89,231,219),pulse=(157,124,231),
    moving=(76,188,230),danger=(255,95,110),material='concrete',clock=14.5,
    ambient=(132,150,164),outdoor=(168,185,194),fog=(186,220,232))}
def palette(key):return deepcopy(THEMES[key])
def register_config(courses):
    # Server owns tuning and persistent record versions. Building must not rewrite it.
    from pathlib import Path
    text=(Path(__file__).resolve().parents[1]/'src/shared/Config.luau').read_text(encoding='utf-8')
    assert len(courses)==1 and courses[0]['id']=='CrystalRun'
    assert 'CrystalRun' in text,'Config has not been migrated to CrystalRun'
