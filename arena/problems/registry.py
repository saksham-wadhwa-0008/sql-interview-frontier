"""Central catalog and registry for all arena problems."""
from typing import List, Dict, Optional
from arena.problems.model import Problem
from arena.problems.track1_hyperlocal import PROBLEMS as TRACK1_PROBLEMS
from arena.problems.track2_healthcare import PROBLEMS as TRACK2_PROBLEMS
from arena.problems.track3_core_patterns import PROBLEMS as TRACK3_PROBLEMS
from arena.problems.track4_dimensional import PROBLEMS as TRACK4_PROBLEMS
from arena.problems.track5_etl_governance import PROBLEMS as TRACK5_PROBLEMS
from arena.problems.track6_bain import PROBLEMS as TRACK6_PROBLEMS

ALL_PROBLEMS: List[Problem] = (
    TRACK1_PROBLEMS +
    TRACK2_PROBLEMS +
    TRACK3_PROBLEMS +
    TRACK4_PROBLEMS +
    TRACK5_PROBLEMS +
    TRACK6_PROBLEMS
)

_PROBLEMS_BY_ID: Dict[str, Problem] = {p.id: p for p in ALL_PROBLEMS}

def get_all_problems() -> List[Problem]:
    return ALL_PROBLEMS

def get_problem_by_id(problem_id: str) -> Optional[Problem]:
    return _PROBLEMS_BY_ID.get(problem_id.upper())

def get_problems_by_track(track_name: str) -> List[Problem]:
    return [p for p in ALL_PROBLEMS if track_name.lower() in p.track.lower()]
