'''
This file contains code for PacMan game problem. 

THe two players, Pacman and Ghost takes turns to play the game starting in a 3x3 grid in random position
Pacman wins by collecting all the pellets   
Ghost wins if it eats the PacMan before he can collects all the pellets
'''

import numpy as np
import cv2
import random

class Game:

    def __init__(self, problem, pZero, pOne,verbose=True):
      self.problem = problem      
      self.players = [pZero,pOne]   
      self.verbose = verbose   
      if self.verbose:
         self.problem.showState()               
    
    def playGame(self):
      pCur=0
      while self.problem.isTerminal()==False:           
         move = self.players[pCur].getMove(self.problem)           
         self.problem.doMove(move)
         if self.verbose:
            self.problem.showState()
            print(f"Move {self.problem.ticks()}:")
            print(self.problem.state)
         pCur = np.abs(pCur-1)
        
      wIndex = self.problem.getWinner()
      winner = self.players[wIndex]
      if wIndex == -1:
         winner = "DRAW"
      #display final state
      print(f"The Winner is {winner} ({wIndex})!")
      if self.verbose:
         self.problem.showState(4000)
      return wIndex

def distance(a, b):
   return abs(a[0] - b[0]) + abs(a[1] - b[1])

MAX_SIZE = 20
MIN_SIZE = 3

def maxObstacles(size):
   return (size * size) // 4
class PacManState:

   def __init__(self, pacman, ghost, pellets, turn=0, moves=0):
      self.pacman = pacman
      self.ghost = ghost
      self.pellets = pellets
      self.turn = turn
      self.moves = moves

   def __str__(self):
      return f"Total moves: {self.moves}"

class PacMan:

   def __init__(self, size=3, numObstacles=0, obstacles=None):
      
      self.size = size

      if obstacles is None:
         obstacles = self.randomObstacles(numObstacles)
      self.obstacles = obstacles
      
      squares = [(r, c) for r in range(size) for c in range(size) if not obstacles[r, c]]

      pacman, ghost = random.sample(squares, 2)      
      pellets = np.ones((size, size), dtype=bool)
      pellets[pacman] = False
      pellets[ghost] = False
      pellets[obstacles] = False
      self.state = PacManState(pacman, ghost, pellets)

   def ticks(self):
      return self.state.moves

   def showState(self, ms=600, state=None, show=True):

      if state is None:
         state = self.state

      cell = 360 // self.size
      img = np.zeros((cell * self.size, cell * self.size, 3))

      for i in range(1, self.size):
         cv2.line(img, (i * cell, 0), (i * cell, cell * self.size), (255, 255, 255), 1 if cell < 40 else 2)
         cv2.line(img, (0, i * cell), (cell * self.size, i * cell), (255, 255, 255), 1 if cell < 40 else 2)

      def center(square):
         return (square[1] * cell + cell // 2, square[0] * cell + cell // 2)

      for r in range(self.size):
         for c in range(self.size):
            if state.pellets[r, c]:
               cv2.circle(img, center((r, c)), max(2, cell // 10), (255, 255, 255), -1)
      cv2.circle(img, center(state.pacman), cell * 3 // 8, (0, 255, 255), -1)
      cv2.circle(img, center(state.ghost), cell * 3 // 8, (0, 0, 255), -1)
      if not show:
         return img
      cv2.imshow('Pac-Man', img)
      cv2.waitKey(ms)

   MOVES = {'Up': (-1, 0), 'Down': (1, 0), 'Left': (0, -1), 'Right': (0, 1)}

   def getLegalMoves(self, state=None):
      if state is None:
         state = self.state
      if state.turn == 0:
         r, c = state.pacman
      else:
         r, c = state.ghost
      
      legalMoves = []
      for move, (dr, dc) in self.MOVES.items():
         newRow = r + dr
         newCol = c + dc
         if 0 <= newRow < self.size and 0 <= newCol < self.size:
            legalMoves.append(move)
      return legalMoves

   def getSuccessor(self, move, state):
      r, c  = self.MOVES[move]
      pacman, ghost, pellets = state.pacman, state.ghost, state.pellets
      if state.turn == 0:
         pacman = (pacman[0] + r, pacman[1] + c)
         pellets = pellets.copy()
         pellets[pacman] = False 
      else:
         ghost = (ghost[0] + r, ghost[1] + c)
      return PacManState(pacman, ghost, pellets, 1 - state.turn, state.moves + 1)

   def doMove(self, move):
      self.state = self.getSuccessor(move, self.state)

   def getWinner(self, state = None):
      if state is None:
         state = self.state
      if state.pacman == state.ghost:
         return 1
      if not state.pellets.any():
         return 0
      return -1

   def isTerminal(self, state = None):
      return self.getWinner(state) != -1
   

   def evaluate(self, state, player):
      winner = self.getWinner(state)

      if player == 1:
         if winner == 1:
            return 1000
         else:
            gap = distance(state.ghost, state.pacman)
         return -gap

      if winner == 0: 
         return 1000
      if winner == 1:
         return -1000

      pelletsLeft = 0
      nearest = 100
      for r in range(self.size):
         for c in range(self.size):
            if state.pellets[r, c]:
               pelletsLeft = pelletsLeft + 1
               d = distance(state.pacman, (r, c))
               if d < nearest:
                  nearest = d

      score = pelletsLeft * (-10)
      score = score - nearest

      if distance(state.pacman, state.ghost) == 1:
         score = score - 500

      return score

   def randomObstacles(self, numObstacles):
      numObstacles = min(numObstacles, maxObstacles(self.size))
      
      squares = []
      
      for r in range(self.size):
         for c in range(self.size):
            squares.append((r, c))
      
      while True:
         obstacles = np.zeros((self.size, self.size), dtype=bool)
         for square in random.sample(squares, numObstacles):
            obstacles[square] = True
         if self.isConnected(obstacles):
            return obstacles

   def isConnected(self, obstacles):
      
      free = []
      
      for r in range(self.size):
         for c in range(self.size):
            if not obstacles[r, c]:
               free.append((r, c))
      
      seen = {free[0]}
      stack = [free[0]]
      
      while stack:
         r, c = stack.pop()
         for dr, dc in self.MOVES.values():
            neb_sqr = (r + dr, c + dc)
            if (0 <= neb_sqr[0] < self.size) and (0 <= neb_sqr[1] < self.size) and (not obstacles[neb_sqr]) and (neb_sqr not in seen):
               seen.add(neb_sqr)
               stack.append(neb_sqr)
      
      return len(seen) == len(free)
   


   


