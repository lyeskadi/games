#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 18 17:37:14 2025

@author: lyes
"""

import numpy as np

# Definition of Block class
class Block:
    

    def __init__(self,xPos,yPos,color,shape):
        self.xPos=xPos
        self.yPos=yPos
        self.color=color
        self.shape=shape
        self.rotationState = 0 # If needed can be specified as additional input
        
        # Init shape
        # Position of each of the 4 boxes 
        # In a coord system centered on xPos,yPos
        self.shapePosList = {
        1: [[0,0],[0,-1],[-1,-1],[-1,0]], # Square
        2: [[0,0],[-1,0],[0,1],[1,0]],   # T
        3: [[-2,0],[-1,0],[0,0],[1,0]],  # Line
        4: [[0,-1],[0,0],[1,0],[2,0]],   # L1
        5: [[0,1],[0,0],[1,0],[2,0]],    # L2 
        6: [[-1,-1],[0,-1],[0,0],[1,0]], # Z1
        7: [[-1,0],[0,0],[0,-1],[1,-1]], # Z2
        }
        
        # Offset only used for rotation: specifies its center
        self.offsetList = {
        1: [0.5,0.5],
        2: [0,0],
        3: [0.5,0.5],
        4: [0,0],
        5: [0,0],
        6: [0,0],
        7: [0,0],
        }

        self.shapePos=np.array(self.shapePosList.get(shape))
        self.offset=np.array(self.offsetList.get(shape))

    def setShape(self,newShapeNumber):
        self.shape = newShapeNumber
        self.shapePos = np.array(self.shapePosList.get(self.shape))
        self.offset=np.array(self.offsetList.get(self.shape))
        # Maybe needs to reset some pos attribute? maybe not 
    
    def setRotationState(self,targetRotationState):
        Nrotations = targetRotationState - self.rotationState
        canRotate = 1
        emptyMap = np.zeros()
        for i in range(1,Nrotations):
            canRotate = self.rotate(emptyMap)
    def xFullPos(self):        
        return self.xPos + self.shapePos[:,0] #+ self.offset[0]       
    
    def yFullPos(self):
        return self.yPos + self.shapePos[:,1] #+ self.offset[1]

    def isWithinBounds(self, gameMap, *argv):
        heightInBoxes = len(gameMap[0])
        widthInBoxes = len(gameMap)
        if len(argv) < 1:
            # If only gameMap given, take the position of current block
            XPos = self.xPos
            YPos = self.yPos
        else:
            # Can specify different position, e.g (X,Y+1)
            # Could be rewritten as a translation from self.Pos
            XPos = argv[0]
            YPos = argv[1]
            #print(XPos,YPos) 

        isWithinMap = True
        isWithinBounds = True
        
        # Loop over the 4 boxes of the current block (can be vectorized for efficiency)
        for i in range(0,4):
                
                # Check if box is within the map                
                x = self.xFullPos()[i] - self.xPos + XPos # To translate to input X,Y
                y = self.yFullPos()[i] - self.yPos + YPos
                if (x < 0) or (x > (widthInBoxes - 1)) or (y < 0) or (y > (heightInBoxes-1)):
                    isWithinMap = False
                    isWithinBounds = False
                    # print("Block was outside the map") Not true! It was just checking if there is space below
                    
                # Check if previous blocks occupy the box               
                if isWithinMap:
                    #print("     y= ",y)
                    if gameMap[x,y] != 0:
                        isWithinBounds = False
                        #print("Block ", i, " went through another block")
        
        return isWithinBounds

    def rotate(self,gameMap):
        initialShapePos = self.shapePos.copy()
        rotationMatrix = [[0,1],[-1,0]]
        #print(rotationMatrix)
        #print('___________')
        #print(np.subtract(self.shapePos,self.offset))
        for i in range(0,4):
            self.shapePos[i]=np.add(self.offset,np.matmul(rotationMatrix,np.subtract(self.shapePos[i],self.offset)))

        # Only rotate if the new shape will stay within bounds
        if not self.isWithinBounds(gameMap,self.xPos,self.yPos):
            self.shapePos = initialShapePos
            didRotate = 0
        else:
            self.rotationState += 1
            didRotate = 1
        return didRotate