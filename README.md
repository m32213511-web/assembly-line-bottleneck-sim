Assembly-Line Bottleneck & Repair-Cost Simulation

A Python assembly-line simulation (Pygame) that logs machine breakdowns and repair costs to a CSV file and charts bottleneck spending with pandas and matplotlib.

What This Does

• Assembly Line (factory.py): Moves boxes across three stations (cut, assemble, and pack). You start with $100 and earn +$15 every time a box finishes the belt.
• Random Jams & Repair Choices: Stations randomly jam and pause the line. You have to choose between three fixes with different costs and failure risks:
	• Nudge It: $3 (50% chance to fail)
	• Clear & Oil: $6 (20% chance to fail)
	• New Belt: $12 (0% chance to fail)
• Event Log (factory_log.csv): Saves every tick, event type (jam_fix or box_complete), station, fix used, cost, success (True/False), and updated balance.
• Cost Breakdown (analyze.py): Filters out just the breakdown rows using pandas, adds up repair costs per station, and saves the bar chart below with matplotlib.

Repair Cost by Station


Tools Used

• Python (Pygame, pandas, matplotlib, csv)
