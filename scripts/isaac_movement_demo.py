"""
Simple movement demo for Isaac Sim.

Run this inside the Isaac Sim GUI (Script Editor) after loading and populating the scene.
It implements lightweight, frame-by-frame transform updates to move prims along waypoint lists.

Notes:
- This is a simplistic controller for testing only; it does not use physics or drive controllers.
- For realistic dynamics use Isaac Sim vehicles/controllers or command the robot via ROS /cmd_vel.
"""

try:
    from omni.isaac.kit import SimulationApp
    from pxr import Usd, UsdGeom, Gf
except Exception as e:
    print('This script must be run inside Isaac Sim. Error:', e)
    raise

import time
import math


def lerp(a, b, t):
    return a + (b - a) * t


class WaypointFollower:
    def __init__(self, stage, prim_path, waypoints, speed=1.0):
        self.stage = stage
        self.prim_path = prim_path
        self.waypoints = waypoints
        self.speed = speed
        self.current_idx = 0
        self.prim = self.stage.GetPrimAtPath(prim_path)
        if not self.prim:
            raise RuntimeError(f'Prim not found: {prim_path}')
        self.xform = UsdGeom.Xformable(self.prim)

    def get_world_pos(self):
        xform_matrix = self.xform.GetLocalTransformation() if hasattr(self.xform, 'GetLocalTransformation') else None
        # Fallback: no reading, we'll just track internal state
        return None

    def set_pos(self, pos):
        m = Gf.Matrix4d(1.0)
        m.SetTranslate(Gf.Vec3d(pos[0], pos[1], pos[2]))
        self.xform.MakeMatrixXform().Set(m)

    def update(self, dt):
        target = self.waypoints[self.current_idx]
        # Read current translation by querying transform op if available
        try:
            ops = self.xform.GetOrderedXformOps()
            trans_op = None
            for op in ops:
                if op.GetOpType() == UsdGeom.XformOp.TypeTranslate:
                    trans_op = op
                    break
            if trans_op is not None:
                cur = trans_op.Get()
                cur_pos = (cur[0], cur[1], cur[2])
            else:
                # fallback to 0,0,0
                cur_pos = (0.0, 0.0, 0.0)
        except Exception:
            cur_pos = (0.0, 0.0, 0.0)

        dx = target[0] - cur_pos[0]
        dy = target[1] - cur_pos[1]
        dz = target[2] - cur_pos[2]
        dist = math.sqrt(dx*dx + dy*dy + dz*dz)
        if dist < 0.05:
            # advance
            self.current_idx = (self.current_idx + 1) % len(self.waypoints)
            return
        # move towards
        step = self.speed * dt
        t = min(1.0, step / dist) if dist > 0 else 1.0
        new_pos = (lerp(cur_pos[0], target[0], t), lerp(cur_pos[1], target[1], t), lerp(cur_pos[2], target[2], t))
        self.set_pos(new_pos)


def main():
    app = SimulationApp({'headless': False})
    stage = Usd.Stage.Open(Usd.Stage.GetRootLayer().GetIdentifier()) if Usd.Stage.GetRootLayer() else None
    if stage is None:
        print('No open stage found. Load a scene first (isaac_load_scene.py).')
        return

    # Define simple waypoint paths
    robot_path = [ (0,0,0), (4,0,0), (8,0,0), (12,0,0), (12,-2,0), (8,-2,0), (4,-1,0), (0,0,0) ]
    forklift_path = [ (4,2,0), (8,2,0), (12,2,0), (8,2,0) ]
    person_path = [ (6,0.5,0), (9,0.5,0), (9,-0.5,0), (6,-0.5,0) ]
    cleaning_path = [ (2,1,0), (2,-1,0), (10,-1,0), (10,1,0) ]

    # Create followers if prims exist
    followers = []
    try:
        followers.append(WaypointFollower(stage, '/World/Carter', robot_path, speed=1.0))
    except Exception as e:
        print('Robot follower not created:', e)

    try:
        followers.append(WaypointFollower(stage, '/World/Forklift_1', forklift_path, speed=0.8))
    except Exception as e:
        print('Forklift1 follower not created:', e)

    try:
        followers.append(WaypointFollower(stage, '/World/Person_1', person_path, speed=1.2))
    except Exception as e:
        print('Person1 follower not created:', e)

    try:
        followers.append(WaypointFollower(stage, '/World/Cleaner_1', cleaning_path, speed=0.6))
    except Exception as e:
        print('Cleaner follower not created:', e)

    last = time.time()
    try:
        while app.is_running():
            now = time.time()
            dt = now - last
            last = now
            for f in followers:
                try:
                    f.update(dt)
                except Exception as e:
                    print('Error updating follower', f.prim_path, e)
            app.update()
    finally:
        app.close()

if __name__ == '__main__':
    main()
