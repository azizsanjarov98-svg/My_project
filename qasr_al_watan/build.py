"""python build.py <ext|hall|collab|library> [--cam имя] [--night] [--res 1920x1080] [--spp 128] [--out f.png] [--blend f.blend]"""
import sys, os, argparse; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
import bpy, scenes
a=argparse.ArgumentParser(); a.add_argument('scene'); a.add_argument('--cam'); a.add_argument('--night',action='store_true'); a.add_argument('--res',default='960x540'); a.add_argument('--spp',type=int,default=32); a.add_argument('--out'); a.add_argument('--blend'); a.add_argument('--pano'); a.add_argument('--threads',type=int,default=0); a=a.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True); scenes.make(a)
