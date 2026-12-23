import os
from pathlib import Path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import TextSubstitution

from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, AndSubstitution, EqualsSubstitution, NotEqualsSubstitution, PathJoinSubstitution


# def bringup_path(component, name):
#     return PathJoinSubstitution(
#         FindPackageShare("bringup"),
#         component,
#         name
#     )


def rviz_components():
    rviz_arg = DeclareLaunchArgument("rviz", default_value="false")
    # rviz_config_arg = DeclareLaunchArgument("rviz_config", default_value="")
    rviz_config = "diff_drive_chatgpt.rviz"
    return [
        rviz_arg,
        Node(
            package="rviz2",
            executable="rviz2",
            condition=IfCondition(LaunchConfiguration("rviz")),
            arguments=["-d", PathJoinSubstitution([
                FindPackageShare("bringup"),
                "config",
                rviz_config
            ])]
        ),

    ]

    # An alternative approach is to use OpaqueFunction
    # components = [
    #     rviz_arg,
    #     # rviz_config_arg,
    #     Node(
    #         package="rviz2",
    #         executable="rviz2",
    #         condition=IfCondition(
    #             AndSubstitution(
    #                 LaunchConfiguration("rviz"),
    #                 EqualsSubstitution(LaunchConfiguration("rviz_config"), "")
    #             )),
    #         arguments=[]
    #     ),
    #     Node(
    #         package="rviz2",
    #         executable="rviz2",
    #         condition=IfCondition(
    #             AndSubstitution(
    #                 LaunchConfiguration("rviz"),
    #                 NotEqualsSubstitution(LaunchConfiguration("rviz_config"), "")
    #             )),
    #         arguments=["-d", PathJoinSubstitution([
    #             FindPackageShare("bringup"),
    #             "config",
    #             # LaunchConfiguration("rviz_config")
    #             rviz_config
    #         ])]
    #     ),
    # ]
    return components


def robot_state_publisher():
    # model_file = Path(get_package_share_directory("bringup")) / "model" / "differential_drive_chatgpt_v4.urdf"
    model_file = Path(get_package_share_directory("bringup")) / "model" / "differential_drive_gemini.urdf"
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
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("ros_gz_sim"),
                "launch",
                "gz_sim.launch.py")),

        launch_arguments={
            "gz_args": "-r shapes.sdf",
        }.items(),
    )


def generate_launch_description():

    return LaunchDescription([
        # Step 1: Check models in rviz
        *(rviz_components()),
        robot_state_publisher(),
        joint_state_publisher_gui(),


        # Step 2: Check models in gazebo
        gazebo_sim(),
        # Node(
        #     output='screen',
        #     emulate_tty=True,
        #     package='cpp_package_with_executables',
        #     executable='client_node',
        #     name='demo_client_node',
        #     parameters=[]
        # ),
    ])