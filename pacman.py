"""
pacman.py

A complete Reinforcement Learning implementation for a grid-based Pacman environment using Q-learning.
Comes complete with game simulation, state representation, Q-learning agent, and training loops.
Follows ISO standards, robust error handling, and modular object-oriented design.
"""

import random
import numpy as np
import logging
from typing import List, Tuple, Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PacmanEnvironment:
    """
    Represents the grid world environment for Pacman.
    Manages state transitions, rewards, pellet collections, and ghost positions.
    """
    
    def __init__(self, width: int = 10, height: int = 10, num_ghosts: int = 2):
        if width < 5 or height < 5:
            raise ValueError("Grid dimensions must be at least 5x5.")
        self.width = width
        self.height = height
        self.num_ghosts = num_ghosts
        
        # Actions: 0: Up, 1: Down, 2: Left, 3: Right
        self.action_space = [0, 1, 2, 3]
        self.action_vectors = {
            0: (0, -1), # Up
            1: (0, 1),  # Down
            2: (-1, 0), # Left
            3: (1, 0)   # Right
        }
        
        self.pacman_pos: Tuple[int, int] = (1, 1)
        self.ghosts: List[Tuple[int, int]] = []
        self.pellets: set = set()
        self.score: int = 0
        self.done: bool = False

    def reset(self) -> Tuple[int, int, Tuple[Tuple[int, int], ...], Tuple[Tuple[int, int], ...]]:
        """
        Resets the environment to the initial state.
        
        Returns:
            A tuple representing the current state observation.
        """
        try:
            self.pacman_pos = (1, 1)
            self.score = 0
            self.done = False
            
            # Initialize pellets
            self.pellets = set()
            for x in range(self.width):
                for y in range(self.height):
                    if (x, y) != self.pacman_pos and (x + y) % 2 == 1:
                        self.pellets.add((x, y))
                        
            # Initialize ghosts randomly away from start
            self.ghosts = []
            for _ in range(self.num_ghosts):
                while True:
                    gx = random.randint(0, self.width - 1)
                    gy = random.randint(0, self.height - 1)
                    if (gx, gy) != self.pacman_pos and (gx, gy) not in self.ghosts:
                        self.ghosts.append((gx, gy))
                        break
                        
            return self._get_state()
        except Exception as e:
            logger.error(f"Error resetting environment: {e}")
            raise

    def _get_state(self) -> Tuple[Any, ...]:
        """
        Encapsulates the current game state into a hashable format suitable for Q-table indexing.
        """
        return (
            self.pacman_pos,
            tuple(sorted(self.ghosts)),
            tuple(sorted(self.pellets))
        )

    def step(self, action: int) -> Tuple[Tuple[Any, ...], float, bool, Dict[str, Any]]:
        """
        Executes an action in the environment.
        
        Args:
            action: Integer representing the direction (0-3).
            
        Returns:
            next_state, reward, done, info
        """
        if self.done:
            raise RuntimeError("Step called on a terminated environment. Please reset.")
        if action not in self.action_space:
            raise ValueError(f"Invalid action: {action}. Must be in {self.action_space}")

        reward = -1.0  # Small step penalty to encourage efficiency
        
        # Move Pacman
        dx, dy = self.action_vectors[action]
        new_x = max(0, min(self.width - 1, self.pacman_pos[0] + dx))
        new_y = max(0, min(self.height - 1, self.pacman_pos[1] + dy))
        self.pacman_pos = (new_x, new_y)

        # Check pellet consumption
        if self.pacman_pos in self.pellets:
            self.pellets.remove(self.pacman_pos)
            reward += 10.0
            self.score += 10
            
            if not self.pellets:
                self.done = True
                reward += 50.0  # Win bonus

        # Move ghosts randomly
        new_ghosts = []
        for gx, gy in self.ghosts:
            g_action = random.choice(self.action_space)
            gdx, gdy = self.action_vectors[g_action]
            ng_x = max(0, min(self.width - 1, gx + gdx))
            ng_y = max(0, min(self.height - 1, gy + gdy))
            new_ghosts.append((ng_x, ng_y))
        self.ghosts = new_ghosts

        # Check collision with ghosts
        if self.pacman_pos in self.ghosts:
            self.done = True
            reward -= 50.0  # Death penalty

        return self._get_state(), reward, self.done, {"score": self.score}


class QLearningAgent:
    """
    Q-learning Reinforcement Learning Agent for training Pacman.
    """
    
    def __init__(self, action_space: List[int], alpha: float = 0.1, gamma: float = 0.99, 
                 epsilon: float = 1.0, epsilon_decay: float = 0.995, min_epsilon: float = 0.01):
        self.action_space = action_space
        self.alpha = alpha       # Learning rate
        self.gamma = gamma       # Discount factor
        self.epsilon = epsilon   # Exploration rate
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon
        
        # Q-table mapping state -> action values (dict for sparse state space)
        self.q_table: Dict[Tuple[Any, ...], np.ndarray] = {}

    def get_q_values(self, state: Tuple[Any, ...]) -> np.ndarray:
        """
        Retrieves or initializes Q-values for a given state.
        """
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.action_space))
        return self.q_table[state]

    def choose_action(self, state: Tuple[Any, ...]) -> int:
        """
        Selects an action using an epsilon-greedy policy.
        """
        try:
            if random.uniform(0, 1) < self.epsilon:
                return random.choice(self.action_space)
            else:
                q_values = self.get_q_values(state)
                # Handle ties randomly
                max_val = np.max(q_values)
                best_actions = [i for i, val in enumerate(q_values) if val == max_val]
                return random.choice(best_actions)
        except Exception as e:
            logger.error(f"Error choosing action: {e}")
            return random.choice(self.action_space)

    def update(self, state: Tuple[Any, ...], action: int, reward: float, next_state: Tuple[Any, ...], done: bool) -> None:
        """
        Updates the Q-value based on the Bellman equation.
        """
        try:
            q_values = self.get_q_values(state)
            next_q_values = self.get_q_values(next_state)
            
            if done:
                target = reward
            else:
                target = reward + self.gamma * np.max(next_q_values)
                
            q_values[action] += self.alpha * (target - q_values[action])
        except Exception as e:
            logger.error(f"Error updating Q-table: {e}")

    def decay_epsilon(self) -> None:
        """
        Decays the epsilon parameter to reduce exploration over time.
        """
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)


class PacmanTrainer:
    """
    Manages the training loop and execution of the Pacman Q-learning agent.
    """
    
    def __init__(self, episodes: int = 1000):
        self.episodes = episodes
        self.env = PacmanEnvironment()
        self.agent = QLearningAgent(action_space=self.env.action_space)

    def train(self) -> None:
        """
        Executes the training loop across multiple episodes.
        """
        logger.info(f"Starting training for {self.episodes} episodes...")
        
        try:
            for episode in range(1, self.episodes + 1):
                state = self.env.reset()
                total_reward = 0.0
                done = False
                
                while not done:
                    action = self.agent.choose_action(state)
                    next_state, reward, done, info = self.env.step(action)
                    self.agent.update(state, action, reward, next_state, done)
                    
                    state = next_state
                    total_reward += reward
                    
                self.agent.decay_epsilon()
                
                if episode % 100 == 0:
                    logger.info(f"Episode {episode}/{self.episodes} - Score: {info['score']} - Total Reward: {total_reward:.2f} - Epsilon: {self.agent.epsilon:.4f}")
            
            logger.info("Training completed successfully.")
        except Exception as e:
            logger.error(f"An error occurred during training: {e}")
            raise


if __name__ == "__main__":
    try:
        trainer = PacmanTrainer(episodes=500)
        trainer.train()
    except Exception as exc:
        logger.critical(f"Critical failure in execution: {exc}")
