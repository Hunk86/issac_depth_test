from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='depth_anything_v2_ros2',
            executable='depth_anything_node',
            name='depth_anything_node',
            parameters=[
                {'model_file': 'path/to/video_depth_anything.engine'},
                {'device': 'cuda:0'}
            ],
            remappings=[
                ('image_topic', '/rgb/image_raw'),
                ('depth_image_topic', '/depth/image_raw')
            ]
        ),
        # Local MDE node (placeholder) so we can start a basic node from this package
        Node(
            package='my_robot_nav',
            executable='mde_node',
            name='mde_node',
            parameters=[{}],
            remappings=[
                ('/rgb/image_raw', '/rgb/image_raw'),
                ('/depth/image_raw', '/depth/image_raw')
            ]
        ),
        Node(
            package='isaac_ros_nvblox',
            executable='nvblox_node',
            name='nvblox_node',
            parameters=[{}],
            remappings=[
                ('depth/image', '/depth/image_raw'),
                ('depth/camera_info', '/camera_info'),
                ('color/image', '/rgb/image_raw'),
                ('color/camera_info', '/camera_info')
            ]
        ),
        # RViz for visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', 'install/my_robot_nav/share/my_robot_nav/rviz/nav_view.rviz'],
            output='screen'
        ),
        # Add Nav2 launch here as needed
    ])
