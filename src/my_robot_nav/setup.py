from setuptools import setup

package_name = 'my_robot_nav'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='User',
    maintainer_email='user@example.com',
    description='Custom package for monocular vision navigation in Isaac Sim',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mde_node = my_robot_nav.mde_node:main',
        ],
    },
)
