# ROS 2 + TurtleBot3: Topics, Services, SLAM and Navigation

Work from a three-stage ROS 2 robotics assignment series, covering ROS 2 basics up to autonomous navigation with TurtleBot3 in Gazebo.

| Stage | Topic | What's here |
|---|---|---|
| 1 | Topics (publish/subscribe) | `distance_calculator`: subscribes to the turtlesim pose and publishes the turtle's distance from the origin |
| 2 | Services | `move_service`: a service that drives the robot forward for a requested number of seconds |
| 3 | SLAM + autonomous navigation | Map of the TurtleBot3 world built with Cartographer, then navigation with Nav2 (AMCL + planners + costmaps) |

**Environment:** Ubuntu 20.04, ROS 2 Foxy, Gazebo 11, TurtleBot3 Burger (simulated)

![Nav2 navigating the TurtleBot3 on the saved map](media/navigation.gif)

---

## Repository layout

```
ros2-turtlebot3-basics/
├── ros2_basics/                 # ament_python package (stages 1 and 2)
│   ├── ros2_basics/
│   │   ├── distance_calculator.py
│   │   └── move_service.py
│   ├── package.xml
│   └── setup.py
├── slam_navigation/             # stage 3
│   ├── maps/map.yaml
│   ├── maps/map.pgm
│   └── COMMANDS.md              # exact terminal commands used
└── media/                       # map image and demo recordings
```

## Build

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/Tejal07-30/ros2-turtlebot3-basics.git
cd ~/ros2_ws
colcon build --packages-select ros2_basics
source install/setup.bash
```

---

## Stage 1: Topics

`distance_calculator` subscribes to `/turtle1/pose` (`turtlesim/msg/Pose`), computes √(x² + y²) and publishes it on `/turtle1/distance_from_origin` (`std_msgs/msg/Float32`).

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node
# Terminal 2
ros2 run turtlesim turtle_teleop_key
# Terminal 3
ros2 run ros2_basics distance_calculator
# Terminal 4: watch the output
ros2 topic echo /turtle1/distance_from_origin
```

In turtlesim, the origin (0, 0) is the bottom-left corner of the window. The turtle spawns at about (5.54, 5.54), so the first reading is about 7.8.

## Stage 2: Services

`move_service` offers a `/move_robot` service. The request field `a` is the number of seconds to drive forward. The node publishes `geometry_msgs/Twist` on `/cmd_vel` at 10 Hz until the time is up, then sends a zero velocity to stop.

```bash
# Terminal 1: TurtleBot3 in Gazebo
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
# Terminal 2
ros2 run ros2_basics move_service --ros-args -p use_sim_time:=True
# Terminal 3: drive forward for 3 seconds
ros2 service call /move_robot example_interfaces/srv/AddTwoInts "{a: 3, b: 0}"
```

![Calling /move_robot drives the TurtleBot3 forward in Gazebo](media/move_service.gif)

Design notes:
- The service callback returns straight away, and a timer does the driving. If the callback blocked until the motion finished, the node couldn't process anything else while the robot moved.
- The node uses the ROS clock instead of wall time, so the timing stays correct in simulation.
- `AddTwoInts` is reused to avoid a separate interface package. A custom `MoveForward.srv` with a `float32 duration` field would be the cleaner choice.

## Stage 3: Mapping and autonomous navigation

**Mapping.** I drove the robot around the TurtleBot3 world with keyboard teleop while **Cartographer** built the map from `/scan` (LiDAR) and odometry. I saved the map with `nav2_map_server`:

<img src="media/map.png" alt="Occupancy grid map of the TurtleBot3 world" width="350">

The map is an occupancy grid at 5 cm per pixel. White is free space, black is obstacles (the round pillars and the hexagonal walls), and grey is unknown.

**Navigation.** I launched the **Nav2** stack with the saved map and gave it goals in RViz:
1. **2D Pose Estimate** sets the initial pose, and **AMCL** (a particle filter) tracks the robot's position on the map from there. The green particle cloud in the recording is AMCL.
2. **Nav2 Goal** sets a target. The **global planner** (NavFn, a Dijkstra/A*-style search) plans a path over the **global costmap**. The **controller** (DWB) follows it using the **local costmap**, which is built from live laser scans so the robot can react to nearby obstacles.
3. The coloured halos around obstacles are the costmap **inflation layer**. Cost rises near obstacles, so the planned paths stay clear of the walls.

The exact commands for both parts are in [`slam_navigation/COMMANDS.md`](slam_navigation/COMMANDS.md).

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
    use_sim_time:=True map:=$(pwd)/slam_navigation/maps/map.yaml
```

---