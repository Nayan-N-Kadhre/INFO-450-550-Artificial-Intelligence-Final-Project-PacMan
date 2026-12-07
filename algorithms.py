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

class REINFORCEAgent:

  def __init__(self, alpha=0.01, gamma=0.9):
    self.alpha = alpha
    self.gamma = gamma
    self.training = False
    self.theta = {} # policy weights
    self.episode = [] # (problem, state, move, reward) for the current game

  def __str__(self):
    return "REINFORCE Agent"

  def policy(self, problem, state):
    moves = problem.getLegalMoves(state)
    feats = [problem.getFeatures(state, m) for m in moves]
    prefs = [dot(self.theta, f) for f in feats]
    top = max(prefs)
    exps = [math.exp(p - top) for p in prefs]
    total = sum(exps)
    probs = [e / total for e in exps]
    return moves, feats, probs

  def getMove(self, problem):
    moves, feats, probs = self.policy(problem, problem.state)
    if self.training:
      return random.choices(moves, weights=probs)[0]
    return pickBest(moves, probs)

  def update(self, problem, state, move, reward, nextState):
    self.episode.append((problem, state, move, reward))

  def endEpisode(self):
    returns = []
    G = 0.0
    for step in reversed(self.episode):
      G = step[3] + self.gamma * G
      returns.insert(0, G)

    mean = sum(returns) / len(returns)
    std = math.sqrt(sum((g - mean) ** 2 for g in returns) / len(returns))
    if std == 0:
      std = 1.0

    for i in range(len(self.episode)):
      problem, state, move, reward = self.episode[i]
      G = (returns[i] - mean) / std
      moves, feats, probs = self.policy(problem, state)
      chosen = feats[moves.index(move)]
      for f in chosen:
        expected = 0.0
        for j in range(len(moves)):
          expected += probs[j] * feats[j][f]
        self.theta[f] = self.theta.get(f, 0.0) + self.alpha * G * (chosen[f] - expected)
    self.episode = []

  def memory(self):
    return len(self.theta)

def runEpisode(agent, ghost, problem, learn=False):
  while not problem.isTerminal():
    state = problem.state
    move = agent.getMove(problem)
    problem.doMove(move)
    if not problem.isTerminal():
      problem.doMove(ghost.getMove(problem))
    if learn:
      reward = problem.getReward(state, problem.state)
      agent.update(problem, state, move, reward, problem.state)
  if learn:
    agent.endEpisode()
  return problem.getWinner()

def train(agent, makeProblem, ghost, episodes):
  if not hasattr(agent, 'update'):
    return
  agent.training = True
  for i in range(episodes):
    runEpisode(agent, ghost, makeProblem(), learn=True)
  agent.training = False

def testAgent(agent, ghost, games):
  wins = 0
  losses = 0
  draws = 0
  eaten = 0
  for game in games:
    game = copy.deepcopy(game)
    startPellets = game.state.pellets.sum()
    outcome = runEpisode(agent, ghost, game)
    eaten += (startPellets - game.state.pellets.sum()) / startPellets
    if outcome == 0:
      wins += 1
    if outcome == 1:
      losses += 1
    if outcome == -1:
      draws += 1
  n = len(games)
  winRate = wins / n
  lossRate = losses / n
  drawRate = draws / n
  pelletsEaten = eaten / n
  return winRate, lossRate, drawRate, pelletsEaten
