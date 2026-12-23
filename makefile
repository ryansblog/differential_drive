RVIZ ?= true
GAZEBO ?= true


default: exp_ros_and_gazebo

exp_rviz_demo:
	ros2 launch bringup exp_1.launch.py rviz:=${RVIZ}

exp_ros_and_gazebo:
	ros2 launch bringup exp_2_ros_and_gazebo.launch.py rviz:=${RVIZ} gazebo:=${GAZEBO}

gazebo-empty:
	ros2 launch ros_gz_sim gz_sim.launch.py gz_args:="empty.sdf"
