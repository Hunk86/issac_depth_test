#!/bin/bash
# Isaac Sim + ROS 2 monocular vision navigation setup script for Ubuntu (AWS)
# This script installs system deps, prepares a ROS 2 Jazzy (Ubuntu 24.04) workspace and
# installs Isaac Sim for GUI use. It supports using a local tarball or a
# user-provided download URL. It also offers optional VNC/X11 helper steps
# for connecting to the GUI on a remote server.

set -euo pipefail

# ----------------------------
# User-configurable options
# ----------------------------
# Set one of the following environment variables before running the script
# to control which Isaac Sim to install:
# - ISAAC_SIM_TARBALL : path to a local Isaac Sim tar.gz file (preferred)
# - ISAAC_SIM_URL     : direct download URL for an Isaac Sim tar.gz
# - ISAAC_SIM_VERSION : human-readable version tag used to name the install dir

ISAAC_SIM_TARBALL="${ISAAC_SIM_TARBALL:-}"
ISAAC_SIM_URL="${ISAAC_SIM_URL:-}"
ISAAC_SIM_VERSION="${ISAAC_SIM_VERSION:-latest}"
ISAAC_SIM_DIR="$HOME/isaac_sim_${ISAAC_SIM_VERSION}"

# If you want the GUI (default), set RUN_GUI=true. To run headless set to false.
RUN_GUI="${RUN_GUI:-true}"

# Workspace location
WS_DIR="${WS_DIR:-$HOME/isaac_vision_ws}"

# ----------------------------
# Helper functions
# ----------------------------
info(){ echo "[INFO] $*"; }
err(){ echo "[ERROR] $*" >&2; }

install_system_packages(){
    info "Installing system packages (may require sudo)..."
    sudo apt update
    sudo apt install -y \
        python3-pip python3-colcon-common-extensions \
        python3-rosdep python3-vcstool git wget curl build-essential \
        ca-certificates unzip gnupg lsb-release

    # Add ROS 2 Jazzy repository and install core ROS packages for Ubuntu 24.04
    # NOTE: The script uses the local codename; if you run a different Ubuntu version,
    # adjust or follow the ROS 2 Jazzy install instructions.
    sudo apt install -y curl gnupg lsb-release || true
    sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg || true
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/ros2.list
    sudo apt update || true
    # Install ROS 2 Jazzy desktop and Nav2 packages (package names are ros-jazzy-*)
    sudo apt install -y ros-jazzy-desktop ros-jazzy-nav2-bringup \
        ros-jazzy-tf2-msgs ros-jazzy-sensor-msgs ros-jazzy-geometry-msgs ros-jazzy-nav-msgs || true

    # Minimal GUI/X11/VNC tools (optional, installed only if requested later)
}

download_or_extract_isaac(){
    if [ -n "$ISAAC_SIM_TARBALL" ] && [ -f "$ISAAC_SIM_TARBALL" ]; then
        info "Using local Isaac Sim tarball: $ISAAC_SIM_TARBALL"
        mkdir -p "$ISAAC_SIM_DIR"
        tar -xzf "$ISAAC_SIM_TARBALL" -C "$ISAAC_SIM_DIR" --strip-components=1
    elif [ -n "$ISAAC_SIM_URL" ]; then
        info "Downloading Isaac Sim from URL..."
        tmpfile=$(mktemp)
        info "Downloading to $tmpfile"
        wget "$ISAAC_SIM_URL" -O "$tmpfile"
        mkdir -p "$ISAAC_SIM_DIR"
        tar -xzf "$tmpfile" -C "$ISAAC_SIM_DIR" --strip-components=1
        rm "$tmpfile"
    else
        info "No tarball or URL provided. Skipping automatic Isaac Sim download."
        info "Please download Isaac Sim (GUI) from NVIDIA and set ISAAC_SIM_TARBALL or ISAAC_SIM_URL."
        return 1
    fi
}

install_python_deps(){
    info "Installing Python packages for MDE node..."
    python3 -m pip install --upgrade pip
    python3 -m pip install torch torchvision numpy opencv-python || true
    # Note: TensorRT Python wheel installation depends on your CUDA/TensorRT setup and is environment specific.
}

setup_ros_workspace(){
    info "Creating ROS 2 workspace at $WS_DIR"
    mkdir -p "$WS_DIR/src"
    cd "$WS_DIR"
    # Clone placeholders if not already present
    cd src
    if [ ! -d isaac_ros_nvblox ]; then
        git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_nvblox.git || true
    fi
    if [ ! -d slam_toolbox ]; then
        git clone https://github.com/SteveMacenski/slam_toolbox.git || true
    fi
    if [ ! -d depth_anything_v2_ros2 ]; then
        git clone https://github.com/isl-org/depth_anything_v2_ros2.git || true
    fi

    # Copy local custom package if script is run from repository root
    if [ -d "$(pwd)/../../src/my_robot_nav" ]; then
        info "Copying local my_robot_nav package into workspace"
        cp -r "$(pwd)/../../src/my_robot_nav" "$WS_DIR/src/" || true
    else
        info "Local my_robot_nav not found at expected path; make sure to copy it into $WS_DIR/src"
    fi

    cd "$WS_DIR"
    # Source ROS 2 Jazzy if available
    if [ -f /opt/ros/jazzy/setup.bash ]; then
        source /opt/ros/jazzy/setup.bash || true
    else
        echo "Warning: /opt/ros/jazzy/setup.bash not found. If ROS Jazzy is installed elsewhere, source it manually before building."
    fi
    rosdep update || true
    rosdep install --from-paths src --ignore-src -r -y || true
    colcon build --symlink-install || true
}

install_optional_vnc(){
    info "Installing optional VNC (TigerVNC) and X11 tools for remote GUI access"
    sudo apt install -y tigervnc-standalone-server tigervnc-common xauth xvfb || true
    info "You will need to configure a VNC password and create a VNC systemd service or run vncserver manually."
}

launch_isaac_gui(){
    if [ ! -x "$ISAAC_SIM_DIR/isaac-sim.sh" ] && [ ! -x "$ISAAC_SIM_DIR/run_isaac_sim.sh" ]; then
        err "Isaac Sim executable not found in $ISAAC_SIM_DIR. Cannot launch GUI."
        return 1
    fi
    info "Launching Isaac Sim GUI from $ISAAC_SIM_DIR"
    # Prefer isaac-sim.sh, fallback to run_isaac_sim.sh
    if [ -x "$ISAAC_SIM_DIR/isaac-sim.sh" ]; then
        "$ISAAC_SIM_DIR/isaac-sim.sh" &
    else
        "$ISAAC_SIM_DIR/run_isaac_sim.sh" &
    fi
}

# ----------------------------
# Main script
# ----------------------------
install_system_packages

# Attempt to install or extract Isaac Sim (GUI). If not possible, inform the user.
if download_or_extract_isaac; then
    info "Isaac Sim appears to be installed at: $ISAAC_SIM_DIR"
else
    info "Isaac Sim not installed automatically. Place the official Isaac Sim tarball and re-run with ISAAC_SIM_TARBALL set, or set ISAAC_SIM_URL to a direct download link."
fi

install_python_deps
setup_ros_workspace

# Offer optional VNC/X11 install when running on a headless server but wanting GUI access
if [ "${ENABLE_VNC:-false}" = "true" ]; then
    install_optional_vnc
fi

cat << EOF

Setup complete (partial). Summary:
- Isaac Sim directory: $ISAAC_SIM_DIR
- ROS 2 workspace: $WS_DIR

Notes and next steps:
1) If Isaac Sim was not installed automatically, download the latest GUI installer from NVIDIA Isaac Sim and set one of:
     export ISAAC_SIM_TARBALL=/path/to/IsaacSim-*.tar.gz
     or
     export ISAAC_SIM_URL=https://<direct-download-url>
     then re-run this script to extract.

2) To launch the Isaac Sim GUI locally (after extraction), run:
```bash
"$ISAAC_SIM_DIR/isaac-sim.sh" &
```
or if the project uses a different launcher in the directory, run that script instead.

3) For remote servers: use SSH X11 forwarding (ssh -Y) or configure VNC. Example VNC setup (after enabling ENABLE_VNC=true):
     - Configure a VNC password: vncpasswd
     - Start a VNC server: vncserver :1
     - Connect with a VNC client to <server>:1

4) Source your ROS 2 workspace and launch the navigation stack:
```bash
source $WS_DIR/install/setup.bash
ros2 launch my_robot_nav vision_nav_isaac_sim.launch.py
```

5) The Isaac Sim ROS bridge (OmniGraph) must be configured inside Isaac Sim to publish /rgb/image_raw, /camera_info and subscribe to /cmd_vel.

EOF
