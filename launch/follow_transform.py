import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.actions import OpaqueFunction

def launch_setup(context, *args, **kwargs):

    model = LaunchConfiguration('model').perform(context)                                           # Launch argument

    endpoint_map = {
        'iiwa14' : 'link_ee_kuka',
        'panda'  : 'attachment',                                                                    # This is what it's called in the converted .xml file
        'sawyer' : 'right_hand',
        'ur10e'  : 'tip'
    }

    if model not in endpoint_map:
        raise RuntimeError(f"Unknown model '{model}'")

    endpoint_name = endpoint_map[model]                                                             # Get the name of the endpoint from the map

    package_dir = get_package_share_directory('serial_link_velocity_control')

    urdf_path = os.path.join(package_dir, 'model', f'{model}', f'{model}.urdf')

    # Action server(s)
    server = Node(
        package    = 'serial_link_action_server',
        executable = 'follow_transform_server',
        name       = 'follow_transform_server',
        output     = 'screen',
        parameters = [os.path.join(package_dir, 'config', 'control_parameters.yaml')],
        arguments  = [urdf_path,
                      endpoint_name,
                      'joint_command_relay',
                      'joint_states',                                                               # Joint state topic to subscribe to
                      'VELOCITY']
    )

    # Joint command relay (to MuJoCo)
    relay = Node(
        package    = 'serial_link_velocity_control',
        executable = 'joint_command_relay',
        name       = 'joint_command_relay',
        output     = 'screen',
        arguments  = ['joint_command_relay',
                      'joint_command_relay',
                      'joint_commands']
    )

    # Interactive marker
    interactive = Node(
        package    = 'serial_link_interfaces',
        executable = 'interactive_marker',
        name       = 'interactive_marker',
        output     = 'screen'
    )

    # For visualization in RViz
    with open(urdf_path) as file:
        robot_description = file.read()

    robot_state = Node(
        package    = 'robot_state_publisher',
        executable = 'robot_state_publisher',
        name       = 'robot_state_publisher',
        output     = 'screen',
        parameters = [{'robot_description': robot_description}]
    )

    # RViz visualization
    rviz = Node(
        package    = 'rviz2',
        executable = 'rviz2',
        name       = 'rviz2',
        output     = 'screen',
        arguments  = ['-d', os.path.join(package_dir, 'rviz', 'follow_transform.rviz')]           # Installed share directory, not this file's directory
    )

    return [server, relay, robot_state, rviz, interactive]

def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('model', default_value='iiwa14', description='Name of robot model'),
        OpaqueFunction(function=launch_setup)
    ])
