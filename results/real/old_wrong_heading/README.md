# Earlier run: wrong start heading on world_route_2

These 160 drives were measured in Gazebo, but the script told localisation that the
robot started with heading -1.57 rad on `world_route_2`, while the simulator always
spawns it with heading 0. The 80 drives on that route are therefore affected.
The 80 drives on `world_route_1` had matching headings.

Kept for reference only. Current results are in the folder above.
