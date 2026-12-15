"""Measure real frame motion and distinguish acting beats from idle wobble.

Legacy comparison-only testing rewarded perpetual sprite vibration.
For animation that needs natural timing, supply explicit --action-keys
and compare peak action motion against rest intervals. Both modes
retain the static actor/animated ambient negative control.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


SUBJECT_ROIS={
    'hook':(80,660,330,1020),
    'wifi':(60,730,345,1034),
    'path':(85,850,250,1030),
    'fault':(198,768,523,1040),
    'checks':(485,805,681,1034),
    'outro':(100,440,640,1040),
}


def delta(a,b,roi,threshold=6):
    x0,y0,x1,y1=roi
    with Image.open(a) as aa:
        x=np.asarray(aa.convert('RGB').crop(roi),dtype=np.int16)
    with Image.open(b) as bb:
        y=np.asarray(bb.convert('RGB').crop(roi),dtype=np.int16)
    diff=np.abs(x-y)
    return float(np.mean(np.any(diff>threshold,axis=2))),float(diff.mean())


def control_negative_test():
    """Static actor with animated background MUST NOT pass subject motion."""
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        for f in range(13):
            im=Image.new('RGB',(200,130),'#20273b')
            draw=ImageDraw.Draw(im)
            draw.rounded_rectangle((70,28,133,105),radius=15,
                                   fill='#f9efff')
            draw.ellipse((78,40,86,51),fill='#795c9f')
            draw.ellipse((117,40,125,51),fill='#795c9f')
            draw.ellipse((10+f*11,4,20+f*11,15),fill='#8ef9e2')
            im.save(d/f'frame_{f+1:04d}.png')
        values=[delta(
            d/f'frame_{f+1:04d}.png',
            d/f'frame_{f+2:04d}.png',
            (67,22,139,110))[0] for f in range(12)]
        if max(values)>0.00001:
            raise AssertionError('Frozen-subject negative control passed unexpectedly')
        return {'frozen_subject_change_ratio':0.0,
                'moving_particle_outside_roi':True,
                'subject_motion_rejected':True}


def measure(frames,baseline,timeline):
    scenes=timeline['scenes']
    outcomes={}
    for scene in scenes:
        name=scene['id']
        start,end=scene['start_frame'],scene['end_frame']
        roi=SUBJECT_ROIS[name]
        centers=[start+round((end-start)*p) for p in (.24,.5,.77)]
        stats={}
        for version,folder in (('previous',baseline),('current',frames)):
            ratios=[]
            distances=[]
            for center in centers:
                for f in range(center-5,center+6):
                    if f<start or f+1>=end:
                        continue
                    a=folder/f'frame_{f+1:04d}.png'
                    b=folder/f'frame_{f+2:04d}.png'
                    if not a.is_file() or not b.is_file():
                        raise FileNotFoundError(str(a)+' / '+str(b))
                    coverage,difference=delta(a,b,roi)
                    ratios.append(coverage)
                    distances.append(difference)
            stats[version]={
                'changed_pixel_fraction':round(float(np.mean(ratios)),5),
                'mean_rgb_delta':round(float(np.mean(distances)),5),
                'adjacent_pairs_sampled':len(ratios)
            }
        ratio=stats['current']['changed_pixel_fraction']/max(
            .0001,stats['previous']['changed_pixel_fraction'])
        stats['movement_improvement_vs_previous']=round(ratio,3)
        stats['roi']=list(roi)
        stats['pass']=bool(
            stats['current']['changed_pixel_fraction']>.08 and
            stats['current']['mean_rgb_delta']>4 and
            ratio>=1.25)
        outcomes[name]=stats
    return outcomes


def measure_story_beats(frames,timeline,action_keys):
    """Test deliberate action/rest contrast without rewarding more jitter."""
    outcomes={}
    for scene in timeline['scenes']:
        name=scene['id']
        first,last=scene['start_frame'],scene['end_frame']
        positions=action_keys[name]
        assert len(positions)>=3
        assert all(0<=x<last-first for x in positions)
        action=[]
        rest=[]
        for local in range(0,last-first-1,2):
            f=first+local
            a=frames/f'frame_{f+1:04d}.png'
            b=frames/f'frame_{f+2:04d}.png'
            if not a.is_file() or not b.is_file():
                raise FileNotFoundError(str(a)+' / '+str(b))
            changed,_=delta(a,b,SUBJECT_ROIS[name])
            dist=min(abs(local-key) for key in positions)
            if dist<=7:
                action.append(changed)
            elif dist>=16:
                rest.append(changed)
        if len(action)<16 or len(rest)<8:
            raise ValueError('Insufficient action and idle samples '+name)
        moving=float(np.mean(action))
        idle=float(np.mean(rest))
        contrast=moving/max(1e-8,idle)
        # A beat should read more strongly than ambient movement;
        # the minimum change prevents passing with two static samples.
        result={
            'roi':list(SUBJECT_ROIS[name]),
            'keyframes_local':positions,
            'action_changed_fraction':round(moving,5),
            'idle_changed_fraction':round(idle,5),
            'action_idle_contrast':round(contrast,3),
            'acting_samples':len(action),
            'idle_samples':len(rest),
            'pass':bool(moving>.09 and contrast>=1.28)
        }
        outcomes[name]=result
    return outcomes


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',type=Path,required=True)
    p.add_argument('--baseline',type=Path)
    p.add_argument('--action-keys',type=Path,
                   help='JSON mapping scene ids to authored local action frames')
    p.add_argument('--timeline',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    paths=[args.frames,args.timeline,args.out]
    if args.baseline:
        paths.append(args.baseline)
    if args.action_keys:
        paths.append(args.action_keys)
    if not all(x.is_absolute() for x in paths):
        raise ValueError('All paths must be absolute')
    if args.baseline is None and args.action_keys is None:
        raise ValueError('Supply a baseline or annotated action keys')
    if args.out.exists():
        raise FileExistsError(args.out)
    t=json.loads(args.timeline.read_text())
    assert t['fps']==24 and t['duration_frames']==1011
    if args.action_keys:
        keys=json.loads(args.action_keys.read_text())
        assert set(keys)=={s['id'] for s in t['scenes']}
        cases=measure_story_beats(args.frames,t,keys)
        mode='beat-aware action-vs-idle'
    else:
        cases=measure(args.frames,args.baseline,t)
        mode='legacy release-over-release change'
    negative=control_negative_test()
    verdict='PASS' if all(v['pass'] for v in cases.values()) else 'FAIL'
    report={
        'verdict':verdict,
        'method':mode+' in actual adjacent rendered PNGs in fixed actor ROIs',
        'frames':1011,'fps':24,
        'scenes':cases,
        'negative_control':negative,
        'limitation':'Subject ROIs contain moving background pixels. Validate with isolated painted-puppet head/arm movement, visual inspection of twelve consecutive frames, foreground separation and final sound. Pixel difference alone is not aesthetic quality.',
    }
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('TEMPORAL_SUBJECT_QA='+json.dumps({
        'verdict':verdict,
        'metric':{k:(v.get('action_idle_contrast')
                       if args.action_keys else
                       v['movement_improvement_vs_previous'])
                        for k,v in cases.items()},
        'negative_control':negative['subject_motion_rejected']
    }))
    if verdict!='PASS':
        raise SystemExit(2)


if __name__=='__main__':
    main()
