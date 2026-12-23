import os
from pathlib import Path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, AndSubstitution, EqualsSubstitution, NotEqualsSubstitution, PathJoinSubstitution

###########################################
# High-level Configuration
###########################################

# BRING_UP is the name of **this** package.
BRING_UP = "bringup"

# Rviz Related Configurations
# The rviz config and the drive model need to be consistent.
RVIZ_CONFIG = "diff_drive_gemini.rviz"
DIFF_DRIVE_MODEL_FILE = "differential_drive_gemini.urdf"

# Gazebo Related Configurations
# The world name in the SDF file and the bridge config file need to be consistent.
WORLD_SDF_FILE = "empty.sdf"

def rviz_components():
    rviz_arg = DeclareLaunchArgument("rviz", default_value="false")
    # rviz_config_arg = DeclareLaunchArgument("rviz_config", default_value="")
    return [
        rviz_arg,
        Node(
            package="rviz2",
            executable="rviz2",
            condition=IfCondition(LaunchConfiguration("rviz")),
            arguments=["-d", PathJoinSubstitution([
                FindPackageShare(BRING_UP),
                "config",
                RVIZ_CONFIG

    ])]
        ),

    ]

def robot_state_publisher():
    model_file = Path(get_package_share_directory(BRING_UP)) / "model" / DIFF_DRIVE_MODEL_FILE
    return Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": model_file.read_text()}],
            output="screen",
        )


def joint_state_publisher_gui():
    return Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
    )


def gazebo_sim():
    gazebo_arg = DeclareLaunchArgument("gazebo", default_value="false")

    return [
        gazebo_arg,
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(get_package_share_directory("ros_gz_sim"),"launch","gz_sim.launch.py")),
            condition=IfCondition(LaunchConfiguration("gazebo")),
            launch_arguments={
                "gz_args": f"-r {WORLD_SDF_FILE}",
            }.items(),
        )]

def bridge_node():
    return Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="ros_gz_bridge_node",
        # parameters=[{
        #     "config_file": str(Path(get_package_share_directory(BRING_UP)) / "config" / BRIDGE_CONFIG_FILE)
        # }],
        arguments=[
            '/world/empty/create@ros_gz_interfaces/srv/SpawnEntity',
        ],
        output="screen",
    )

def generate_launch_description():

    return LaunchDescription([
        # Step 1: Check models in rviz
        *(rviz_components()),
        robot_state_publisher(),
        joint_state_publisher_gui(),

        # # Step 2: Check models in gazebo
        *(gazebo_sim()),
        bridge_node(),
    ])