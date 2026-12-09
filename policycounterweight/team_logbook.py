"""Collection of independent historical teams."""
from dataclasses import dataclass
from .team_record import Team


@dataclass(frozen=True)
class TeamLogbook:
    teams: tuple[Team, ...]

    def __post_init__(self):
        teams = tuple(self.teams)
        if not teams:
            raise ValueError('team log requires at least one team')
        if len({team.key for team in teams}) != len(teams):
            raise ValueError('team keys must be unique')
        member_keys = [member.key for team in teams for member in team.members]
        if len(set(member_keys)) != len(member_keys):
            raise ValueError('member keys must be unique across teams')
        object.__setattr__(self, 'teams', teams)

    @property
    def member_count(self):
        return sum(team.size for team in self.teams)

    def members(self):
        return tuple((team, member) for team in self.teams for member in team.members)
