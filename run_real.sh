#!/usr/bin/env bash
# Usage (Codespaces terminal, from the repository folder):
#   bash run_real.sh test
#   bash run_real.sh main1
#   bash run_real.sh main2
# Stronger CPU limit:  BENCH_CPUS=1.0 bash run_real.sh main2
set -e
MODE="${1:-test}"
CPUS="${BENCH_CPUS:-2}"
DIR="$(cd "$(dirname "$0")" && pwd)"

# Build the image once (10-20 minutes the first time).
docker image inspect nav2bench >/dev/null 2>&1 || docker build -t nav2bench - <<'EOF'
FROM ros:humble-ros-base
RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-nav2-simple-commander \
    ros-humble-nav2-smac-planner ros-humble-nav2-regulated-pure-pursuit-controller \
    ros-humble-turtlebot3-gazebo ros-humble-turtlebot3-navigation2 ros-humble-gazebo-ros-pkgs \
    python3-psutil python3-yaml procps
EOF

docker run --rm --cpus="$CPUS" --shm-size=1g \
  -e BENCH_CPUS="$CPUS" -e TURTLEBOT3_MODEL=burger -e BENCH_MAP="${BENCH_MAP:-world}" -e BENCH_TAG="${BENCH_TAG:-}" \
  -v "$DIR":/work -w /work nav2bench bash -c '
    source /opt/ros/humble/setup.bash
    source /usr/share/gazebo/setup.sh
    export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:/opt/ros/humble/share/turtlebot3_gazebo/models
    export GAZEBO_MODEL_DATABASE_URI=""
    python3 run_real.py '"$MODE"'
    chmod -R a+rwX results
  '
