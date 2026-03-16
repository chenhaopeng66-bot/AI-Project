import random
import itertools
from typing import List, Tuple, Set, Dict
from .base import SampleAlgorithm

# 遗传算法参数（可根据需求调整）
POPULATION_SIZE = 50    # 种群大小
GENERATIONS = 100       # 迭代代数
MUTATION_RATE = 0.1     # 变异率
CROSSOVER_RATE = 0.7    # 交叉率
ELITISM_RATE = 0.1      # 精英保留率

class GeneticSampleAlgorithm(SampleAlgorithm):
    """基于遗传算法的最优样本子集生成器"""
    
    def validate_params(self) -> bool:
        """复用贪心算法的参数验证逻辑"""
        from .greedy_alg import GreedySampleAlgorithm
        return GreedySampleAlgorithm(self.m, self.n, self.k, self.j, self.s).validate_params()

    def _random_select(self) -> None:
        """实现基类抽象方法：随机选择n个样本"""
        all_samples = list(range(1, self.m + 1))
        self.selected_n_samples = random.sample(all_samples, self.n)
        self.selected_n_samples.sort()

    def _calculate_fitness(self, individual: List[int], target_s_combs: Set[Tuple[int, ...]]) -> float:
        """
        计算个体适应度：覆盖的目标s组合数 / 总目标s组合数
        - individual: 一个k样本子集（遗传算法中的个体）
        - target_s_combs: 所有需要覆盖的s样本组合
        """
        # 生成当前个体的所有s样本组合
        individual_s_combs = set(itertools.combinations(individual, self.s))
        # 计算覆盖的目标数
        covered = len(individual_s_combs & target_s_combs)
        # 适应度 = 覆盖数 / 总数（越大越好）
        return covered / len(target_s_combs) if target_s_combs else 0.0

    def _initialize_population(self, all_k_combs: List[Tuple[int, ...]]) -> List[List[int]]:
        """初始化种群：从所有k组合中随机选择POPULATION_SIZE个作为初始个体"""
        population = []
        for _ in range(POPULATION_SIZE):
            # 随机选一个k组合作为个体（转列表方便操作）
            individual = list(random.choice(all_k_combs))
            population.append(individual)
        return population

    def _select_parent(self, population: List[List[int]], fitness_scores: List[float]) -> List[int]:
        """轮盘赌选择父代"""
        total_fitness = sum(fitness_scores)
        if total_fitness == 0:
            return random.choice(population)
        # 计算选择概率
        probabilities = [score / total_fitness for score in fitness_scores]
        # 随机选择
        rand = random.random()
        cumulative = 0.0
        for i, prob in enumerate(probabilities):
            cumulative += prob
            if cumulative >= rand:
                return population[i]
        return population[-1]

    def _crossover(self, parent1: List[int], parent2: List[int]) -> Tuple[List[int], List[int]]:
        """单点交叉：生成两个子代"""
        if random.random() > CROSSOVER_RATE:
            return parent1.copy(), parent2.copy()
        # 随机选择交叉点（保证子集无重复）
        cross_point = random.randint(1, self.k - 1)
        # 交叉并去重
        child1 = parent1[:cross_point] + [x for x in parent2[cross_point:] if x not in parent1[:cross_point]]
        child2 = parent2[:cross_point] + [x for x in parent1[cross_point:] if x not in parent2[:cross_point]]
        # 补充缺失元素（保证长度为k）
        all_samples = set(self.selected_n_samples)
        child1 += [x for x in all_samples if x not in child1][:self.k - len(child1)]
        child2 += [x for x in all_samples if x not in child2][:self.k - len(child2)]
        return child1[:self.k], child2[:self.k]

    def _mutate(self, individual: List[int]) -> List[int]:
        """变异：随机替换一个元素为未选中的样本"""
        if random.random() > MUTATION_RATE:
            return individual.copy()
        # 随机选一个位置变异
        mutate_pos = random.randint(0, self.k - 1)
        # 可选的替换样本（不在当前个体中）
        available_samples = [x for x in self.selected_n_samples if x not in individual]
        if available_samples:
            individual[mutate_pos] = random.choice(available_samples)
        return individual

    def generate_optimal_subsets(self) -> List[Tuple[int, ...]]:
        """
        遗传算法核心逻辑：生成覆盖所有目标s组合的最小k子集集合
        步骤：
        1. 生成目标s组合（需要覆盖的所有s样本组合）
        2. 遗传算法迭代优化，找到覆盖最多目标的k子集
        3. 贪心选择最优子集，直到所有目标被覆盖
        """
        if not self.selected_n_samples:
            raise ValueError("Please select n samples first (random or manual)")
        
        n_samples = self.selected_n_samples
        # 步骤1：生成所有需要覆盖的目标s组合
        target_j_combs = list(itertools.combinations(n_samples, self.j))
        target_s_combs = set()
        for j_comb in target_j_combs:
            target_s_combs.update(itertools.combinations(j_comb, self.s))
        if not target_s_combs:
            return []
        
        # 步骤2：生成所有可能的k样本组合（遗传算法的搜索空间）
        all_k_combs = list(itertools.combinations(n_samples, self.k))
        if not all_k_combs:
            return []
        
        # 步骤3：贪心+遗传算法筛选最优子集集合
        selected_subsets = []
        remaining_targets = target_s_combs.copy()
        
        while remaining_targets:
            # 初始化种群
            population = self._initialize_population(all_k_combs)
            best_individual = None
            best_fitness = 0.0
            
            # 遗传算法迭代
            for _ in range(GENERATIONS):
                # 计算适应度
                fitness_scores = [
                    self._calculate_fitness(ind, remaining_targets)
                    for ind in population
                ]
                
                # 保留精英个体
                elite_size = int(ELITISM_RATE * POPULATION_SIZE)
                elite_indices = sorted(
                    range(len(fitness_scores)),
                    key=lambda i: fitness_scores[i],
                    reverse=True
                )[:elite_size]
                elites = [population[i] for i in elite_indices]
                
                # 生成新种群
                new_population = elites.copy()
                while len(new_population) < POPULATION_SIZE:
                    # 选择父代
                    parent1 = self._select_parent(population, fitness_scores)
                    parent2 = self._select_parent(population, fitness_scores)
                    # 交叉
                    child1, child2 = self._crossover(parent1, parent2)
                    # 变异
                    child1 = self._mutate(child1)
                    child2 = self._mutate(child2)
                    # 添加到新种群
                    new_population.append(child1)
                    if len(new_population) < POPULATION_SIZE:
                        new_population.append(child2)
                
                # 更新种群
                population = new_population[:POPULATION_SIZE]
                
                # 记录当前最优个体
                current_fitness = [self._calculate_fitness(ind, remaining_targets) for ind in population]
                current_best_idx = current_fitness.index(max(current_fitness))
                current_best = population[current_best_idx]
                current_best_fit = current_fitness[current_best_idx]
                
                if current_best_fit > best_fitness:
                    best_fitness = current_best_fit
                    best_individual = current_best.copy()
            
            # 步骤4：将最优个体加入结果，并移除已覆盖的目标
            if best_individual:
                best_subset = tuple(sorted(best_individual))
                selected_subsets.append(best_subset)
                # 计算已覆盖的目标
                covered = set(itertools.combinations(best_subset, self.s)) & remaining_targets
                remaining_targets -= covered
        
        return selected_subsets