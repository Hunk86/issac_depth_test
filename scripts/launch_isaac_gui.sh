#!/bin/bash
# Helper to launch Isaac Sim GUI using the installed directory.
set -euo pipefail

ISAAC_SIM_DIR="${ISAAC_SIM_DIR:-$HOME/isaac_sim_latest}"

if [ ! -d "$ISAAC_SIM_DIR" ]; then
  echo "Isaac Sim directory not found: $ISAAC_SIM_DIR"
  echo "Set ISAAC_SIM_DIR to the extracted Isaac Sim folder and re-run."
  exit 1
fi

if [ -x "$ISAAC_SIM_DIR/isaac-sim.sh" ]; then
  echo "Launching Isaac Sim GUI: $ISAAC_SIM_DIR/isaac-sim.sh"
  "$ISAAC_SIM_DIR/isaac-sim.sh" &
  exit 0
fi

if [ -x "$ISAAC_SIM_DIR/run_isaac_sim.sh" ]; then
  echo "Launching Isaac Sim GUI: $ISAAC_SIM_DIR/run_isaac_sim.sh"
  "$ISAAC_SIM_DIR/run_isaac_sim.sh" &
  exit 0
fi

echo "No launcher script found in $ISAAC_SIM_DIR. List contents:"
ls -la "$ISAAC_SIM_DIR"
exit 1
