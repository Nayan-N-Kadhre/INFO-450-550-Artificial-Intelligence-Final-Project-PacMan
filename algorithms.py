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