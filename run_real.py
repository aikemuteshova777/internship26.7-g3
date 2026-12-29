#!/usr/bin/env python3
"""Real Nav2 benchmark in Gazebo (ROS 2 Humble). Every number is measured, nothing is generated.

Run it through run_real.sh. Modes:
  test   1 drive (NavFn+DWB)
  main1  4 pairs x 2 profiles x 2 routes x TRIALS
  main2  same pairs and profiles, plus an obstacle that is not on the map
"""
import argparse
import copy
import csv
import json
import math
import os
import signal
import subprocess
import sys
import time

import yaml

OUT = "results/real"
ROUTES = {
    "world_route_1": ((-2.0, -0.5, 0.0), (1.8, 0.8, 1.57)),
    "world_route_2": ((1.8, 0.8, -1.57), (-1.5, 1.2, 3.14)),
}
PLANNERS = {
    "NavFn": {"plugin": "nav2_navfn_planner/NavfnPlanner", "tolerance": 0.25,
              "use_astar": False, "allow_unknown": True},
    "Smac2D": {"plugin": "nav2_smac_planner/SmacPlanner2D", "tolerance": 0.25,
               "downsample_costmap": False, "downsampling_factor": 1, "allow_unknown": True,
               "max_iterations": 1000000, "max_planning_time": 2.0,
               "motion_model_for_search": "MOORE"},
}
RPP = {
    "plugin": "nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController",
    "desired_linear_vel": 0.22, "lookahead_dist": 0.6, "min_lookahead_dist": 0.3,
    "max_lookahead_dist": 0.9, "use_velocity_scaled_lookahead_dist": True,
    "use_regulated_linear_velocity_scaling": True, "transform_tolerance": 0.3,
}
PAIRS = [(p, c) for p in ("NavFn", "Smac2D") for c in ("DWB", "RPP")]
PROFILES = ["default", "tuned"]
NAV2_PROCS = ("controller_server", "planner_server", "bt_navigator", "amcl", "behavior_server",
              "smoother_server", "velocity_smoother", "waypoint_follower", "map_server",
              "lifecycle_manager")
FIELDS = ["map", "route", "planner", "controller", "profile", "condition", "cpus", "trial",
          "status", "success", "time_to_goal_sec", "path_length_m", "min_obstacle_dist_m",
          "mean_cpu_percent", "peak_ram_mb", "planner_plugin", "controller_plugin"]
OBSTACLE_SDF = """<?xml version="1.0"?>
<sdf version="1.6"><model name="unmapped"><static>true</static><link name="l">
<collision name="c"><geometry><cylinder><radius>0.1</radius><length>0.4</length></cylinder></geometry></collision>
<visual name="v"><geometry><cylinder><radius>0.1</radius><length>0.4</length></cylinder></geometry></visual>
</link></model></sdf>
"""


def share(pkg):
    from ament_index_python.packages import get_package_share_directory
    return get_package_share_directory(pkg)


def make_params(planner, controller, profile):
    """Write a Nav2 parameter file for exactly this pair and profile."""
    with open(os.path.join(share("nav2_bringup"), "params", "nav2_params.yaml")) as f:
        cfg = yaml.safe_load(f)
    server = cfg["controller_server"]["ros__parameters"]
    if controller == "RPP":
        server["FollowPath"] = copy.deepcopy(RPP)
    else:
        server["FollowPath"].update(max_vel_x=0.22, max_speed_xy=0.22, max_vel_theta=1.0, sim_time=1.7)
    cfg["planner_server"]["ros__parameters"]["GridBased"] = copy.deepcopy(PLANNERS[planner])
    for name in ("local_costmap", "global_costmap"):
        cfg[name][name]["ros__parameters"]["robot_radius"] = 0.105
    if profile == "tuned":
        server["controller_frequency"] = 10.0
        local = cfg["local_costmap"]["local_costmap"]["ros__parameters"]
        local.update(update_frequency=3.0, publish_frequency=1.0)
        if controller == "DWB":
            server["FollowPath"].update(vx_samples=10, vtheta_samples=15)
    path = f"{OUT}/params/{planner}_{controller}_{profile}.yaml"
    with open(path, "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)
    return os.path.abspath(path)


def launch(cmd, log):
    return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)


def stop(procs):
    for p in reversed(procs):
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    subprocess.run("pkill -9 gzserver", shell=True)
    time.sleep(5)


def drive(job):
    """Send one goal and measure it. Runs as a child process so a hang can be killed."""
    import psutil
    import rclpy
    from geometry_msgs.msg import PoseStamped
    from nav_msgs.msg import Odometry
    from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import LaserScan

    rclpy.init()
    sim = [Parameter("use_sim_time", Parameter.Type.BOOL, True)]
    node = rclpy.create_node("monitor", parameter_overrides=sim)
    data = {"last": None, "length": 0.0, "clear": float("inf"), "on": False}

    def on_odom(m):
        p = (m.pose.pose.position.x, m.pose.pose.position.y)
        if data["on"] and data["last"]:
            data["length"] += math.dist(p, data["last"])
        data["last"] = p

    def on_scan(m):
        ranges = [r for r in m.ranges if m.range_min < r < m.range_max]
        if data["on"] and ranges:
            data["clear"] = min(data["clear"], min(ranges))

    node.create_subscription(Odometry, "/odom", on_odom, 10)
    node.create_subscription(LaserScan, "/scan", on_scan, qos_profile_sensor_data)

    import threading
    from rclpy.executors import SingleThreadedExecutor
    from rcl_interfaces.srv import GetParameters
    listener = SingleThreadedExecutor()
    listener.add_node(node)
    threading.Thread(target=listener.spin, daemon=True).start()

    nav = BasicNavigator()
    nav.set_parameters(sim)

    def pose(x, y, yaw):
        p = PoseStamped()
        p.header.frame_id = "map"
        p.pose.position.x, p.pose.position.y = x, y
        p.pose.orientation.z, p.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        return p

    start, goal = ROUTES[job["route"]]
    nav.setInitialPose(pose(*start))
    nav.waitUntilNav2Active()
    time.sleep(3)

    def plugin(server, key):
        client = node.create_client(GetParameters, server + "/get_parameters")
        if not client.wait_for_service(timeout_sec=20):
            raise RuntimeError("no parameters from " + server)
        future = client.call_async(GetParameters.Request(names=[key]))
        end = time.time() + 20
        while not future.done() and time.time() < end:
            time.sleep(0.05)
        return future.result().values[0].string_value

    used_planner = plugin("/planner_server", "GridBased.plugin")
    used_controller = plugin("/controller_server", "FollowPath.plugin")

    procs = []
    for p in psutil.process_iter(["cmdline"]):
        line = p.info["cmdline"] or []
        if line and os.path.basename(line[0]) in NAV2_PROCS:
            p.cpu_percent(None)
            procs.append(p)
    if not procs:
        raise RuntimeError("Nav2 processes not found, CPU cannot be measured")

    cpu, ram = [], []
    while node.get_clock().now().nanoseconds == 0:
        time.sleep(0.1)
    data["on"] = True
    t0 = node.get_clock().now().nanoseconds
    wall0 = last_sample = time.time()
    if not nav.goToPose(pose(*goal)) and nav.result_future is None:
        raise RuntimeError("goal rejected")
    timed_out = False
    while not nav.isTaskComplete():
        time.sleep(0.02)
        if time.time() - last_sample >= 0.5:
            last_sample = time.time()
            alive = [p for p in procs if p.is_running()]
            cpu.append(sum(p.cpu_percent(None) for p in alive))
            ram.append(sum(p.memory_info().rss for p in alive) / 1048576)
        elapsed = (node.get_clock().now().nanoseconds - t0) / 1e9
        if not timed_out and (elapsed > 120 or time.time() - wall0 > 400):
            nav.cancelTask()
            timed_out = True
    elapsed = (node.get_clock().now().nanoseconds - t0) / 1e9
    ok = not timed_out and nav.getResult() == TaskResult.SUCCEEDED
    result = {
        "status": "OK" if ok else ("TIMEOUT" if timed_out else "FAILED"),
        "success": int(ok),
        "time_to_goal_sec": round(elapsed, 2),
        "path_length_m": round(data["length"], 2),
        "min_obstacle_dist_m": round(data["clear"], 3) if math.isfinite(data["clear"]) else "",
        "mean_cpu_percent": round(sum(cpu) / len(cpu), 1) if cpu else "",
        "peak_ram_mb": round(max(ram), 1) if ram else "",
        "planner_plugin": used_planner,
        "controller_plugin": used_controller,
    }
    print("RESULT " + json.dumps(result), flush=True)


def trial(job):
    """Fresh Gazebo + Nav2 for every drive, so the robot always starts from the same place."""
    tag = "_".join(str(job[k]) for k in ("condition", "planner", "controller", "profile", "route", "trial", "cpus"))
    params = make_params(job["planner"], job["controller"], job["profile"])
    start = ROUTES[job["route"]][0]
    world = os.path.join(share("turtlebot3_gazebo"), "worlds", "turtlebot3_world.world")
    nav_map = os.path.join(share("turtlebot3_navigation2"), "map", "map.yaml")
    procs, result = [], {"status": "STARTUP_FAIL"}
    with open(f"{OUT}/logs/{tag}.log", "w") as log:
        try:
            procs.append(launch(["ros2", "launch", "gazebo_ros", "gzserver.launch.py", f"world:={world}"], log))
            time.sleep(10)
            procs.append(launch(["ros2", "launch", "turtlebot3_gazebo", "robot_state_publisher.launch.py",
                                 "use_sim_time:=true"], log))
            procs.append(launch(["ros2", "launch", "turtlebot3_gazebo", "spawn_turtlebot3.launch.py",
                                 f"x_pose:={start[0]}", f"y_pose:={start[1]}"], log))
            time.sleep(8)
            if job["condition"] == "unmapped_obstacle":
                sdf = os.path.abspath(f"{OUT}/params/obstacle.sdf")
                with open(sdf, "w") as f:
                    f.write(OBSTACLE_SDF)
                subprocess.run(["ros2", "run", "gazebo_ros", "spawn_entity.py", "-entity", "unmapped",
                                "-file", sdf, "-x", "0.55", "-y", "0.55", "-z", "0.2"],
                               stdout=log, stderr=log, timeout=60, check=True)
            procs.append(launch(["ros2", "launch", "nav2_bringup", "bringup_launch.py", f"map:={nav_map}",
                                 f"params_file:={params}", "use_sim_time:=True", "autostart:=True",
                                 "use_composition:=False"], log))
            time.sleep(12)
            child = subprocess.run([sys.executable, os.path.abspath(__file__), "--drive", json.dumps(job)],
                                   capture_output=True, text=True, timeout=600)
            log.write(child.stdout + child.stderr)
            for line in child.stdout.splitlines():
                if line.startswith("RESULT "):
                    result = json.loads(line[7:])
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
            log.write(f"\n{error}\n")
        finally:
            stop(procs)
    return result


def export_long(raw, target, condition):
    """Same columns as the old main_1/main_2 (seed = trial number). Failed starts are left out."""
    metrics = FIELDS[9:15]
    with open(raw) as f, open(target, "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["task", "model", "metric", "value", "seed"])
        for r in csv.DictReader(f):
            if r["condition"] != condition or r["status"] == "STARTUP_FAIL":
                continue
            task = f"{r['map']}:{r['route']}:{condition}_cpus{r['cpus']}:{r['profile']}"
            for m in metrics:
                if r[m] != "":
                    w.writerow([task, f"{r['planner']}+{r['controller']}", m, r[m], r["trial"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", nargs="?", choices=["test", "main1", "main2"])
    ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("--drive")
    args = ap.parse_args()
    if args.drive:
        return drive(json.loads(args.drive))
    if not args.mode:
        ap.error("choose test, main1 or main2")

    os.makedirs(f"{OUT}/params", exist_ok=True)
    os.makedirs(f"{OUT}/logs", exist_ok=True)
    cpus = os.environ.get("BENCH_CPUS", "2")
    condition = "unmapped_obstacle" if args.mode == "main2" else "static"
    raw = f"{OUT}/{args.mode}_raw.csv"

    jobs = [{"map": "turtlebot3_world", "route": route, "planner": p, "controller": c, "profile": prof,
             "condition": condition, "cpus": cpus, "trial": n}
            for n in range(1, args.trials + 1) for route in ROUTES for p, c in PAIRS for prof in PROFILES]
    if args.mode == "test":
        jobs = jobs[:1]

    done = set()
    if os.path.exists(raw) and args.mode != "test":
        with open(raw) as f:
            done = {(r["route"], r["planner"], r["controller"], r["profile"], r["cpus"], r["trial"])
                    for r in csv.DictReader(f) if r["status"] != "STARTUP_FAIL"}
    new_file = args.mode == "test" or not os.path.exists(raw)
    with open(raw, "w" if new_file else "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for i, job in enumerate(jobs, 1):
            key = (job["route"], job["planner"], job["controller"], job["profile"], cpus, str(job["trial"]))
            if key in done:
                continue
            print(f"[{i}/{len(jobs)}] {job['planner']}+{job['controller']} {job['profile']} "
                  f"{job['route']} trial {job['trial']}", flush=True)
            row = {**job, **trial(job)}
            writer.writerow(row)
            f.flush()
            print("   ->", row["status"], row.get("time_to_goal_sec", ""), "s", flush=True)

    if args.mode != "test":
        target = f"{OUT}/{'main_1' if args.mode == 'main1' else 'main_2'}.csv"
        export_long(raw, target, condition)
        print("saved", raw, "and", target)


if __name__ == "__main__":
    main()
