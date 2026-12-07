#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context, *args, **kwargs):

    package_share_dir = get_package_share_directory('serial_link_velocity_control')

    model = LaunchConfiguration('model').perform(context)

    scene_map = {
        'iiwa14': os.path.join(package_share_dir, 'model/iiwa14/scene.xml'),
        'sawyer': os.path.join(package_share_dir, 'model/sawyer/scene.xml'),
        'panda' : os.path.join(package_share_dir, 'model/panda/scene.xml'),
        'ur10e' : os.path.join(package_share_dir, 'model/ur10e/scene.xml')
    }
    
    scene = scene_map[model]
    
    mujoco = Node(
        package    = "mujoco_ros2",
        executable = "mujoco_node",
        output     = "screen",
        arguments  = [scene],
        parameters = [{"joint_state_topic_name"   : "joint_states"},
                      {"joint_command_topic_name" : "joint_commands"},
                      {"control_mode"             : "VELOCITY"},
                      {"simulation_frequency"     : 1000},
                      {"visualisation_frequency"  : 20},
                      {"camera_focal_point"       : [0.0, 0.0, 0.5]},
                      {"camera_distance"          : 2.5},
                      {"camera_azimuth"           : 135.0},
                      {"camera_elevation"         : -35.0},
                      {"camera_orthographic"      : True}
        ]
    )

    return [mujoco]

def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'model',
            default_value = 'iiwa14',
            description = 'Name of robot in the model folder containing scene.xml file'
        ),
        OpaqueFunction(function=launch_setup)
    ])

