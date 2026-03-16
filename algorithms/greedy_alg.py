import itertools
from typing import List, Tuple, Set
from .base import SampleAlgorithm


class GreedySampleAlgorithm(SampleAlgorithm):
    """基于贪心算法的最优样本子集生成器"""

    def validate_params(self) -> bool:
        """验证参数合法性"""
        # 基础范围验证
        if not (45 <= self.m <= 54):
            raise ValueError("m must be between 45 and 54")
        if not (7 <= self.n <= 25):
            raise ValueError("n must be between 7 and 25")
        if not (4 <= self.k <= 7):
            raise ValueError("k must be between 4 and 7")
        if not (3 <= self.j <= 7) or not (3 <= self.s <= 7):
            raise ValueError("j and s must be between 3 and 7")
        # j >= s 验证
        if self.j < self.s:
            raise ValueError("j must be greater than or equal to s")
        # j <= k 验证
        if self.j > self.k:
            raise ValueError("j must be less than or equal to k")
        # n >= k 验证（否则无法选k个样本）
        if self.n < self.k:
            raise ValueError("n must be greater than or equal to k")
        return True

    def _random_select(self) -> None:
        """贪心算法类不需要随机选择逻辑，留空或抛出异常均可"""
        raise NotImplementedError("GreedySampleAlgorithm does not support random selection. Use RandomSampleAlgorithm instead.")

    def generate_optimal_subsets(self) -> List[Tuple[int, ...]]:
        """贪心算法生成最优k样本子集"""
        if not self.selected_n_samples:
            raise ValueError("Please select n samples first (random or manual)")
        
        n_samples = self.selected_n_samples
        # 步骤1：生成所有j个样本的组合（需要被覆盖的目标组合）
        target_j_combinations = list(itertools.combinations(n_samples, self.j))
        # 步骤2：生成每个j组合中需要覆盖的s样本组合
        target_s_combinations = []
        for j_comb in target_j_combinations:
            s_combs = list(itertools.combinations(j_comb, self.s))
            target_s_combinations.extend(s_combs)
        target_s_combinations = list(set(target_s_combinations))  # 去重

        # 步骤3：生成所有可能的k样本组合
        all_k_combinations = list(itertools.combinations(n_samples, self.k))

        # 步骤4：贪心算法筛选最小k子集集合，覆盖所有目标s组合
        selected_k_subsets = []
        remaining_targets = set(target_s_combinations)

        while remaining_targets:
            # 选择覆盖最多剩余目标的k子集
            best_k = None
            best_coverage = 0
            for k_comb in all_k_combinations:
                # 计算当前k子集能覆盖的s组合
                k_s_combs = set(itertools.combinations(k_comb, self.s))
                coverage = len(k_s_combs & remaining_targets)
                if coverage > best_coverage:
                    best_coverage = coverage
                    best_k = k_comb
            # 添加最优k子集到结果
            selected_k_subsets.append(best_k)
            # 移除已覆盖的目标
            covered = set(itertools.combinations(best_k, self.s)) & remaining_targets
            remaining_targets -= covered

        return selected_k_subsets