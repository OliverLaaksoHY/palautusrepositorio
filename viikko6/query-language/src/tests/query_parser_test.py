import unittest

from player import Player
from query_parser import parse


class TestQueryParser(unittest.TestCase):
    def test_team_condition(self):
        matcher = parse("team = NYR")

        self.assertTrue(matcher.test(Player("Ranger", "NYR", 0, 0)))
        self.assertFalse(matcher.test(Player("Flyer", "PHI", 0, 0)))

    def test_has_at_least_includes_boundary(self):
        matcher = parse("goals >= 10")

        self.assertTrue(matcher.test(Player("Ten", "NYR", 10, 0)))
        self.assertTrue(matcher.test(Player("Eleven", "NYR", 11, 0)))
        self.assertFalse(matcher.test(Player("Nine", "NYR", 9, 0)))

    def test_has_fewer_than_excludes_boundary(self):
        matcher = parse("goals < 20")

        self.assertTrue(matcher.test(Player("Nineteen", "NYR", 19, 0)))
        self.assertFalse(matcher.test(Player("Twenty", "NYR", 20, 0)))
        self.assertFalse(matcher.test(Player("TwentyOne", "NYR", 21, 0)))

    def test_computed_attribute_points(self):
        matcher = parse("points >= 50")

        self.assertTrue(matcher.test(Player("Scorer", "EDM", 25, 25)))
        self.assertFalse(matcher.test(Player("Almost", "EDM", 25, 24)))

    def test_and_requires_every_condition(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertTrue(matcher.test(Player("Match", "NYR", 15, 0)))
        self.assertFalse(matcher.test(Player("WrongTeam", "PHI", 15, 0)))
        self.assertFalse(matcher.test(Player("TooFewGoals", "NYR", 9, 0)))
        self.assertFalse(matcher.test(Player("TooManyGoals", "NYR", 20, 0)))

    def test_task_five_query(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")
        players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("TooFew", "NYR", 9, 30),
            Player("TooMany", "NYR", 20, 30),
            Player("OtherTeam", "PHI", 15, 30),
        ]

        names = [player.name for player in players if matcher.test(player)]

        self.assertEqual(
            ["Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox"], names
        )

    def test_or_matches_either_branch(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertTrue(matcher.test(Player("Philly", "PHI", 5, 10)))
        self.assertTrue(matcher.test(Player("Edmonton", "EDM", 25, 25)))
        self.assertFalse(matcher.test(Player("PhillyTooManyGoals", "PHI", 10, 10)))
        self.assertFalse(matcher.test(Player("PhillyFewAssists", "PHI", 5, 9)))
        self.assertFalse(matcher.test(Player("EdmontonJustUnder", "EDM", 25, 24)))

    def test_and_binds_tighter_than_or(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        # Matches the PHI branch but has fewer than 50 points. If "or" bound
        # tighter (or with equal precedence, left to right), this would fail.
        self.assertTrue(matcher.test(Player("PhillyLowPoints", "PHI", 5, 10)))

    def test_invalid_queries_raise_value_error(self):
        invalid_queries = [
            "",
            "   ",
            "team",
            "team =",
            "team = NYR and",
            "and team = NYR",
            "team = NYR or or team = EDM",
            "goals >> 10",
            "goals >= ten",
            "goals = 10",
            "team != NYR",
            "team = NYR goals >= 10",
        ]

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()
