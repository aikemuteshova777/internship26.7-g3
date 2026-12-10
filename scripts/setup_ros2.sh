#!/usr/bin/env bash
set -e

echo "=== [1/4] Adding ROS 2 Humble repository ==="
sudo apt-get update && sudo apt-get install -y curl gnupg lsb-release software-properties-common
sudo add-apt-repository universe -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

echo "=== [2/4] Installing ROS 2 Humble, Nav2, and TurtleBot3 Gazebo ==="
sudo apt-get update
sudo apt-get install -y \
  ros-humble-ros-base \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-nav2-simple-commander \
  ros-humble-turtlebot3 \
  ros-humble-turtlebot3-gazebo \
  ros-humble-gazebo-ros-pkgs \
  python3-psutil python3-pandas python3-matplotlib

echo "=== [3/4] Configuring TurtleBot3 environment ==="
if ! grep -q "TURTLEBOT3_MODEL" ~/.bashrc; then
  echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
  echo "export TURTLEBOT3_MODEL=burger" >> ~/.bashrc
  echo "export GAZEBO_MODEL_PATH=\$GAZEBO_MODEL_PATH:/opt/ros/humble/share/turtlebot3_gazebo/models" >> ~/.bashrc
fi

echo "=== [4/4] Done! Run: source ~/.bashrc ==="
