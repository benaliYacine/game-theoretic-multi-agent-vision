"""
Equilibrium Analysis for Camera Coordination Game

Provides tools for game-theoretic analysis:
- Dominated strategy identification
- Best response computation
- Pure Nash equilibria detection
- Mixed Nash equilibria computation (using linear programming)
- Pareto efficiency analysis
"""

import numpy as np
from typing import List, Tuple, Optional, Set
from scipy.optimize import linprog

from .presets import STRATEGY_NAMES, NUM_STRATEGIES, PresetType


def find_dominated_strategies(payoff_matrix: np.ndarray, 
                              strict: bool = True) -> List[int]:
    """
    Find dominated strategies for a player.
    
    A strategy i is dominated by strategy j if:
    - Strict: payoff(j, k) > payoff(i, k) for all opponent strategies k
    - Weak: payoff(j, k) >= payoff(i, k) for all k, with strict > for at least one
    
    Args:
        payoff_matrix: n x m payoff matrix (rows = this player's strategies)
        strict: Whether to use strict domination
    
    Returns:
        List of dominated strategy indices
    """
    n_strategies = payoff_matrix.shape[0]
    dominated = []
    
    for i in range(n_strategies):
        for j in range(n_strategies):
            if i == j:
                continue
            
            if strict:
                # j strictly dominates i if j is better for ALL opponent choices
                if np.all(payoff_matrix[j, :] > payoff_matrix[i, :]):
                    dominated.append(i)
                    break
            else:
                # Weak domination: >= everywhere, > somewhere
                if (np.all(payoff_matrix[j, :] >= payoff_matrix[i, :]) and
                    np.any(payoff_matrix[j, :] > payoff_matrix[i, :])):
                    dominated.append(i)
                    break
    
    return dominated


def find_best_response(payoff_matrix: np.ndarray, 
                       opponent_strategy_idx: int) -> List[int]:
    """
    Find the best response strategy(ies) given opponent's pure strategy.
    
    Args:
        payoff_matrix: n x m payoff matrix
        opponent_strategy_idx: Index of opponent's chosen strategy (column)
    
    Returns:
        List of best response strategy indices (may have ties)
    """
    payoffs = payoff_matrix[:, opponent_strategy_idx]
    max_payoff = np.max(payoffs)
    return list(np.where(payoffs == max_payoff)[0])


def find_best_response_to_mixed(payoff_matrix: np.ndarray,
                                opponent_mixed: np.ndarray) -> List[int]:
    """
    Find best response to opponent's mixed strategy.
    
    Args:
        payoff_matrix: n x m payoff matrix
        opponent_mixed: Probability distribution over opponent strategies
    
    Returns:
        List of best response strategy indices
    """
    expected_payoffs = payoff_matrix @ opponent_mixed
    max_payoff = np.max(expected_payoffs)
    return list(np.where(np.isclose(expected_payoffs, max_payoff))[0])


def find_pure_nash_equilibria(payoff_matrix_p1: np.ndarray,
                              payoff_matrix_p2: np.ndarray) -> List[Tuple[int, int]]:
    """
    Find all pure strategy Nash equilibria.
    
    A pair (i, j) is a Nash equilibrium if:
    - i is a best response to j for player 1
    - j is a best response to i for player 2
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix (row player)
        payoff_matrix_p2: Player 2's payoff matrix (column player)
    
    Returns:
        List of (p1_strategy_idx, p2_strategy_idx) Nash equilibrium pairs
    """
    n, m = payoff_matrix_p1.shape
    nash_equilibria = []
    
    for i in range(n):
        for j in range(m):
            # Check if i is best response to j for player 1
            p1_best_responses = find_best_response(payoff_matrix_p1, j)
            
            # Check if j is best response to i for player 2
            # P2's matrix: rows are P2's strategies, columns are P1's strategies
            # So we need P2's payoffs when P1 plays i
            p2_payoffs_given_i = payoff_matrix_p2[:, i]
            max_p2_payoff = np.max(p2_payoffs_given_i)
            p2_best_responses = list(np.where(p2_payoffs_given_i == max_p2_payoff)[0])
            
            if i in p1_best_responses and j in p2_best_responses:
                nash_equilibria.append((i, j))
    
    return nash_equilibria


def find_mixed_nash_equilibrium(payoff_matrix_p1: np.ndarray,
                                payoff_matrix_p2: np.ndarray,
                                support_p1: Optional[List[int]] = None,
                                support_p2: Optional[List[int]] = None) -> Optional[Tuple[np.ndarray, np.ndarray]]:
    """
    Find a mixed strategy Nash equilibrium using support enumeration.
    
    For 2-player games, we find probabilities such that each player is
    indifferent among their support strategies.
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix
        payoff_matrix_p2: Player 2's payoff matrix
        support_p1: Optional - restrict P1's support to these strategies
        support_p2: Optional - restrict P2's support to these strategies
    
    Returns:
        Tuple of (p1_mixed_strategy, p2_mixed_strategy) or None if not found
    """
    n, m = payoff_matrix_p1.shape
    
    # If no support specified, try full support first
    if support_p1 is None:
        support_p1 = list(range(n))
    if support_p2 is None:
        support_p2 = list(range(m))
    
    k1 = len(support_p1)  # Size of P1's support
    k2 = len(support_p2)  # Size of P2's support
    
    if k1 == 0 or k2 == 0:
        return None
    
    try:
        # For P2's mixed strategy (makes P1 indifferent):
        # P1's expected payoff for each pure strategy in support must be equal
        # A_reduced @ q = v * ones, where q is P2's mixed strategy
        
        A1 = payoff_matrix_p1[np.ix_(support_p1, support_p2)]
        
        # Set up system: make all expected payoffs equal
        # (A1[0] - A1[i]) @ q = 0 for i > 0
        # sum(q) = 1
        if k2 > 1:
            eq_constraints = np.vstack([
                A1[0] - A1[i] for i in range(1, k1)
            ] + [np.ones(k2)])
            eq_rhs = np.zeros(k1)
            eq_rhs[-1] = 1.0
            
            # Solve using least squares
            q_support, residuals, rank, s = np.linalg.lstsq(eq_constraints, eq_rhs, rcond=None)
            
            # Check if solution is valid probability distribution
            if np.any(q_support < -1e-6) or not np.isclose(np.sum(q_support), 1.0, atol=1e-4):
                return None
            q_support = np.maximum(q_support, 0)
            q_support /= np.sum(q_support)
        else:
            q_support = np.array([1.0])
        
        # Similarly for P1's mixed strategy
        A2 = payoff_matrix_p2[np.ix_(support_p2, support_p1)]
        
        if k1 > 1:
            eq_constraints = np.vstack([
                A2[0] - A2[i] for i in range(1, k2)
            ] + [np.ones(k1)])
            eq_rhs = np.zeros(k2)
            eq_rhs[-1] = 1.0
            
            p_support, residuals, rank, s = np.linalg.lstsq(eq_constraints, eq_rhs, rcond=None)
            
            if np.any(p_support < -1e-6) or not np.isclose(np.sum(p_support), 1.0, atol=1e-4):
                return None
            p_support = np.maximum(p_support, 0)
            p_support /= np.sum(p_support)
        else:
            p_support = np.array([1.0])
        
        # Expand to full strategy space
        p = np.zeros(n)
        q = np.zeros(m)
        for idx, s in enumerate(support_p1):
            p[s] = p_support[idx]
        for idx, s in enumerate(support_p2):
            q[s] = q_support[idx]
        
        return (p, q)
    
    except Exception:
        return None


def find_all_mixed_equilibria(payoff_matrix_p1: np.ndarray,
                              payoff_matrix_p2: np.ndarray,
                              max_support_size: int = 3) -> List[Tuple[np.ndarray, np.ndarray]]:
    """
    Find multiple mixed Nash equilibria by trying different supports.
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix
        payoff_matrix_p2: Player 2's payoff matrix
        max_support_size: Maximum support size to try
    
    Returns:
        List of (p1_mixed, p2_mixed) equilibria found
    """
    from itertools import combinations
    
    n, m = payoff_matrix_p1.shape
    equilibria = []
    seen = set()
    
    # Try different support sizes
    for k1 in range(1, min(max_support_size + 1, n + 1)):
        for k2 in range(1, min(max_support_size + 1, m + 1)):
            for support_p1 in combinations(range(n), k1):
                for support_p2 in combinations(range(m), k2):
                    result = find_mixed_nash_equilibrium(
                        payoff_matrix_p1, payoff_matrix_p2,
                        list(support_p1), list(support_p2)
                    )
                    if result is not None:
                        p, q = result
                        # Check if this is a new equilibrium
                        key = (tuple(np.round(p, 3)), tuple(np.round(q, 3)))
                        if key not in seen:
                            seen.add(key)
                            equilibria.append(result)
    
    return equilibria


def is_pareto_efficient(outcome: Tuple[float, float], 
                        all_outcomes: List[Tuple[float, float]]) -> bool:
    """
    Check if an outcome is Pareto efficient.
    
    An outcome is Pareto efficient if no other outcome makes one player
    better off without making the other worse off.
    
    Args:
        outcome: (p1_payoff, p2_payoff)
        all_outcomes: List of all possible (p1_payoff, p2_payoff)
    
    Returns:
        True if Pareto efficient
    """
    for other in all_outcomes:
        # Check if 'other' Pareto dominates 'outcome'
        if ((other[0] >= outcome[0] and other[1] >= outcome[1]) and
            (other[0] > outcome[0] or other[1] > outcome[1])):
            return False
    return True


def find_pareto_frontier(payoff_matrix_p1: np.ndarray,
                         payoff_matrix_p2: np.ndarray) -> List[Tuple[int, int, float, float]]:
    """
    Find all Pareto efficient outcomes.
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix
        payoff_matrix_p2: Player 2's payoff matrix
    
    Returns:
        List of (p1_strategy, p2_strategy, p1_payoff, p2_payoff) tuples
    """
    n, m = payoff_matrix_p1.shape
    
    # Collect all outcomes
    all_outcomes = []
    for i in range(n):
        for j in range(m):
            all_outcomes.append((payoff_matrix_p1[i, j], payoff_matrix_p2[i, j]))
    
    # Find Pareto efficient ones
    pareto_efficient = []
    for i in range(n):
        for j in range(m):
            outcome = (payoff_matrix_p1[i, j], payoff_matrix_p2[i, j])
            if is_pareto_efficient(outcome, all_outcomes):
                pareto_efficient.append((i, j, outcome[0], outcome[1]))
    
    return pareto_efficient


def compute_social_welfare(payoff_matrix_p1: np.ndarray,
                           payoff_matrix_p2: np.ndarray) -> np.ndarray:
    """
    Compute social welfare (sum of payoffs) for each strategy combination.
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix
        payoff_matrix_p2: Player 2's payoff matrix
    
    Returns:
        Matrix of social welfare values
    """
    return payoff_matrix_p1 + payoff_matrix_p2


def find_social_optimum(payoff_matrix_p1: np.ndarray,
                        payoff_matrix_p2: np.ndarray) -> Tuple[int, int, float]:
    """
    Find the strategy pair that maximizes social welfare.
    
    Args:
        payoff_matrix_p1: Player 1's payoff matrix
        payoff_matrix_p2: Player 2's payoff matrix
    
    Returns:
        (p1_strategy, p2_strategy, total_welfare)
    """
    welfare = compute_social_welfare(payoff_matrix_p1, payoff_matrix_p2)
    max_idx = np.unravel_index(np.argmax(welfare), welfare.shape)
    return (max_idx[0], max_idx[1], welfare[max_idx])


class EquilibriumAnalyzer:
    """
    High-level interface for equilibrium analysis.
    """
    
    def __init__(self, payoff_matrix_p1: np.ndarray, payoff_matrix_p2: np.ndarray):
        self.payoff_p1 = payoff_matrix_p1
        self.payoff_p2 = payoff_matrix_p2
    
    def analyze(self) -> dict:
        """
        Perform complete equilibrium analysis.
        
        Returns:
            Dictionary with all analysis results
        """
        pure_nash = find_pure_nash_equilibria(self.payoff_p1, self.payoff_p2)
        dominated_p1 = find_dominated_strategies(self.payoff_p1)
        dominated_p2 = find_dominated_strategies(self.payoff_p2.T)  # Transpose for P2
        pareto = find_pareto_frontier(self.payoff_p1, self.payoff_p2)
        social_opt = find_social_optimum(self.payoff_p1, self.payoff_p2)
        
        # Try to find mixed equilibrium
        mixed_equilibria = find_all_mixed_equilibria(
            self.payoff_p1, self.payoff_p2, max_support_size=3
        )
        
        return {
            "pure_nash_equilibria": pure_nash,
            "mixed_nash_equilibria": mixed_equilibria,
            "dominated_strategies_p1": dominated_p1,
            "dominated_strategies_p2": dominated_p2,
            "pareto_frontier": pareto,
            "social_optimum": social_opt,
            "strategy_names": [s.value for s in STRATEGY_NAMES]
        }
    
    def format_analysis(self) -> str:
        """Format analysis results as readable string."""
        results = self.analyze()
        lines = ["=" * 50, "GAME THEORY ANALYSIS", "=" * 50, ""]
        
        # Pure Nash Equilibria
        lines.append("PURE NASH EQUILIBRIA:")
        if results["pure_nash_equilibria"]:
            for i, j in results["pure_nash_equilibria"]:
                s1 = STRATEGY_NAMES[i].value
                s2 = STRATEGY_NAMES[j].value
                p1_pay = self.payoff_p1[i, j]
                p2_pay = self.payoff_p2[i, j]
                lines.append(f"  ({s1}, {s2}) -> Payoffs: ({p1_pay:.2f}, {p2_pay:.2f})")
        else:
            lines.append("  None found")
        lines.append("")
        
        # Dominated Strategies
        lines.append("DOMINATED STRATEGIES:")
        dom_p1 = results["dominated_strategies_p1"]
        dom_p2 = results["dominated_strategies_p2"]
        if dom_p1:
            lines.append(f"  Player 1: {[STRATEGY_NAMES[i].value for i in dom_p1]}")
        else:
            lines.append("  Player 1: None")
        if dom_p2:
            lines.append(f"  Player 2: {[STRATEGY_NAMES[i].value for i in dom_p2]}")
        else:
            lines.append("  Player 2: None")
        lines.append("")
        
        # Social Optimum
        opt = results["social_optimum"]
        lines.append("SOCIAL OPTIMUM:")
        s1 = STRATEGY_NAMES[opt[0]].value
        s2 = STRATEGY_NAMES[opt[1]].value
        lines.append(f"  ({s1}, {s2}) -> Total Welfare: {opt[2]:.2f}")
        lines.append("")
        
        # Pareto Frontier
        lines.append("PARETO FRONTIER (top 5):")
        for i, j, p1, p2 in results["pareto_frontier"][:5]:
            s1 = STRATEGY_NAMES[i].value
            s2 = STRATEGY_NAMES[j].value
            lines.append(f"  ({s1}, {s2}) -> ({p1:.2f}, {p2:.2f})")
        
        return "\n".join(lines)
