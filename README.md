# 🏎️ Serial Link Velocity Control

This repository demonstrates the `SerialLinkVelocity` control class in [RobotLibrary](https://github.com/woolfrey/software_robot_library) using [ROS 2 action servers](https://github.com/woolfrey/server_serial_link). It features:

- Joint trajetory tracking.
- Resolved motion rate control (Cartesian control of the robot endpoint).
- Autonomous redundancy resolution.
- Singularity avoidance with via a control barrier function.

There are four simulated robots in [MuJoCo](https://mujoco.org/) using my [ROS 2 MuJoCo bridge](https://github.com/woolfrey/mujoco_ros2). The repository can also be adapted to control a real robot, provided an accurate dynamic model is available in its URDF and the appropriate hardware interface is implemented.

<p align="center">
    <img src="doc/iiwa14.gif" height="200" width="auto" loading="lazy"/>
    <img src="doc/panda.gif"  height="200" width="auto" loading="lazy"/>
    <img src="doc/ur10e.gif"  height="200" width="auto" loading="lazy"/>
    <img src="doc/sawyer.gif" height="200" width="auto" loading="lazy"/>
</p>

The diagram below illustrates the basic components:

```mermaid
flowchart TB

%% Definitions

library[Robot <br> Library]
server[Action <br> Server]
client[Action <br> Client]
robot[Robot]

%% Relationships

library --->|algorithms| server
client ---> |coordination| server
server ---> |joint <br> velocities| robot

```

#### 🧭 Navigation
- [Overview](#-overview)
- [Installation](#-installation)
- [Usage](#-usage)
- [Details](#-details)
- [License](#-license)

## 🌐 Overview

There are three main demonstrations in this repository:

1. Trajectory tracking in both joint and Cartesian space.
2. Following a transform with the robot endpoint.
3. Controlling the endpoint with a joystick.

### Trajectory Tracking

This demo uses the `TrackJointTrajectory` and `TrackCartesianTrajectory` actions defined in the [interface repository](https://github.com/woolfrey/interface_serial_link). YAML files in `config/` define joint waypoints and Cartesian wayposes. These are loaded at runtime to generate a dictionary of available commands.

Entering a command in the terminal sends the corresponding goal to the action server, which computes feedback control in real time.

Upon completion, a statistical summary of the tracking performance is printed.

<p align="center">
    <img src="doc/track_trajectory.gif" width="600" height="auto" loading="lazy" />
</p>

#### Joint Trajectory Tracking

A trajectory class generates a cubic spline using the waypoints defined in `config/<robot_model>/joint_configurations.yaml`. The action server queries the desired state and passes it to the controller, which computes the required joint torques.

#### Cartesian Trajectory Tracking

A trajectory class generates a _Cartesian_ spline using wayposes defined in `config/<robot_model>/endpoint_poses.yaml`. It generates the desired pose, twist, and acceleration of the robot endpoint. The controller uses these to compute feedback control and optimise the joint torques.

### Following a Transform

This demo uses the `FollowTransform` action defined in the [interface repository](https://github.com/woolfrey/interface_serial_link). A custom node (also defined in the interface repository) publishes an interactive transform marker that can be moved around in RViz. The controller computes closed-loop feedback control to follow it.

This demo also uses the `TrackJointTrajectory` action to move the robot between its `home` and `ready` configurations as defined in `config/<robot_model>/joint_configurations.yaml`.

<p align="center">
    <img src="doc/follow_transform.gif" width="600" height="auto" loading="lazy" />
</p>

### Following a Twist

This demo uses the `FollowTwist` action defined in the [interface repository](https://github.com/woolfrey/interface_serial_link). A custom node (also defined in the interface repository) subscribes to joystick inputs from a game controller. It converts these values in to a Cartesian velocity vector (known as a twist), and publishes this over the ROS2 network.

The action server reads this twist and converts it to the joint velocities for the robot to execute the motion.

<p align="center">
    <img src="doc/follow_twist.gif" width="600" height="auto" loading="lazy" />
</p>

## 💾 Installation

After installation, your workspace should have the following structure:

```
workspace/
    ├── software_robot_library/
    └── ros2/
        ├── client_serial_link/
        ├── control_serial_link_velocity/
        ├── interface_serial_link/
        ├── mujoco_ros2/
        └── server_serial_link/
```

### 1. Install RobotLibrary

1.1 Navigate to the root of your workspace and clone the `RobotLibrary` repository:

```bash
git clone https://github.com/Woolfrey/software_robot_library.git
```

1.2 Navigate into the repository and install it:

```bash
cd software_robot_library
cmake -B build -DROBOT_LIBRARY_BUILD=SerialLink
cmake --build build -j$(nproc)
sudo cmake --install build
```

### 2. Clone and build ROS 2 repositories

2.1 Navigate back to the root of the workspace and make another directory for the ROS 2 packages:

```bash
cd ..
mkdir ros2 && cd ros2
```

2.2 Clone the repositories:

```bash
git clone https://github.com/Woolfrey/control_serial_link_velocity.git
git clone https://github.com/Woolfrey/client_serial_link.git
git clone https://github.com/Woolfrey/interface_serial_link.git
git clone https://github.com/Woolfrey/server_serial_link.git
git clone https://github.com/Woolfrey/mujoco_ros2.git # OPTIONAL
```

- `client_serial_link` contains the action client which is used to coordinate the robot,
- `interface_serial_link` defines custom actions and messages required by both the client and server, and
- `server_serial_link` uses the control and trajectory generation classes in `RobotLibrary`.

The `mujoco_ros2` package isn't necessary if you wish to modify this repository to control your own real or simulated robot.

2.3 Build the ROS 2 packages simultaneously:

```bash
colcon build
source install/setup.bash
```

2.4 Check the installation worked by typing:

```bash
ros2 pkg list
```

into the terminal. The output should include the following packages (`mujoco_ros2` is optional):

```
mujoco_ros2
...
serial_link_action_client
serial_link_action_server
serial_link_interfaces
serial_link_velocity_control
```

### Repository layout

The package is organised as follows:

```
control_serial_link_torque/
    ├── CITATION.cff
    ├── CMakeLists.txt
    ├── config/                             # Control parameters and joint/Cartesian commands
    ├── doc/
    ├── launch/                             # Launch files
    ├── launch_follow_transform.sh          # Bash script for launching client & server
    ├── launch_follow_twist.sh              # Bash script for launching client & server    
    ├── launch_trajectory_tracking.sh       # Bash script for launching client & server
    ├── LICENSE
    ├── model/                              # URDF and XML files for different robots
    ├── package.xml
    ├── README.md
    ├── rviz/                               # RViz configuration files for different scenarios
    └── src/
        └── joint_command_relay.cpp         # For sending commands to the mujoco_ros2 package
```

- In the `config/` folder you can modify control parameters, or the predefined trajectories for moving the robot around.
- The `launch/` folder contains the launch files where you can modify the topic names for robot joint states, or publishing commands, etc.
- The `model/` folder contains the URDF files for specific robots (required by `RobotLibrary`), and the MuJoCo XML files for the simulation.

## ▶️ Usage

Before running the demonstrations, source `install/setup.bash` from the ROS 2 workspace in each new terminal. Run the demonstration scripts from the `control_serial_link_torque/` repository.

### The ROS 2 MuJoCo package

If you are simulating the robot, first launch MuJoCo:

```bash
ros2 launch serial_link_torque_control mujoco.py model:=<robot>
```

Replace `<robot>` with one of the following:

- `iiwa14` (default),
- `panda`,
- `sawyer`, or
- `ur10e`.

The MuJoCo ROS 2 package has a node that publishes the joint state topic (`sensor_msgs/msg/JointState`) that is needed to compute the feedback control. Without it, the action server will not run.

### Trajectory Tracking

Run the following bash script to launch the trajectory tracking demo:

```bash
./launch_trajectory_tracking.sh <robot>
```

This will:
1. Launch the action server in a separate terminal,
2. Wait 1 second, then
3. Launch the action client in the current terminal.

If you enter `options` in the terminal you should see the list of actions loaded from the YAML files in `config/<robot>/`:

```
[INFO] [1796520949.630507177] [serial_link_client]: Enter a command. Type 'options' to a see a list. Press Enter to cancel.
options
[INFO] [1796520953.397805490] [serial_link_client]: Available joint commands:
[INFO] [1796520953.397840064] [serial_link_client]: - home
[INFO] [1796520953.397845395] [serial_link_client]: - multi
[INFO] [1796520953.397849845] [serial_link_client]: - ready
[INFO] [1796520953.397853805] [serial_link_client]: Available Cartesian commands:
[INFO] [1796520953.397858171] [serial_link_client]: - aft
[INFO] [1796520953.397863583] [serial_link_client]: - down
[INFO] [1796520953.397868754] [serial_link_client]: - fore
[INFO] [1796520953.397872650] [serial_link_client]: - left
[INFO] [1796520953.397876849] [serial_link_client]: - right
[INFO] [1796520953.397887895] [serial_link_client]: - round
[INFO] [1796520953.397892028] [serial_link_client]: - up
[INFO] [1796520953.397896806] [serial_link_client]: Enter a command. Type 'options' to a see a list. Press Enter to cancel.
```

Start from the `ready` configuration, then try `up`, `down`, `left`, `right`, `round`, etc.

> [!TIP]
> Press `Enter` to cancel the active action.

### Follow Transform

Run the following script to launch the demonstration:

```bash
./launch_follow_transform.sh <robot>
```

As above, enter `options` to list the available joint trajectories. To use this demonstration:

1. Move the robot to the `ready` configuration by typing it into the client terminal,
2. Move the interactive marker in RViz until it's close to the robot endpoint transform, then
3. Type `follow` to start the controller.

Move the interactive marker in RViz to command the robot endpoint.

### Follow Twist

Run the following script to launch the demonstration:

```bash
./launch_follow_twist.sh <robot>
```

As above, enter `options` to list the available joint trajectories. To use this demonstration:

1. Connect a gamepad to your computer,
1. Move the robot to the `ready` configuration by typing it into the client terminal,
3. Type `follow` to start the controller.

By moving the joystick around, and pressing some buttons, you can control the endpoint of the robot arm.

> [!TIP]
> You can modify the button mappings in the `config/game_controller.yaml` file.

### Configuration

In the `config/` folder are several YAML files that contain parameters which are loaded at runtime.

#### control_parameters.yaml

This file contains two groups of parameters. The first defines the general control parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| cartesian_velocity_gain | multiple | Feedback gain for endpoint velocity error. |
| cartesian_pose_gain | multiple | Feedback gain for endpoint position and orientation error. |
| frequency | 500 | Control and command publication frequency [Hz]. |
| joint_position_gains | multiple | Feedback gains for joint position error. |
| joint_velocity_gains | multiple | Feedback gains for joint velocity error. |
| manipulability_threshold | 0.001 | Manipulability threshold for singularity avoidance. |
| max_joint_acceleration | — | Limits how fast the joints are permitted to accelerate |

The controller uses [quadratic programming (QP)](https://github.com/woolfrey/software_simple_qp) to optimise the joint control subject to motion constraints, joint limits, and singularity avoidance. You can tune the QP solver with the following parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| barrier_reduction_rate | 0.001 | Barrier reduction rate for the interior-point method. |
| initial_barrier_scalar | 500.0 | Initial barrier scalar for the interior-point method. |
| maximum_iterations | 5 | Maximum number of QP solver iterations. Higher values may improve accuracy at the expense of runtime. |
| method | "active set" | QP solver method: "active set" or "interior point". Active set is generally faster. |
| minimum_step_size | 0.001 | Termination threshold for changes in the decision variables. Smaller values may increase runtime. |
| solver_fraction_time | 0.8 | Fraction of the control period allocated to the solver (between 0 and 1). Limits solver runtime to help maintain the control frequency. |

#### tolerances.yaml

These tolerances define the maximum permissible tracking errors and transform timeout before the action server aborts.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| timeout | 0.1 | If the desired transform in the `FollowTransform` action is not published within this time, the action will abort. |
| joint | multiple | The maximum permissible joint position error. |
| pose : position | 0.2 | Maximum position error norm [m] permissible, otherwise the action will abort. |
| pose : orientation | 1.0 | Maximum orientation error [rad] permissible, otherwise the action will abort. |
| twist : linear | 0.5 | Maximum linear velocity error [m/s] permissible, otherwise the action will abort. |
| twist : angular | 1.0 | Maximum angular velocity error [rad/s] permissible, otherwise the action will abort. |

## 🔍 Details

The following diagram illustrates the main modules and the information exchanged between them.

```mermaid
flowchart BT

%% Definitions

subgraph RobotLibrary
    model[Model]
    controller[Controller]
    trajectory[Trajectory <br> Generator]
end

subgraph ROS2[ROS 2]
    server[Action <br> Server]
    client[Action <br> Client]
    updater[Model <br> Updater]
end

robot[Robot]

%% Relationships

client ---> |goal| server  
controller ---> |control <br> algorithms| server
trajectory ---> |reference <br> state| server
server ---> |result| client
server ---> |joint <br> velocity| robot
robot ---> |joint <br> state| updater
updater ---> |updates| model
model ---> |kinematics| controller
```

- The model updater node updates the robot model whenever a new joint state is received, recomputing the forward kinematics and inverse dynamics.
- The controller uses the latest model quantities, including the inertia matrix and Jacobian, to compute feedback control.
- The trajectory classes generate the desired joint or Cartesian states used by the controller.
- The action client sends goals to the action server and coordinates the different actions.
- The action server uses the trajectory and control classes to compute and send the required joint velocities to the robot.

## 📜 License

Licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE) for details.
