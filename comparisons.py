import problems as prb
import algorithms as alg
import random
import time

SIZES = [3, 5, 8, 13, 15]
BLOCK_LEVELS = [0.0, 0.5, 1.0]
TRIALS = 2
TRAIN_EPISODES = 1000
TEST_GAMES = 100

def makeAgents():
  return {'Greedy': alg.GreedyAgent(), 'Tabular Q': alg.TabularQAgent(),
          'Approx Q': alg.ApproxQAgent(), 'REINFORCE': alg.REINFORCEAgent()}

print("size  blocks  agent       win   loss  draw  pellets  train s  memory")

for size in SIZES:
  limit = prb.trainingMoveLimit(size)
  for level in BLOCK_LEVELS:
    blocks = int(prb.maxObstacles(size) * level)

    totals = {}
    for name in makeAgents():
      totals[name] = [0, 0, 0, 0, 0, 0]

    for trial in range(TRIALS):
      # same board and same test start positions for every agent
      random.seed(10000 * size + 100 * blocks + trial)
      layout = prb.PacMan(size, blocks).obstacles
      testGames = []
      for i in range(TEST_GAMES):
        testGames.append(prb.PacMan(size, obstacles=layout, maxMoves=limit))

      agents = makeAgents()
      for name in agents:
        agent = agents[name]
        random.seed(trial)

        start = time.time()
        alg.train(agent, lambda: prb.PacMan(size, obstacles=layout, maxMoves=limit), alg.GhostAgent(), TRAIN_EPISODES)
        trainTime = time.time() - start

        win, loss, draw, pellets = alg.testAgent(agent, alg.GhostAgent(), testGames)

        if hasattr(agent, 'memory'):
          memory = agent.memory()
        else:
          memory = 0

        totals[name][0] += win
        totals[name][1] += loss
        totals[name][2] += draw
        totals[name][3] += pellets
        totals[name][4] += trainTime
        totals[name][5] += memory

    # print the averages over the trials
    for name in totals:
      t = totals[name]
      win = round(t[0] / TRIALS, 2)
      loss = round(t[1] / TRIALS, 2)
      draw = round(t[2] / TRIALS, 2)
      pellets = round(t[3] / TRIALS, 2)
      trainTime = round(t[4] / TRIALS, 2)
      memory = round(t[5] / TRIALS)
      print(size, blocks, name, win, loss, draw, pellets, trainTime, memory, sep="\t")