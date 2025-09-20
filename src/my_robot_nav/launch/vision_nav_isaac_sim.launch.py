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
        # Add Nav2 launch here as needed
    ])
