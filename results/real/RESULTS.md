# Real results (2026-12-29)

Gazebo Classic 11, ROS 2 Humble, TurtleBot3 Burger, turtlebot3_world, 2-core x86 Codespace. Not a Raspberry Pi 4.

| condition | drives | reached goal | mean time, s | min lidar dist, m |
|---|---|---|---|---|
| static | 80 | 78 | 31.4 | 0.288 |
| unmapped obstacle | 80 | 68 | 38.0 | 0.169 |

Mean CPU of Nav2 processes (percent of one core): DWB about 44, RPP about 40.
Time and distance are means over successful drives. Raw data: main1_raw.csv, main2_raw.csv. Reproduce: bash run_real.sh main1 and main2.
