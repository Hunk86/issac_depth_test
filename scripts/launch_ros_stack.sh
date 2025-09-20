#!/bin/bash
# Helper to source workspace and launch ROS 2 navigation stack
set -euo pipefail
WS_DIR="${WS_DIR:-$HOME/isaac_vision_ws}"

if [ ! -f "$WS_DIR/install/setup.bash" ]; then
  echo "Workspace not built or install/setup.bash missing in $WS_DIR"
  echo "Run the setup script to build the workspace first."
  exit 1
fi

if [ -f /opt/ros/jazzy/setup.bash ]; then
  source /opt/ros/jazzy/setup.bash
else
  echo "Warning: /opt/ros/jazzy/setup.bash not found. Make sure ROS 2 Jazzy is installed or adjust this script."
fi
source "$WS_DIR/install/setup.bash"

# Launch the master vision navigation launch
ros2 launch my_robot_nav vision_nav_isaac_sim.launch.py
