import re

from query_builder import QueryBuilder

_TOKEN = re.compile(r"\s*(>=|<|=|[A-Za-z_]+|\d+)")


def _tokenize(query):
    tokens = []
    position = 0

    for match in _TOKEN.finditer(query):
        gap = query[position:match.start()]
        if gap.strip():
            raise ValueError(f"invalid character in query: {gap.strip()!r}")

        tokens.append(match.group(1))
        position = match.end()

    tail = query[position:]
    if tail.strip():
        raise ValueError(f"invalid character in query: {tail.strip()!r}")

    if not tokens:
        raise ValueError("empty query")

    return tokens


def _split(tokens, separator):
    groups = [[]]

    for token in tokens:
        if token == separator:
            if not groups[-1]:
                raise ValueError(f"missing condition before {separator!r}")
            groups.append([])
        else:
            groups[-1].append(token)

    if not groups[-1]:
        raise ValueError(f"missing condition after {separator!r}")

    return groups


def _to_number(token):
    try:
        return int(token)
    except ValueError:
        raise ValueError(f"expected an integer, got {token!r}") from None


def _parse_condition(tokens, builder):
    if len(tokens) != 3:
        raise ValueError(f"invalid condition: {' '.join(tokens)!r}")

    attribute, operator, value = tokens

    if attribute == "team" and operator == "=":
        return builder.plays_in(value)

    if operator == ">=":
        return builder.has_at_least(_to_number(value), attribute)

    if operator == "<":
        return builder.has_fewer_than(_to_number(value), attribute)

    raise ValueError(f"unsupported condition: {' '.join(tokens)!r}")


def parse(query):
    tokens = _tokenize(query)
    builders = []

    for or_group in _split(tokens, "or"):
        builder = QueryBuilder()

        for and_group in _split(or_group, "and"):
            builder = _parse_condition(and_group, builder)

        builders.append(builder)

    if len(builders) == 1:
        return builders[0].build()

    return QueryBuilder().one_of(*builders).build()
