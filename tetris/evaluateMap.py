#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 18 16:45:48 2025

@author: lyes
"""

# Evaluate quality of a tetris map
# Heuristic parameters: holes, ruggedness, ... ?
# Exact weights for each param's contribution to cost fct 
#   will be optimized during training

# Give params externally as inputs to this function
# First draft: specify input
likesHoles = 1
likesFullRows = 1
likesRuggedness = 1
likesMaxHeight = 1
likesTotalHeight = 1
likesMaxWellDepth = 1
likesTotalWellDepth = 1

import numpy as np
import copy

from checkFullRows import checkFullRows
heightInBoxes = 15
widthInBoxes = 10
gameMap = np.ones((heightInBoxes,widthInBoxes))
quality = 0


# Find holes
# Easy definition: place where gameMap = 0, but there is a box above with !=0
def countHoles(gameMap):
    filledAbove = np.zeros_like(gameMap, dtype=bool)
    # Loop over each column
    for col in range(widthInBoxes):
        #seen_block = 0 # Check if filled block has appeared already in column
        for row in range(heightInBoxes):
            if gameMap[row,col] != 0:
                #seen_block = 1
                filledAbove[row+1:heightInBoxes-1,col] = 1
                break

    holes = (gameMap == 0) & filledAbove
    
    return sum(holes)

def findColumnHeights(gameMap):
    heights = np.zeros(widthInBoxes, dtype=int)
    for i in range(widthInBoxes):
        filled = (gameMap[:,i] != 0)
        if any(filled):
            heights[i] =  heightInBoxes - np.where(filled)[0][0] # Find index of first filled box in column
        else:
            heights[i] = 0 
    return heights

# Check ruggedness = variation between nearby column heights filled
def ruggedness(heights):
    #heights = findColumnHeights(gameMap)           
    ruggedness = np.sum(np.abs(heights[:-1] - heights[1:]))
    return ruggedness 

def mapHeights(heights):
    #heights = findColumnHeights(gameMap)
    maxHeight = max(heights)
    totalHeight = sum(heights)
    return totalHeight, maxHeight           

def wellDepth(gameMap):
    height, width = gameMap.shape
    wells = np.zeros(width, dtype=int)

    for col in range(width):
        depth = 0
        for row in range(height):
            if gameMap[row, col] == 0:
                # Check if left and right are filled (or edges)
                left_filled = (col == 0) or (gameMap[row, col-1] != 0)
                right_filled = (col == width-1) or (gameMap[row, col+1] != 0)

                if left_filled and right_filled:
                    depth += 1
                else:
                    depth = 0  # Well interrupted
            else:
                depth = 0  # Block in the column ends current well
            wells[col] = max(wells[col], depth)  # Keep max depth for the column
            totalWellDepth = sum(wells)
            maxWellDepth = max(wells)
    return totalWellDepth, maxWellDepth

# Call fcts here
heights = findColumnHeights(gameMap)
Nholes = countHoles(gameMap)
NFullRows = round(checkFullRows(copy.deepcopy(gameMap))/1000)
ruggedness = ruggedness(heights)
totalHeight, maxHeight = mapHeights(heights)
totalWellDepth, maxWellDepth = wellDepth(gameMap)

# Modify quality here
quality += likesHoles*Nholes
quality += likesFullRows*NFullRows
quality += likesRuggedness*ruggedness
quality += likesMaxHeight*maxHeight
quality += likesTotalHeight*totalHeight
quality += likesMaxWellDepth*maxWellDepth
quality += likesTotalWellDepth*totalWellDepth