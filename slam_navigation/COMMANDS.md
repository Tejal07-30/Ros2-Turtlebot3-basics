# Stage 3: Commands used

first command :
```bash
source /opt/ros/foxy/setup.bash
export TURTLEBOT3_MODEL=burger
```

## Mapping

| Terminal | Command |
|---|---|
| 1 | `ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py` |
| 2 | `ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True` |
| 3 | `ros2 run turtlebot3_teleop teleop_keyboard` |

I drove the robot around the world with the keyboard while Cartographer built the map in RViz. Then I saved it:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/map --ros-args -p use_sim_time:=True
```

## Navigation

| Terminal | Command |
|---|---|
| 1 | `ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py` |
| 2 | `ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=<path>/maps/map.yaml` |

Steps in RViz:
1. **2D Pose Estimate**: set the robot's initial position on the map.
2. **Nav2 Goal**: click a target location.
3. The robot plans a path and drives to the goal on its own.
