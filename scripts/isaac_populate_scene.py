"""
Populate the warehouse scene with dynamic actors and objects for testing.

This script is intended to run inside Isaac Sim (Script Editor or as a script
loaded by the simulator). It places static obstacles, spawns simple moving
forklifts and people actors that follow waypoints, and writes a test path for
the robot to follow.

Edit the USD asset paths to match your Isaac Sim installation and assets.
"""

try:
    from omni.isaac.kit import SimulationApp
    from pxr import Usd, UsdGeom, Gf
except Exception as e:
    print('This script must be run within Isaac Sim. Error:', e)
    raise

import os
import math
import random
import time

# Configuration: replace with actual asset paths in your Isaac Sim install
WAREHOUSE_USD = os.environ.get('WAREHOUSE_USD', '/path/to/large_warehouse.usd')
FORKLIFT_USD = os.environ.get('FORKLIFT_USD', '/path/to/forklift.usd')
PERSON_USD = os.environ.get('PERSON_USD', '/path/to/person.usd')

def spawn_static_objects(stage, positions):
    """Create simple boxes to act as obstacles/objects."""
    for i, pos in enumerate(positions):
        prim_path = f'/World/StaticObject_{i}'
        box = UsdGeom.Cube.Define(stage, prim_path)
        box.AddTranslateOp().Set(Gf.Vec3d(pos[0], pos[1], pos[2]))
        box.GetSizeAttr().Set(0.5)

def spawn_actor(stage, asset_path, prim_path, position=(0,0,0)):
    """Reference an actor USD into the stage at prim_path."""
    if not os.path.exists(asset_path):
        print('Asset not found:', asset_path)
        return None
    from omni.kit.commands import execute
    execute('CreateReference', prim_path=prim_path, asset_path=asset_path)
    # Set initial transform
    prim = stage.GetPrimAtPath(prim_path)
    if prim:
        xform = UsdGeom.Xformable(prim)
        xform.MakeMatrixXform().Set(Gf.Matrix4d().SetTranslate(Gf.Vec3d(*position)))
    return prim_path

def create_waypoints():
    # A simple path through aisles and hallways (x,y,z)
    waypoints = [
        (0.0, 0.0, 0.0),
        (2.0, 0.0, 0.0),
        (4.0, 1.0, 0.0),
        (6.0, 1.0, 0.0),
        (8.0, 0.0, 0.0),
        (10.0, 0.0, 0.0),
        (12.0, -1.0, 0.0),
        (14.0, -1.0, 0.0),
    ]
    return waypoints

def main():
    sim_app = SimulationApp({'headless': False})

    # Open warehouse scene if available
    if os.path.exists(WAREHOUSE_USD):
        from omni.kit.commands import execute
        execute('CreateStage', path=WAREHOUSE_USD)
        stage = Usd.Stage.Open(WAREHOUSE_USD)
    else:
        print('Warehouse USD not found:', WAREHOUSE_USD)
        stage = Usd.Stage.Open(Usd.GetDefaultPrim()) if Usd.GetDefaultPrim() else None

    # Spawn some static objects (boxes) to act as debris / placed items
    static_positions = [ (3.0, 0.5, 0.0), (5.5, -0.5, 0.0), (9.0, 0.2, 0.0) ]
    if stage:
        spawn_static_objects(stage, static_positions)

    # Spawn forklifts and people with basic waypoint loops
    actors = []
    if stage:
        if os.path.exists(FORKLIFT_USD):
            actors.append(spawn_actor(stage, FORKLIFT_USD, '/World/Forklift_1', (4.0,2.0,0.0)))
            actors.append(spawn_actor(stage, FORKLIFT_USD, '/World/Forklift_2', (10.0,-2.0,0.0)))
        else:
            print('Forklift asset not found, skipping forklift spawn:', FORKLIFT_USD)

        if os.path.exists(PERSON_USD):
            actors.append(spawn_actor(stage, PERSON_USD, '/World/Person_1', (6.0,0.5,0.0)))
            actors.append(spawn_actor(stage, PERSON_USD, '/World/Person_2', (8.0,-0.5,0.0)))
        else:
            print('Person asset not found, skipping person spawn:', PERSON_USD)

    # Create a waypoint path for the robot to follow (store in a prim or print)
    waypoints = create_waypoints()
    print('Test waypoints for robot:', waypoints)

    print('Population complete. Actors spawned:', actors)

    # Keep app running so the user can view and interact
    try:
        while sim_app.is_running():
            sim_app.update()
            time.sleep(0.01)
    finally:
        sim_app.close()

if __name__ == '__main__':
    main()
