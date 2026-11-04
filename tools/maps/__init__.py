"""The previous release is preserved separately; only the new pilot is active."""
from .crystal_run import course
MAP_IDS = ('CrystalRun',)

def courses():
    return [course()]
