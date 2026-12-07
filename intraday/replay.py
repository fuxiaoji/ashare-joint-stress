"""Frozen checkpoint replay on all four scheduled clocks, including validation."""
import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import torch

ROOT=Path(__file__).resolve().parent
CLOCKS=(935,1030,1305,1400)
ARCHIVE=Path.home()/'AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/dllm_research/ashare_breadth_mask_20261105/eswa_20261105'


@torch.no_grad()
def replay(archive):
    sys.path.insert(0,str(archive))
    from evaluate import data,restore,ConditionalBernoulli
    from interactions import ResidualMask
    from run_breadth import Model,SEEDS,state_index
    torch.set_num_threads(2)
    device=torch.device("cpu")
    lock=json.loads((archive/"interactions/validation_lock.json").read_text())
    kind=lock["primary"];depth=lock["selected_depth"][kind]
    out=ROOT/"cache";out.mkdir(exist_ok=True)
    audits=[]
    for panel in ("original","replacement"):
        samples=data(panel,device);train=samples["train"]
        args=(train["x"].shape[1],torch.bincount(state_index(train["y"]),minlength=256).float()+.5,
              torch.bincount(train["y"].sum(1).long(),minlength=9).float()+.5)
        args=(args[0],args[1]/args[1].sum(),args[2]/args[2].sum())
        folder=archive.parent/"run" if panel=="original" else archive/panel
        models=[]
        for seed in SEEDS:
            base=restore(Model,"Mask",*args,seed,folder)
            model=ResidualMask(base,kind)
            model.load_state_dict(torch.load(archive/"interactions"/f"{panel}_{kind}_{seed}.pt",map_location=device,weights_only=True),strict=False)
            cb=restore(ConditionalBernoulli,"ConditionalBernoulli",*args,seed,archive/panel)
            models.append((model.eval(),cb))
        bits=base.bits;count=bits.sum(1).long()
        hist=defaultdict(lambda:deque(maxlen=60))
        for ix in np.argsort(train["origin"]):
            t=int(train["origin"][ix])
            if t%10000 in CLOCKS:hist[t%10000].append(int(state_index(train["y"][ix:ix+1])[0]))
        for year in ("dev","2024","2025","2026"):
            if year not in samples:continue
            d=samples[year];sel=np.flatnonzero(np.isin(np.asarray(d["origin"])%10000,CLOCKS))
            origins=np.asarray(d["origin"])[sel]
            assert np.all(np.diff(origins)>0)
            truth=state_index(d["y"][sel]).numpy()
            empirical=[]
            for t,y in zip(origins,truth):
                q=hist[int(t%10000)];assert len(q)==60
                empirical.append(np.bincount(q,minlength=256)/60)
                q.append(int(y))
            pm=[];cb=[];max_error=0.
            archive_path=archive/"monitoring"/f"{panel}_{year}.npz"
            archived=None
            if archive_path.exists():
                with np.load(archive_path) as z:
                    assert np.array_equal(z["origin"][sel],origins)
                    archived=z["PairMask"][:,sel,2]
            for start in range(0,len(sel),24):
                ix=sel[start:start+24];x=d["x"][ix];y=state_index(d["y"][ix]);n=len(ix)
                laws=[];refs=[]
                for s,(model,ref) in enumerate(models):
                    h=model.base.body(x)
                    q=(model.base.count(h)+model.base.breadth_prior).softmax(-1)
                    law=model.observed(h.repeat_interleave(256,0),bits.repeat(n,1),depth).reshape(n,256).exp()*q[:,count]
                    if archived is not None:
                        actual=-law.gather(1,y[:,None]).log().flatten().numpy()
                        max_error=max(max_error,float(np.max(abs(actual-archived[s,start:start+n]))))
                    logits=ref.conditional(torch.cat([ref.body(x),x.new_zeros((n,25))],1))@bits.T
                    logz=torch.stack([logits[:,count==k].logsumexp(1) for k in range(9)],1)
                    laws.append(law.numpy());refs.append(((logits-logz[:,count]).exp()*q[:,count]).numpy())
                pm.append(np.stack(laws,axis=1));cb.append(np.stack(refs,axis=1))
            assert max_error<.006
            pm=np.concatenate(pm);cb=np.concatenate(cb)
            assert np.max(abs(pm.sum(-1)-1))<2e-6 and np.max(abs(cb.sum(-1)-1))<2e-6
            yname="2023" if year=="dev" else year
            np.savez_compressed(out/f"{panel}_{yname}.npz",origin=origins,truth=truth,bits=bits.numpy(),
                                pm=pm,cb=cb,historical=empirical,seeds=SEEDS)
            audit=dict(panel=panel,year=yname,origins=len(origins),days=len(np.unique(origins//10000)),
                       clocks={int(c):int(sum(origins%10000==c)) for c in np.unique(origins%10000)},
                       archive_logloss_max_error=max_error if archived is not None else None)
            audits.append(audit);print(audit,flush=True)
    (out/"replay_audit.json").write_text(json.dumps(audits,indent=2),encoding="utf8")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--archive",type=Path,default=ARCHIVE)
    replay(parser.parse_args().archive)
