import numpy as np
import sys
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "takarodj"
import pygame
import math
import random
import time
import pygame.mixer

pygame.init()

### Settings
FPS = 60
FramePerSec = pygame.time.Clock()
SCREEN_WIDTH=500
SCREEN_HEIGHT=750
screen=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
pygame.display.set_caption("Tetris")

squareSize = 50
downMovementDT = 1000 
downMovement = pygame.USEREVENT
pygame.time.set_timer(downMovement,downMovementDT)


### Load images
squareBlue = pygame.image.load('./squareBlue.png')
squareGreen = pygame.image.load('./squareGreen.png')
squareRed = pygame.image.load('./squareRed.png')
squareYellow = pygame.image.load('./squareYellow.png')

# Play some music during the game
musicON = 0
if musicON:
    pygame.mixer.init()
    pygame.mixer.music.load('tetris.mp3')
    pygame.mixer.music.play(-1)

### Set up map that keeps track of which squares are occupied
if (SCREEN_HEIGHT % squareSize) != 0 or (SCREEN_WIDTH % squareSize) != 0:
    sys.exit('Screen pixel size is not integer number of square size') 
else:
    widthInBoxes = SCREEN_WIDTH // squareSize
    heightInBoxes = SCREEN_HEIGHT // squareSize
    gameMap = np.zeros((widthInBoxes, heightInBoxes))


### Define a class for blocks

### For later ###
# class Box:
# represents 1x1 square on the map, contains isWithinBounds() and maybe render()?
# then build Block() from Box()

class Block:
    

    def __init__(self,xPos,yPos,color,shape):
        self.xPos=xPos
        self.yPos=yPos
        self.color=color
        self.shape=shape
        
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
        
    def xFullPos(self):        
        return self.xPos + self.shapePos[:,0] #+ self.offset[0]       
    
    def yFullPos(self):
        return self.yPos + self.shapePos[:,1] #+ self.offset[1]

    def isWithinBounds(self,*argv):

        if len(argv) < 1:
            # If no inputs given, take the position of current block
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

    def rotate(self):
        initialShapePos = self.shapePos.copy()
        rotationMatrix = [[0,1],[-1,0]]
        #print(rotationMatrix)
        #print('___________')
        #print(np.subtract(self.shapePos,self.offset))
        for i in range(0,4):
            self.shapePos[i]=np.add(self.offset,np.matmul(rotationMatrix,np.subtract(self.shapePos[i],self.offset)))

        # Only rotate if the new shape will stay within bounds
        if not self.isWithinBounds(self.xPos,self.yPos):
            self.shapePos = initialShapePos 



    def render(self):
        #print("--------- Rendering New Block -----------")
        for i in range(0,4):
            if self.isWithinBounds(): #self.xPos,self.yPos
                screen.blit(coloredSquare(self.color), (self.xFullPos()[i] * squareSize, self.yFullPos()[i] * squareSize))
                #print(["Box ", i, ":", self.xFullPos()[i], self.yFullPos()[i]])


### Set up first block

xPosInitial = math.floor(widthInBoxes/2)
yPosInitial = 3
colorInitial = 1
shapeInitial = 4
currentBlock = Block(xPosInitial,yPosInitial,colorInitial,shapeInitial)

### Function definitions

def chooseNewNumber(currentNumber,interval):
    newNumber = currentNumber
    while newNumber == currentNumber: 
        newNumber = random.randint(interval[0],interval[1])
    return newNumber

def newBlock(currentBlock):
    currentBlock.xPos = xPosInitial
    currentBlock.yPos = yPosInitial
    currentBlock.color = chooseNewNumber(currentBlock.color,[1,4])
    currentBlock.setShape(chooseNewNumber(currentBlock.shape,[1,7]))

    if currentBlock.isWithinBounds() == False:
        print("No space left to place new block")
        gameOver("Game ended in newBlock")
        keep_running = False

def gameOver(status):
    print("Game over")
    if status:
        print(status)
        
    time.sleep(2)
    pygame.display.quit()
    pygame.quit()
    sys.exit()

def blockHitFloor(gameMap,currentBlock):
    # Update game map
    for i in range(0,4):        
        gameMap[currentBlock.xFullPos()[i],currentBlock.yFullPos()[i]] = currentBlock.color
        
    # If row is complete, remove it -> package into separate function for clarity
    gainedScore = checkFullRows(gameMap)
        
    # Start a new block at the original position
    newBlock(currentBlock)
    
    return gainedScore    
        #if currentBlock.isWithinBounds(currentBlock.xPos,currentBlock.yPos):
            #print("gameMap changed for box ", i)
        #else:
            #print("Block hit floor after going out of bounds")
        
        # print("Start checking filled rows")
        # for j in range(0,gameMap.shape[1]):
        #     print("Checking row",j)
        #     if np.all(gameMap[:,j] != 0):
        #         deleteRow(gameMap,j)
        #         print("deleteRow called")
    

        # currentBlock.xPos = xPosInitial
        # currentBlock.yPos = yPosInitial
        # currentBlock.color = chooseNewNumber(currentBlock.color,[1,4])
        # currentBlock.setShape(chooseNewNumber(currentBlock.shape,[1,7]))

        # if currentBlock.isWithinBounds() == False:
        #     print("No space left to place new block")
        #     gameOver("Game ended in blockHitFloor")
        #     keep_running = False


def coloredSquare(color):
    colormap = {
        1: squareBlue,
        2: squareGreen,
        3: squareRed,
        4: squareYellow
    }
    return colormap.get(color)


# Check if any rows are full, delete them and slide above rows down
def checkFullRows(gameMap): 
    gainedScore = 0        
    for i in range(0,heightInBoxes):
        if np.all(gameMap[:,i]):
            print("Row completed!")
            # If row completed, update map
            for j in range(i,0,-1): # Go upwards from i
                gameMap[:,j] = gameMap[:,j-1] # Slide all rows (above i) down -> not working
            gameMap[:,0] = 0 # Set top row to zero
            # Add to score
            gainedScore += 1000
    return gainedScore

                
### Start game loop
keep_running = True

score = 0
counter = 0 # Number of downMovement events
while keep_running:   
    if not currentBlock.isWithinBounds():
        keep_running = False
        print("Stopped due to currentBlock out of bounds")
        gameOver("Game ended near top of keep_running loop")
        break
    
    for event in pygame.event.get():
        
        X=currentBlock.xPos
        Y=currentBlock.yPos 
        
        # Check window close button
        if event.type == pygame.QUIT:
            keep_running = False
            gameOver("Quit game")
        # Player moves the block with arrow keys
        pressed = pygame.key.get_pressed()

        if pressed[pygame.K_DOWN]: 
            if currentBlock.isWithinBounds(X,Y+1):
                currentBlock.yPos += 1

        if pressed[pygame.K_LEFT]:
            if currentBlock.isWithinBounds(X-1,Y):
                currentBlock.xPos -= 1

        if pressed[pygame.K_RIGHT]: 
            if currentBlock.isWithinBounds(X+1,Y):
                currentBlock.xPos += 1

        if pressed[pygame.K_UP]:
            currentBlock.rotate()

        # Move the block down automatically
        if event.type == downMovement: 
            counter += 1           
            # Check below should not be needed?
            if not currentBlock.isWithinBounds():
                keep_running = False
                print("Stopped due to block out of bounds during downMovement")
                gameOver("Game ended at event.type == downMovement")
            else:
                if currentBlock.isWithinBounds(currentBlock.xPos,currentBlock.yPos+1):
                    currentBlock.yPos += 1
                else:
                    gainedScore = blockHitFloor(gameMap,currentBlock)
                    if gainedScore > 0:
                        score += gainedScore - counter
                        counter = 0 # Reset counter
                        print(f"New score: {score}")
                    
                    

    screen.fill((200,200,200)) # Background
    currentBlock.render() # Plot current block
    for i in range(len(gameMap)): # Previous blocks
        for j in range(len(gameMap[0])):
            if gameMap[i][j]:
                #print(gameMap[i][j])
                screen.blit(coloredSquare(gameMap[i][j]), (i * squareSize, j * squareSize))

    pygame.display.update()


