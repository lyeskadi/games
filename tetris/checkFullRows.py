#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 18 18:25:41 2025

@author: lyes
"""
import numpy as np

# Check if any rows are full, delete them and slide above rows down
def checkFullRows(gameMap): 
    gainedScore = 0
    heightInBoxes = len(gameMap[0])        
    for i in range(0,heightInBoxes):
        if np.all(gameMap[:,i]):
            # print("Row completed!")
            # If row completed, update map
            for j in range(i,0,-1): # Go upwards from i
                gameMap[:,j] = gameMap[:,j-1] # Slide all rows (above i) down
            gameMap[:,0] = 0 # Set top row to zero
            # Add to score
            gainedScore += 1000
    return gainedScore