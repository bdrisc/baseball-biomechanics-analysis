import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
NB=Path(__file__).resolve().parents[1]/'notebooks/hitting/24_vertical_bat_angle.ipynb'
ns={}
for cell in json.loads(NB.read_text(encoding='utf-8'))['cells'][:2]:
    exec(''.join(cell['source']),ns)
class GeometryTests(unittest.TestCase):
    def test_camera_grid(self):
        for rate in [120,360]:
            for phase in [0.,.23,.99]:
                q=ns['camera_grid'](rate,phase)
                self.assertTrue(np.allclose(np.diff(q),1/rate))
                self.assertGreaterEqual(q[0],-.04-1e-10)
                self.assertAlmostEqual(q[-1],-phase/rate)
        with self.assertRaises(ValueError): ns['camera_grid'](120,1.)
    def test_elevation(self):
        self.assertAlmostEqual(ns['elevation']([1,0,1]),45)
        self.assertAlmostEqual(ns['elevation']([0,1,-1]),-45)
    def test_plane_and_line(self):
        a=np.linspace(0,2*np.pi,60);p=np.c_[np.cos(a),np.sin(a)*np.cos(np.pi/6),np.sin(a)*np.sin(np.pi/6)]
        self.assertAlmostEqual(ns['plane_tilt'](p)[0],30)
        self.assertTrue(np.isnan(ns['plane_tilt'](np.c_[a,a,a])[0]))
    def test_no_extrapolation(self):
        with self.assertRaises(ValueError):ns['interp'](np.array([0,1]),np.array([0,1]),np.array([-1,0]))
    def test_reference(self):
        t=np.linspace(-.1,0,37); angle=np.radians(20*t-30); vec=np.c_[np.cos(angle),np.zeros(len(t)),np.sin(angle)]; b={'t':t,'vector':vec,'distal':vec}
        ref,tr=ns['marker_reference'](b,t,np.zeros((len(t),3)),40)
        self.assertAlmostEqual(ref['vba_deg'],-30);self.assertAlmostEqual(ref['vba_change_deg'],.8,places=4)
    def test_raw_geometry(self):
        t=np.arange(80)/360; a=np.radians(-25); v=np.array([np.cos(a),0,np.sin(a)])*.84
        m=np.tile(np.array([[0,0,1],v+[0,.03,1],v+[0,-.03,1]]),(len(t),1,1));w=np.tile(np.array([[.12,.01,1],[.12,-.01,1]]),(len(t),1,1))
        b=ns['bat_geometry'](360,w,m,60/360);self.assertAlmostEqual(b['vba'][-1],-25)
        bad=m.copy();bad[50,1,0]+=.1
        with self.assertRaises(ValueError):ns['bat_geometry'](360,w,bad,60/360)
        bad=m.copy();bad[50,1]=np.nan
        with self.assertRaises(ValueError):ns['bat_geometry'](360,w,bad,60/360)
    def test_raw_match(self):
        w=np.ones((50,2,3)); g=pd.DataFrame(w.reshape(50,6),columns=[f'{s}wjc_{a}' for s in 'lr' for a in 'xyz']);g['time']=np.arange(50)/360
        self.assertEqual(ns['match_raw'](360,w,['a'],{'a':g})[0],'a')
        with self.assertRaises(ValueError):ns['match_raw'](360,w,['a','b'],{'a':g,'b':g})
    def test_marker_labels(self):
        self.assertEqual(ns['marker_key']('Subject:MARKER 1'),'MARKER1')
    def test_precontact_isolation(self):
        t=np.arange(-40,5)/360;g=pd.DataFrame({'time':t,'contact_time':0.,'x':t});a=ns['prepare'](g,['x']);g.loc[g.time>0,'x']=9999;b=ns['prepare'](g,['x']);np.testing.assert_allclose(a[1],b[1])
    def test_gap(self):
        t=np.arange(-40,5)/360;g=pd.DataFrame({'time':t,'contact_time':0.,'x':t}).drop(index=10)
        with self.assertRaises(ValueError):ns['prepare'](g,['x'])
    def test_handedness(self):
        t=np.linspace(-.1,0,37);x=np.zeros((len(t),len(ns['JOINTS']),3));j={k:i for i,k in enumerate(ns['JOINTS'])}
        for k,v in {'lsjc':[0,.2,1.5],'rsjc':[0,-.2,1.5],'lejc':[.2,.2,1.3],'rejc':[.2,-.2,1.3],'lwjc':[.5,.1,1.2],'rwjc':[.5,-.1,1.2],'lhjc':[.53,.1,1.2],'rhjc':[.53,-.1,1.2],'left_hip':[0,.1,1],'right_hip':[0,-.1,1]}.items():x[:,j[k]]=v
        x[:,j['lwjc'],0]+=t;x[:,j['rwjc'],0]+=t
        a,_=ns['extract'](t,x.reshape(len(t),-1),'R',40);b,_=ns['extract'](t,x.reshape(len(t),-1),'L',40)
        for k in a:np.testing.assert_allclose(a[k],b[k],atol=1e-9)
    def test_rigid_axis(self):
        x=np.array([[0.,0,0],[.4,0,0],[.2,.05,.01],[.6,-.03,.03]])
        R=np.array([[0,0,1],[0,1,0],[-1,0,0]])
        v,e=ns['rigid_axis'](x,x@R+[1,2,3],[1,0,0]);np.testing.assert_allclose(v,[0,0,1],atol=1e-10);self.assertLess(e,1e-10)
        with self.assertRaises(ValueError):ns['rigid_axis'](x[:2],x[:2],[1,0,0])
    def test_timing(self):
        t=np.arange(100)/360; a=(t-.2)*4; v=.84*np.c_[np.cos(a),np.zeros(len(t)),np.sin(a)]; h=np.zeros_like(v);m=np.stack([h,v+[0,.03,0],v+[0,-.03,0]],axis=1)
        r=ns['additional_reference'](360,m,None,.2);self.assertAlmostEqual(r['offset_+0_deg'],0);self.assertGreater(r['offset_+2_deg'],r['offset_-2_deg'])
    def test_group_splits(self):
        d=pd.DataFrame({'user':np.repeat(list('abcdefghij'),3)}); seen=[]
        for a,b in ns['shuffled_group_splits'](d,5,24):
            self.assertFalse(set(d.iloc[a].user)&set(d.iloc[b].user));seen.extend(b)
        self.assertEqual(sorted(seen),list(range(len(d))))
    def test_bh(self):
        np.testing.assert_allclose(ns['bh']([.01,.04,.03]),[.03,.04,.04])
if __name__=='__main__':unittest.main()
