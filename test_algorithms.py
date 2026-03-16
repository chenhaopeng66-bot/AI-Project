import unittest
from algorithms import RandomSampleAlgorithm, GreedySampleAlgorithm


class TestSampleAlgorithms(unittest.TestCase):
    """测试样本选择算法"""

    def setUp(self):
        # 初始化测试参数
        self.m = 45
        self.n = 8
        self.k = 6
        self.j = 5
        self.s = 4
        self.alg = RandomSampleAlgorithm(self.m, self.n, self.k, self.j, self.s)

    def test_param_validation(self):
        """测试参数验证"""
        # 合法参数
        self.assertEqual(self.alg.validate_params(), True)
        # 非法参数（m超出范围）
        self.alg.m = 55
        with self.assertRaises(ValueError):
            self.alg.validate_params()
        # 非法参数（j < s）
        self.alg.m = 45
        self.alg.j = 3
        self.alg.s = 4
        with self.assertRaises(ValueError):
            self.alg.validate_params()

    def test_random_select_n(self):
        """测试随机选择n样本"""
        samples = self.alg.select_n_samples()
        self.assertEqual(len(samples), self.n)
        self.assertEqual(len(set(samples)), self.n)  # 无重复
        self.assertTrue(all(1 <= s <= self.m for s in samples))  # 范围正确

    def test_manual_select_n(self):
        """测试手动选择n样本"""
        manual_samples = [1, 2, 3, 4, 5, 6, 7, 8]
        samples = self.alg.select_n_samples(manual_samples)
        self.assertEqual(samples, sorted(manual_samples))
        # 测试重复样本
        with self.assertRaises(ValueError):
            self.alg.select_n_samples([1, 1, 2, 3, 4, 5, 6, 7])

    def test_generate_optimal_subsets(self):
        """测试生成最优子集"""
        # 先选n样本
        self.alg.select_n_samples()
        # 生成子集
        subsets = self.alg.generate_optimal_subsets()
        self.assertTrue(len(subsets) >= 1)  # 至少生成1个子集
        self.assertTrue(all(len(subset) == self.k for subset in subsets))  # 每个子集大小为k


if __name__ == "__main__":
    # 运行测试并生成报告
    unittest.main(verbosity=2)

    # 批量测试示例：不同参数组合
    param_combinations = [
        (45, 8, 6, 5, 4),
        (50, 10, 7, 6, 3),
        (54, 25, 7, 7, 7)
    ]

    print("\n=== 批量测试结果 ===")
    for m, n, k, j, s in param_combinations:
        try:
            alg = GreedySampleAlgorithm(m, n, k, j, s)
            alg.select_n_samples()
            subsets = alg.generate_optimal_subsets()
            print(f"Params: m={m},n={n},k={k},j={j},s={s} | Subsets count: {len(subsets)}")
        except Exception as e:
            print(f"Params: m={m},n={n},k={k},j={j},s={s} | Error: {e}")