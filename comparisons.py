import problems as prb
import algorithms as alg
import csv
import random
import time

compsToRun = [0]

QUICK = False

if QUICK:
  SIZES = [3, 5]
  TRIALS = 1
  TRAIN_EPISODES = 300
  TEST_GAMES = 20
else:
  SIZES = [3, 5, 8, 13, 15]  
  TRIALS = 2
  TRAIN_EPISODES = 1000
  TEST_GAMES = 100

BLOCK_LEVELS = [0.0, 0.5, 1.0]

def makeAgents():
  return {'Greedy': alg.GreedyAgent(), 'Tabular Q': alg.TabularQAgent(),
          'Approx Q': alg.ApproxQAgent(), 'REINFORCE': alg.REINFORCEAgent()}

def blocksFor(size, level):
  return int(prb.maxObstacles(size) * level)

def makeBoard(size, blocks, trial):
  random.seed(10000 * size + 100 * blocks + trial)
  layout = prb.PacMan(size, blocks).obstacles
  testGames = [prb.PacMan(size, obstacles=layout, maxMoves=prb.trainingMoveLimit(size))
               for i in range(TEST_GAMES)]
  return layout, testGames

def trainingGames(size, layout):
  return lambda: prb.PacMan(size, obstacles=layout, maxMoves=prb.trainingMoveLimit(size))

def average(rows, column):
  return sum(r[column] for r in rows) / len(rows)

