import numpy as np
import sys
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "takarodj"
import pygame
import math
import random
import time
import pygame.mixer

from Block import Block
from checkFullRows import checkFullRows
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

# Block class was here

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

    if currentBlock.isWithinBounds(gameMap) == False:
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

def coloredSquare(color):
    colormap = {
        1: squareBlue,
        2: squareGreen,
        3: squareRed,
        4: squareYellow
    }
    return colormap.get(color)

def renderBlock(currentBlock,gameMap,screen):
        for i in range(0,4):
            if currentBlock.isWithinBounds(gameMap): #self.xPos,self.yPos
                screen.blit(coloredSquare(currentBlock.color), (currentBlock.xFullPos()[i] * squareSize, currentBlock.yFullPos()[i] * squareSize))
                #print(["Box ", i, ":", self.xFullPos()[i], self.yFullPos()[i]])

                
### Start game loop
keep_running = True

score = 0
counter = 0 # Number of downMovement events
while keep_running:   
    if not currentBlock.isWithinBounds(gameMap):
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
            if currentBlock.isWithinBounds(gameMap,X,Y+1):
                currentBlock.yPos += 1

        if pressed[pygame.K_LEFT]:
            if currentBlock.isWithinBounds(gameMap,X-1,Y):
                currentBlock.xPos -= 1

        if pressed[pygame.K_RIGHT]: 
            if currentBlock.isWithinBounds(gameMap,X+1,Y):
                currentBlock.xPos += 1

        if pressed[pygame.K_UP]:
            currentBlock.rotate(gameMap)

        # Move the block down automatically
        if event.type == downMovement: 
            counter += 1           
            # Check below should not be needed?
            if not currentBlock.isWithinBounds(gameMap):
                keep_running = False
                print("Stopped due to block out of bounds during downMovement")
                gameOver("Game ended at event.type == downMovement")
            else:
                if currentBlock.isWithinBounds(gameMap,currentBlock.xPos,currentBlock.yPos+1):
                    currentBlock.yPos += 1
                else:
                    gainedScore = blockHitFloor(gameMap,currentBlock)
                    if gainedScore > 0:
                        score += gainedScore - counter
                        counter = 0 # Reset counter
                        print(f"New score: {score}")
                    
                    

    screen.fill((200,200,200)) # Background
    renderBlock(currentBlock,gameMap,screen) # Plot current block
    for i in range(len(gameMap)): # Previous blocks
        for j in range(len(gameMap[0])):
            if gameMap[i][j]:
                #print(gameMap[i][j])
                screen.blit(coloredSquare(gameMap[i][j]), (i * squareSize, j * squareSize))

    pygame.display.update()


