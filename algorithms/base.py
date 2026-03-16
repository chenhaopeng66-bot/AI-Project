from abc import ABC, abstractmethod
from typing import List, Tuple, Set


class SampleAlgorithm(ABC):
    """样本选择算法的抽象基类，定义统一接口"""

    def __init__(self, m: int, n: int, k: int, j: int, s: int):
        self.m = m  # 总样本数
        self.n = n  # 选中的中间样本数
        self.k = k  # 目标子集大小
        self.j = j  # 参考大小
        self.s = s  # 必需样本数
        self.selected_n_samples: List[int] = []  # 选中的n个样本

    @abstractmethod
    def validate_params(self) -> bool:
        """验证参数合法性"""
        pass

    def select_n_samples(self, manual_samples: List[int] = None) -> List[int]:
        """
        选择n个样本（通用逻辑）
        - 若传入 manual_samples：验证并保存手动输入的样本
        - 若未传入：调用子类的 _random_select() 实现随机选择
        """
        self.validate_params()
        
        if manual_samples:
            # 验证手动输入的样本（通用逻辑）
            if len(manual_samples) != self.n:
                raise ValueError(f"Please enter exactly {self.n} samples")
            for s in manual_samples:
                if s < 1 or s > self.m:
                    raise ValueError(f"All samples must be between 1 and {self.m}")
            if len(set(manual_samples)) != self.n:
                raise ValueError("Duplicate samples are not allowed")
            self.selected_n_samples = sorted(manual_samples)
        else:
            # 调用子类的随机选择逻辑
            self._random_select()
        
        return self.selected_n_samples

    @abstractmethod
    def _random_select(self) -> None:
        """子类实现：随机选择n个样本的特有逻辑"""
        pass

    @abstractmethod
    def generate_optimal_subsets(self) -> List[Tuple[int, ...]]:
        """生成最优k样本子集"""
        pass