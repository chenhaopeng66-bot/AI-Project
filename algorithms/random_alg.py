import random
from typing import List
from .base import SampleAlgorithm


class RandomSampleAlgorithm(SampleAlgorithm):
    """随机选择n个样本的算法实现"""

    def validate_params(self) -> bool:
        """复用贪心算法的参数验证"""
        from .greedy_alg import GreedySampleAlgorithm
        return GreedySampleAlgorithm(self.m, self.n, self.k, self.j, self.s).validate_params()

    def _random_select(self) -> None:
        """实现基类的抽象方法：随机选择n个样本"""
        all_samples = list(range(1, self.m + 1))
        self.selected_n_samples = random.sample(all_samples, self.n)
        self.selected_n_samples.sort()

    def generate_optimal_subsets(self) -> List[tuple]:
        """复用贪心算法的子集生成逻辑"""
        from .greedy_alg import GreedySampleAlgorithm
        greedy_alg = GreedySampleAlgorithm(self.m, self.n, self.k, self.j, self.s)
        greedy_alg.selected_n_samples = self.selected_n_samples
        return greedy_alg.generate_optimal_subsets()