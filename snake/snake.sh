#!/bin/bash

### Show startup screen
cat ./startup_screen.txt

start_game=0
game_over=0
while [ $start_game -eq 0 ]
do

read -n 1 start_input
if [[ $start_input = "k" ]]
	then
	clear #Clear the screen and continue with the rest of the script
	start_game=1
elif [[ $start_input = "q" ]]
	then
	exit 0
fi
done


L=40
h=20

### Create initial 2D array that contains walls and empty space
declare -A map_initial
for ((i=1;i<=h;i++)); do
	for ((j=1;j<=L;j++)); do
	if [[ $i -eq 1 ]] || [[ $i -eq $h ]]
		then
		map_initial[$i,$j]="_"
		elif [[ $j -eq 1 ]] || [[ $j -eq $L ]]
		then
		map_initial[$i,$j]="|"
		else
		map_initial[$i,$j]=" "
	fi
done
done

### Initial conditions
xpos=14 #Snake head coordinates
ypos=10
snake_body=("15,10" "16,10" "17,10")
direction="a" #Snake movement direction (wasd)
food_pos="14,10"

### Launch game loop
while [ $game_over -eq 0 ]
do

	### Create a copy of the initial map
	declare -A map
	for key in "${!map_initial[@]}"; do
		map[$key]=${map_initial[$key]}
	done

        ### Place food on the map
        map[$food_pos]="$"

	### Read new direction for snake
	read -n 1 -t 0.3 new_direction
	if [[ $new_direction = "w" ]] || [[ $new_direction = "a" ]] || [[ $new_direction = "s" ]] || [[ $new_direction = "d" ]]
	then
	direction=$new_direction
	fi

	### Allow additional events if a specific button is pressed
	if [[ $new_direction = "q" ]]
	then
	exit 0
	fi

	### Get snake head coords
	xpos=$(echo ${snake_body[0]} | cut -d, -f 1)
	ypos=$(echo ${snake_body[0]} | cut -d, -f 2)

	### Move the snake according to current direction
	snake_body_old=("${snake_body[@]}") #Make a copy of the snake body vect for later
	if [[ $direction = "a" ]]; then ypos=$(($ypos-1)); fi
	if [[ $direction = "d" ]]; then ypos=$(($ypos+1)); fi
	if [[ $direction = "s" ]]; then xpos=$(($xpos+1)); fi
	if [[ $direction = "w" ]]; then xpos=$(($xpos-1)); fi 

	### Place snake head on the map
	snake_pos="$xpos,$ypos"
	snake_body[0]=$snake_pos
	map[$snake_pos]="@"

	### Place rest of snake on the map
	for i in ${!snake_body[@]}; do
		if [[ $i -ne 0 ]]; then
		old_ind=$(($i-1))
		snake_body[$i]="${snake_body_old[$old_ind]}"
		new_pos="${snake_body[$i]}"
		map[$new_pos]="#"
		fi
	done

	### Check if snake head is on food
	if [[ $snake_pos = $food_pos ]]
	then
		#Lengthen the snake
		snake_length=${#snake_body[@]}
		old_snake_lastindex=$(($snake_length-1))
		old_snake_lastpos=${snake_body_old[$old_snake_lastindex]}
		snake_body[$snake_length]=$old_snake_lastpos
		
		#Place new food
		food_xpos=$(shuf -i 2-$(($h-1)) -n 1)
		food_ypos=$(shuf -i 2-$(($L-1)) -n 1)
		food_pos="$food_xpos,$food_ypos"
	fi
	
	### Check game over conditions
	
	# Game over if snake hits wall
	if [ $xpos = 1 ] || [ $xpos = $h ] || [ $ypos = 1 ] || [ $ypos = $L ]
		then
		game_over=1
	fi

	# Game over if snake hits itself
	for i in ${!snake_body[@]}; do
		if [ $i -ne 0 ] && [ "${snake_body[$i]}" = "$snake_pos" ]
		then
		game_over=1
		fi
	done

	### Print the map
	clear	#Remove previous frame before plotting
	for ((i=1;i<=h;i++)); do
		for ((j=1;j<=L;j++)); do
		printf "%s" "${map[$i,$j]}"
		done
	printf "\n"
	done
done

### Game Over
cat ./gameover_screen.txt
read -n 1 game_ended_input
