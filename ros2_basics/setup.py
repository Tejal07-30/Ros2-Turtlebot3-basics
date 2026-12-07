from setuptools import setup

package_name = 'ros2_basics'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Tejal Goyal',
    description='ROS 2 topic and service examples with turtlesim and TurtleBot3',
    license='MIT',
    entry_points={
        'console_scripts': [
            'distance_calculator = ros2_basics.distance_calculator:main',
            'move_service = ros2_basics.move_service:main',
        ],
    },
)
