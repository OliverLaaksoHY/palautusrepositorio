from matchers import And, Or, All, PlaysIn, HasAtLeast, HasFewerThan


class QueryBuilder:
    def __init__(self, matchers=None):
        self._matchers = matchers if matchers is not None else ()

    def _with(self, matcher):
        return QueryBuilder(self._matchers + (matcher,))

    def plays_in(self, team):
        return self._with(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._with(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._with(HasFewerThan(value, attr))

    def one_of(self, *builders):
        return self._with(Or(*[builder.build() for builder in builders]))

    def build(self):
        if not self._matchers:
            return All()

        return And(*self._matchers)
