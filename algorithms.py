'''
This file contains implementation of a Greedy Agent.
'''
import random
import math
import copy
class GreedyAgent:
  def __str__(self):
    return "Greedy Agent"

  def getMove(self, problem):
    player = problem.state.turn
    moves = problem.getLegalMoves()

    scores = []
    for move in moves:
      nextState = problem.getSuccessor(move, problem.state)
      score = problem.evaluate(nextState, player)
      scores.append(score)

    best = max(scores)

    bestMoves = []
    for i in range(len(moves)):
      if scores[i] == best:
        bestMoves.append(moves[i])

    return random.choice(bestMoves)

def pickBest(moves, scores):
  best = max(scores)
  bestMoves = []
  for i in range(len(moves)):
    if scores[i] == best:
      bestMoves.append(moves[i])
  return random.choice(bestMoves)

def dot(weights, features):
  total = 0.0
  for f in features:
    total += weights.get(f, 0.0) * features[f]
  return total

GHOST_RANDOMNESS = 0.3
class GhostAgent(GreedyAgent):
  def __init__(self, randomness = GHOST_RANDOMNESS):
    self.randomness = randomness

  def __str__(self):
    return "Ghost Agent"

  def getMove(self, problem):
    if random.random() < self.randomness:
      return random.choice(problem.getLegalMoves())
    return GreedyAgent.getMove(self, problem)

class TabularQAgent:

  def __init__(self, alpha=0.5, gamma=0.9, epsilon=0.1):
    self.alpha = alpha # learning rate
    self.gamma = gamma # discount on future rewards
    self.epsilon = epsilon # chance of a random move while training
    self.training = False
    self.Q = {}

  def __str__(self):
    return "Tabular Q Agent"

  def getQ(self, problem, state, move):
    return self.Q.get((problem.stateKey(state), move), 0.0)

  def maxQ(self, problem, state):
    if problem.isTerminal(state):
      return 0.0
    return max(self.getQ(problem, state, m) for m in problem.getLegalMoves(state))

  def getMove(self, problem):
    moves = problem.getLegalMoves()
    if self.training and random.random() < self.epsilon:
      return random.choice(moves)
    scores = [self.getQ(problem, problem.state, m) for m in moves]
    return pickBest(moves, scores)

  def update(self, problem, state, move, reward, nextState):
    key = (problem.stateKey(state), move)
    old = self.Q.get(key, 0.0)
    target = reward + self.gamma * self.maxQ(problem, nextState)
    self.Q[key] = old + self.alpha * (target - old)

  def endEpisode(self):
    pass

  def memory(self):
    return len(self.Q)

class ApproxQAgent(TabularQAgent):
  def __init__(self, alpha=0.002, gamma=0.9, epsilon=0.1):
    TabularQAgent.__init__(self, alpha, gamma, epsilon)
    self.weights = {}

  def __str__(self):
    return "Approximate Q Agent"

  def getQ(self, problem, state, move):
    return dot(self.weights, problem.getFeatures(state, move))

  def update(self, problem, state, move, reward, nextState):
    features = problem.getFeatures(state, move)
    error = reward + self.gamma * self.maxQ(problem, nextState) - dot(self.weights, features)
    for f in features:
      self.weights[f] = self.weights.get(f, 0.0) + self.alpha * error * features[f]

  def memory(self):
    return len(self.weights)

  