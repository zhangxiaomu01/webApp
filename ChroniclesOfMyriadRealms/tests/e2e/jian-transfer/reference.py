"""Independently project the D43 revision 02 motion data. No renderer required."""

import json
from pathlib import Path
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "docs/pm/week-01/jian-study"
PACK = ROOT / "assets/SpineProject/WhiteRobeJian"
FPS = 60
SUB = 4
MOVES = {item[0]: item[3] for item in json.loads((SOURCE/"keys.json").read_text("utf-8-sig"))}
DURATIONS = {"idle": 144, "walk": 56, "cut": 72, "rise": 69, "thrust": 60, "sweep": 76}


def tables():
    # This module exports only literals. Read them as data without executing JS.
    text = (SOURCE/"source/moves.cjs").read_text("utf-8-sig")
    text = text[text.index("{"):text.rindex("}")+1]
    parsed = json.loads(re.sub(r'\b(cut|rise|thrust|sweep)\s*:', r'"\1":', text))
    out = {}
    for name in MOVES:
        keys = np.asarray(parsed[name], float)
        if keys.shape[1]!=14 or keys[-1,0]!=DURATIONS[name] or not set(MOVES[name])<=set(keys[:,0]):
            raise ValueError("D43 key data changed for "+name)
        out[name] = keys
    return out


def sample(keys, frames):
    # Hermite interpolation with harmonic mean tangents, clamped at extrema.
    t, a = keys[:,0], keys[:,1:]
    slopes = np.diff(a,axis=0)/np.diff(t)[:,None]
    tangents = np.zeros_like(a)
    s, r = slopes[:-1], slopes[1:]
    np.divide(2*s*r,s+r,out=tangents[1:-1],where=(s*r>0))
    i = np.clip(np.searchsorted(t,frames)-1,0,len(t)-2)
    dt = (t[i+1]-t[i])[:,None]
    u = (frames-t[i])[:,None]/dt
    return (a[i]+(a[i+1]-a[i])*u*u*(3-2*u)
            +dt*u*(1-u)*((1-u)*tangents[i]-u*tangents[i+1]))


def unit(azimuth, elevation):
    a,e = np.deg2rad(azimuth), np.deg2rad(elevation)
    return np.stack((np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)), axis=-1)


def reference(name):
    frames = np.arange(DURATIONS[name]*SUB+1)/SUB
    x,h,lean,yaw,step,lift,ex,ey,ez,pitch,turn,_,_ = sample(tables()[name],frames).T
    shoulder = (np.stack((x,0*x,h),axis=1)+48*unit(0,90-lean)-17*unit(yaw+90,0*yaw))
    upper = np.stack((ex,ey,ez),axis=1)
    elbow = shoulder + 32*upper/np.linalg.norm(upper,axis=1,keepdims=True)
    if name=="thrust":
        q = np.clip(np.minimum(frames-6,46-frames)/8,0,1)
        pitch += (np.rad2deg(np.arcsin((118-elbow[:,2])/140))-pitch)*q*q*(3-2*q)
    blade = unit(turn,pitch)
    az,el = (34,24) if name=="sweep" else (16,10)
    right = unit(az,0)
    projection = right + 1j*np.cross(unit(az-90,el),right)
    tip,hand = (elbow+140*blade)@projection, (elbow+39*blade)@projection
    return tip, hand, step, lift


if __name__=="__main__":
    for name,keys in MOVES.items():
        tip,hand,_,_ = reference(name)
        i = np.array(keys)*SUB
        print(name, keys, "tip", np.round(tip[i],1), "length", np.round(abs(tip-hand)[i],1))
