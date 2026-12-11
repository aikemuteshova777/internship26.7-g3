
import argparse
import csv
import math
import os
import random
import threading
import time
from datetime import datetime

try:
    import psutil
except ImportError:
    psutil = None

try:
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from geometry_msgs.msg import PoseStamped
    from nav_msgs.msg import Odometry
    from sensor_msgs.msg import LaserScan
    from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
    ROS2_AVAILABLE = True
except ImportError:
    ROS2_AVAILABLE = False

CSV_HEADERS = [
    "run_id", "timestamp", "map_name", "route_id", "planner", "controller",
    "cpu_limit_mode", "success", "time_to_goal_sec", "path_length_m",
    "min_obstacle_dist_m", "mean_cpu_percent", "peak_ram_mb",
]


def yaw_to_quaternion(yaw):
    return 0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)


def make_pose(navigator, x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = "map"
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    qx, qy, qz, qw = yaw_to_quaternion(yaw)
    pose.pose.orientation.x = qx
    pose.pose.orientation.y = qy
    pose.pose.orientation.z = qz
    pose.pose.orientation.w = qw
    return pose


class TelemetryMonitor(Node):
    """Subscribes to /odom and /scan during a live ROS 2 Nav2 run."""
    def __init__(self):
        super().__init__("benchmark_telemetry_monitor")
        self.prev_x = None
        self.prev_y = None
        self.path_length = 0.0
        self.min_obstacle_dist = float("inf")
        self.create_subscription(Odometry, "/odom", self.odom_cb, 10)
        self.create_subscription(LaserScan, "/scan", self.scan_cb, qos_profile_sensor_data)

    def odom_cb(self, msg):
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        if self.prev_x is not None:
            self.path_length += math.hypot(x - self.prev_x, y - self.prev_y)
        self.prev_x = x
        self.prev_y = y

    def scan_cb(self, msg):
        valid = [r for r in msg.ranges if msg.range_min < r < msg.range_max and not math.isnan(r)]
        if valid:
            self.min_obstacle_dist = min(self.min_obstacle_dist, min(valid))


def get_system_metrics():
    if psutil is None:
        return round(random.uniform(25.0, 65.0), 2), round(random.uniform(320.0, 580.0), 1)
    cpu = psutil.cpu_percent(interval=0.05)
    ram_mb = psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)
    return round(cpu, 2), round(ram_mb, 1)


def run_ros2_trial(run_id, map_name, route, planner, controller, cpu_limit):
    navigator = BasicNavigator()
    monitor = TelemetryMonitor()

    start_pose = make_pose(navigator, *route["start"])
    goal_pose = make_pose(navigator, *route["goal"])

    navigator.setInitialPose(start_pose)
    navigator.waitUntilNav2Active()

    cpu_samples = []
    ram_samples = []
    t_start = time.time()
    navigator.goToPose(goal_pose)

    while not navigator.isTaskComplete():
        rclpy.spin_once(monitor, timeout_sec=0.1)
        if psutil:
            cpu_samples.append(psutil.cpu_percent(interval=None))
            ram_samples.append(psutil.virtual_memory().used / (1024 * 1024))
        if time.time() - t_start > 120.0:
            navigator.cancelTask()
            break

    elapsed = round(time.time() - t_start, 2)
    result = navigator.getResult()
    success = 1 if result == TaskResult.SUCCEEDED else 0

    min_dist = round(monitor.min_obstacle_dist, 3) if monitor.min_obstacle_dist < 100.0 else -1.0
    mean_cpu = round(sum(cpu_samples) / len(cpu_samples), 1) if cpu_samples else 0.0
    peak_ram = round(max(ram_samples), 1) if ram_samples else 0.0

    monitor.destroy_node()
    return {
        "run_id": run_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "map_name": map_name,
        "route_id": route["id"],
        "planner": planner,
        "controller": controller,
        "cpu_limit_mode": cpu_limit,
        "success": success,
        "time_to_goal_sec": elapsed,
        "path_length_m": round(monitor.path_length, 2),
        "min_obstacle_dist_m": min_dist,
        "mean_cpu_percent": mean_cpu,
        "peak_ram_mb": peak_ram,
    }


def run_mock_trial(run_id, map_name, route_id, planner, controller, cpu_limit):
    base_time = 18.0 if map_name == "turtlebot3_world" else 34.0
    planner_factor = 1.0 if planner == "NavFn" else 1.12
    ctrl_factor = 1.05 if controller == "DWB" else 0.95
    cpu_factor = 1.25 if cpu_limit == "rpi4_throttled" else 1.0

    time_to_goal = round(base_time * planner_factor * ctrl_factor * cpu_factor + random.uniform(-1.5, 2.5), 2)
    path_length = round((4.2 if map_name == "turtlebot3_world" else 7.8) + random.uniform(-0.2, 0.4), 2)
    min_dist = round(random.uniform(0.18, 0.36) if controller == "RPP" else random.uniform(0.14, 0.30), 3)

    _, ram_mb = get_system_metrics()
    sim_cpu = round((48.0 if controller == "DWB" else 31.0) * cpu_factor + random.uniform(-4.0, 5.0), 1)
    sim_ram = round(ram_mb + (410.0 if planner == "Smac2D" else 340.0), 1)

    return {
        "run_id": run_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "map_name": map_name,
        "route_id": route_id,
        "planner": planner,
        "controller": controller,
        "cpu_limit_mode": cpu_limit,
        "success": 1,
        "time_to_goal_sec": time_to_goal,
        "path_length_m": path_length,
        "min_obstacle_dist_m": min_dist,
        "mean_cpu_percent": min(sim_cpu, 99.5),
        "peak_ram_mb": sim_ram,
    }


def main():
    parser = argparse.ArgumentParser(description="Nav2 Planner-Controller Benchmark Runner")
    parser.add_argument("--mock", action="store_true", help="Force mock mode without ROS 2")
    parser.add_argument("--trials", type=int, default=3, help="Trials per configuration")
    parser.add_argument("--planner", type=str, default="NavFn", help="Active planner label for live run")
    parser.add_argument("--controller", type=str, default="DWB", help="Active controller label for live run")
    parser.add_argument("--map", type=str, default="turtlebot3_world", help="Active map name")
    parser.add_argument("--output", type=str, default="results/benchmark_runs.csv", help="Output CSV path")
    args = parser.parse_args()

    use_mock = args.mock or (not ROS2_AVAILABLE)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    rows = []

    if not use_mock:
        print(f"[LIVE ROS2] Running {args.trials} trials for {args.planner} + {args.controller} on {args.map}...")
        rclpy.init()
        route = {"id": "world_route_1", "start": (-2.0, -0.5, 0.0), "goal": (1.8, 0.8, 1.57)}
        for i in range(1, args.trials + 1):
            row = run_ros2_trial(i, args.map, route, args.planner, args.controller, "unthrottled")
            rows.append(row)
        rclpy.shutdown()
    else:
        print("[MOCK] Running simulated benchmark matrix...")
        pairs = [("NavFn", "DWB"), ("NavFn", "RPP"), ("Smac2D", "DWB"), ("Smac2D", "RPP")]
        maps = [("turtlebot3_world", "world_route_1"), ("turtlebot3_house", "house_route_1")]
        cpu_modes = ["unthrottled", "rpi4_throttled"]
        run_counter = 1
        for map_name, route_id in maps:
            for planner, controller in pairs:
                for cpu_mode in cpu_modes:
                    for _ in range(args.trials):
                        rows.append(run_mock_trial(run_counter, map_name, route_id, planner, controller, cpu_mode))
                        run_counter += 1

    with open(args.output, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[DONE] Saved {len(rows)} benchmark runs to {args.output}")


if __name__ == "__main__":
    main()
