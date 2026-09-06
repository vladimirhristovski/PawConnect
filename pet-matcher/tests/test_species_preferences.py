import unittest

from app.fallback_extractor import extract_traits_fallback, merge_species_preferences
from app.llm_extractor import _clean_enum, _clean_species_list, _coerce_bool, _coerce_int
from app.knowledge_base import PETS
from app.scorer import rank_pets, select_candidates


class FallbackSpeciesExtraction(unittest.TestCase):
    def test_no_dogs_is_an_exclusion(self):
        traits = extract_traits_fallback("I live in a flat and I don't want a dog")
        self.assertEqual(traits["excluded_species"], ["DOG"])
        self.assertIsNone(traits["preferred_species"])

    def test_exclusion_phrasings(self):
        for prompt in ["no dogs please", "anything but a dog", "I'm allergic to dogs", "not a cat person"]:
            traits = extract_traits_fallback(prompt)
            self.assertTrue(traits["excluded_species"], prompt)

    def test_looking_for_a_cat_is_a_preference(self):
        traits = extract_traits_fallback("I'm looking for a cat, ideally a quiet one")
        self.assertEqual(traits["preferred_species"], ["CAT"])
        self.assertIsNone(traits["excluded_species"])

    def test_want_a_dog_but_not_a_puppy_keeps_the_preference(self):
        traits = extract_traits_fallback("I want a dog but definitely not a puppy")
        self.assertEqual(traits["preferred_species"], ["DOG"])
        self.assertIsNone(traits["excluded_species"])

    def test_owning_a_dog_is_not_an_exclusion(self):
        traits = extract_traits_fallback("I already have a dog and want a companion for him")
        self.assertIsNone(traits["excluded_species"])
        self.assertTrue(traits["other_pets"])

    def test_dont_want_a_dog_does_not_set_other_pets(self):
        traits = extract_traits_fallback("small apartment, no yard, I don't want a dog")
        self.assertIsNone(traits["other_pets"])


class LlmNormalisation(unittest.TestCase):
    def test_clean_species_list_accepts_list(self):
        self.assertEqual(_clean_species_list(["dog", " CAT "]), ["DOG", "CAT"])

    def test_clean_species_list_accepts_string(self):
        self.assertEqual(_clean_species_list("DOG, CAT"), ["DOG", "CAT"])

    def test_clean_species_list_drops_unknown(self):
        self.assertIsNone(_clean_species_list(["banana"]))
        self.assertIsNone(_clean_species_list(None))

    def test_clean_species_list_dedupes(self):
        self.assertEqual(_clean_species_list(["DOG", "dog"]), ["DOG"])

    def test_coerce_bool(self):
        self.assertIs(_coerce_bool("false"), False)
        self.assertIs(_coerce_bool("true"), True)
        self.assertIs(_coerce_bool(True), True)
        self.assertIsNone(_coerce_bool("maybe"))
        self.assertIsNone(_coerce_bool(None))

    def test_coerce_int(self):
        self.assertEqual(_coerce_int("34"), 34)
        self.assertEqual(_coerce_int("I'm 34"), 34)
        self.assertEqual(_coerce_int(29), 29)
        self.assertIsNone(_coerce_int("older"))
        self.assertIsNone(_coerce_int(True))

    def test_clean_enum(self):
        dwelling = {"apartment", "house"}
        self.assertEqual(_clean_enum("apartment", dwelling), "apartment")
        self.assertEqual(_clean_enum("Flat", dwelling), "apartment")
        self.assertEqual(_clean_enum("townhouse", dwelling), "house")
        self.assertIsNone(_clean_enum("mansion", dwelling))
        self.assertIsNone(_clean_enum(None, dwelling))
        self.assertIsNone(_clean_enum(3, dwelling))


class SpeciesReconciliation(unittest.TestCase):
    def test_regex_exclusion_survives_a_wrong_llm_guess(self):
        llm = {"excluded_species": ["DOG"], "preferred_species": None}
        regex = {"excluded_species": ["CAT"], "preferred_species": None}
        merged = merge_species_preferences(llm, regex)
        self.assertIn("CAT", merged["excluded_species"])

    def test_explicit_regex_preference_overrides_an_llm_exclusion(self):
        llm = {"excluded_species": ["DOG"], "preferred_species": None}
        regex = {"excluded_species": None, "preferred_species": ["DOG"]}
        merged = merge_species_preferences(llm, regex)
        self.assertIsNone(merged["excluded_species"])
        self.assertEqual(merged["preferred_species"], ["DOG"])

    def test_no_signals_stays_none(self):
        merged = merge_species_preferences(
            {"excluded_species": None, "preferred_species": None},
            {"excluded_species": None, "preferred_species": None},
        )
        self.assertIsNone(merged["excluded_species"])
        self.assertIsNone(merged["preferred_species"])

    def test_species_never_both_preferred_and_excluded(self):
        merged = merge_species_preferences(
            {"excluded_species": ["CAT"], "preferred_species": ["CAT"]},
            {"excluded_species": None, "preferred_species": None},
        )
        self.assertNotIn("CAT", merged["preferred_species"] or [])


class CandidateSelection(unittest.TestCase):
    def test_no_preferences_keeps_every_pet(self):
        self.assertEqual(len(select_candidates({})), len(PETS))

    def test_excluded_species_are_removed(self):
        candidates = select_candidates({"excluded_species": ["DOG"]})
        self.assertTrue(candidates)
        self.assertTrue(all(pet["species_code"] != "DOG" for pet in candidates))

    def test_preferred_species_narrows_the_field(self):
        candidates = select_candidates({"preferred_species": ["CAT"]})
        self.assertTrue(candidates)
        self.assertTrue(all(pet["species_code"] == "CAT" for pet in candidates))

    def test_excluding_everything_still_returns_something(self):
        every = ["DOG", "CAT", "RABBIT", "BIRD", "REPTILE", "SMALL_MAMMAL"]
        self.assertTrue(select_candidates({"excluded_species": every}))

    def test_contradictory_preference_and_exclusion_excludes(self):
        candidates = select_candidates({"preferred_species": ["DOG"], "excluded_species": ["DOG"]})
        self.assertTrue(all(pet["species_code"] != "DOG" for pet in candidates))


class Ranking(unittest.TestCase):
    def test_excluded_species_never_wins(self):
        ranked = rank_pets({"excluded_species": ["DOG"]})
        self.assertTrue(ranked)
        self.assertTrue(all(match["species_code"] != "DOG" for match in ranked))

    def test_empty_traits_still_ranks(self):
        self.assertEqual(len(rank_pets({})), len(PETS))


if __name__ == "__main__":
    unittest.main()
