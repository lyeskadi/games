#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 18 17:33:53 2025

@author: lyes
"""

# Find possible moves given a map and a block
# Must be within bounds
# One of the boxes must be lying on a filled block (block hit the floor)

# Breadth-first search
# Check each of the 4 moves (left,right,down,rotate) at each withinBounds position
# Start from initial position at the top, scan for nearby boxes and put them in a queue
# Record visited boxes in an array


import numpy as np
import math
from Block import Block
heightInBoxes = 15
widthInBoxes = 10
gameMap = np.zeros((heightInBoxes,widthInBoxes))

# Set all filled boxes as visited to help search?
#visitedMap = [[]] #np.copy(gameMap)
visitedMap = np.zeros((heightInBoxes,widthInBoxes, 4), dtype=int)

# Initialize a block (should be a function input to this file later)
xPosInitial = math.floor(widthInBoxes/2)
yPosInitial = 3
colorInitial = 1
shapeInitial = 4
rotationStateInitial = 0
currentBlock = Block(xPosInitial,yPosInitial,colorInitial,shapeInitial)

# Scan for nearby boxes
queue = [[xPosInitial,yPosInitial,rotationStateInitial]] #np.array([])
hitTheFloor = [[]]

while queue: 
    #X = currentBlock.xPos
    #Y = currentBlock.yPos    
    [X,Y,rotationState] = queue.pop()
    visitedMap[X,Y,rotationState] = 1
    #queue
    
    # Check down
    if currentBlock.isWithinBounds(gameMap,X,Y+1):
        if not visitedMap[X,Y+1,rotationState]:
            queue.append([X,Y+1,rotationState]) 
    else:
        hitTheFloor.append([X,Y,rotationState])
    # Check left
    if currentBlock.isWithinBounds(gameMap,X-1,Y) and not visitedMap[X-1,Y,rotationState]:
        queue.append([X-1,Y,rotationState])
    
    # Check right
    if currentBlock.isWithinBounds(gameMap,X+1,Y) and not visitedMap[X+1,Y,rotationState]:
        queue.append([X+1,Y,rotationState])
    
    # Check rotation
    canRotate = currentBlock.rotate(gameMap)
    if canRotate and not visitedMap[X, Y, (rotationState+1) % 4]:
        queue.append([X,Y,(rotationState+1) % 4])

