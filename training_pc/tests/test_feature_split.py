import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/feature_extraction"))
from prepare_training_dataset import select_groups, add_train_copies


def rows(sizes):
    return [dict(pcm_sha256=str(group), source=f"L/{group}_{i}.wav")
            for group, count in enumerate(sizes) for i in range(count)]


class FeatureSplitTests(unittest.TestCase):
    def test_exact_target_without_splitting_duplicates(self):
        data = rows([3, 3, 2, 1, 1])
        train, evaluation = select_groups(data, 7, 123)
        self.assertEqual(len(train), 7)
        self.assertEqual(len(evaluation), 3)
        self.assertFalse({r["pcm_sha256"] for r in train} &
                         {r["pcm_sha256"] for r in evaluation})
        self.assertEqual((train, evaluation), select_groups(data, 7, 123))

    def test_copies_only_use_train_and_fill_exactly(self):
        data = rows([2, 1])
        train, evaluation = select_groups(data, 7, 123)
        filled = add_train_copies(train, 7, 123)
        self.assertEqual(evaluation, [])
        self.assertEqual(len(filled), 7)
        self.assertEqual(sum(copy for _, copy in filled), 4)
        self.assertTrue(all(r in train for r, _ in filled))

    def test_indivisible_group_uses_smaller_target_then_copies(self):
        train, evaluation = select_groups(rows([3, 3]), 4, 123)
        self.assertEqual(len(train), 3)
        self.assertEqual(len(evaluation), 3)
        self.assertEqual(len(add_train_copies(train, 4, 123)), 4)


if __name__ == "__main__":
    unittest.main()
