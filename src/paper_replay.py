"""Replay archived PairMask and matched conditional-Bernoulli on 14:00 origins."""
import argparse,sys,json,csv
from pathlib import Path
import numpy as np
import torch
ROOT=Path(__file__).resolve().parents[1]
def replay(archive):
    sys.path.insert(0,str(archive))
    from evaluate import data,restore,ConditionalBernoulli
    from interactions import ResidualMask
    from run_breadth import Model, SEEDS, state_index
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    torch.set_num_threads(2)
    lock=json.loads((archive/'interactions/validation_lock.json').read_text())
    kind=lock['primary'];depth=lock['selected_depth'][kind]
    with (ROOT/'data/replay.csv').open('w',newline='') as out,torch.no_grad():
        writer=csv.writer(out);writer.writerow(['panel','date','pair','i','j','pm','cb','observed','pm_i','pm_j','cb_i','cb_j'])
        for panel in ['original','replacement']:
            samples=data(panel,device);train=samples['train']; y=train['y']
            prior=torch.bincount(state_index(y),minlength=256).float()+.5
            breadth=torch.bincount(y.sum(1).long(),minlength=9).float()+.5
            args=(train['x'].shape[1],prior/prior.sum(),breadth/breadth.sum())
            folder=archive.parent/'run' if panel=='original' else archive/panel
            models=[]
            for seed in SEEDS:
                base=restore(Model,'Mask',*args,seed,folder)
                model=ResidualMask(base,kind).to(device)
                model.load_state_dict(torch.load(archive/'interactions'/f'{panel}_{kind}_{seed}.pt',map_location=device,weights_only=True),strict=False)
                cb=restore(ConditionalBernoulli,'ConditionalBernoulli',*args,seed,archive/panel)
                models.append((model.eval(),cb))
            bits=base.bits;count=bits.sum(1).long();i,j=torch.triu_indices(8,8,1,device=device)
            pairs=bits[:,i]*bits[:,j]
            for year in ['2024','2025']:
                d=samples[year];sel=np.where(np.asarray(d['origin'])%10000==1400)[0]
                assert len(sel)>200
                with np.load(archive/'monitoring'/f'{panel}_{year}.npz') as z:
                    assert np.array_equal(z['origin'][sel],np.asarray(d['origin'])[sel])
                    archived=z['PairMask'][:,sel,2]
                for start in range(0,len(sel),12):
                    ix=sel[start:start+12];x=d['x'][ix];n=len(x);states=bits.repeat(n,1)
                    truth=d['y'][ix];law_pm=[];law_cb=[]
                    for s,(model,cb) in enumerate(models):
                        h=model.base.body(x);q=(model.base.count(h)+model.base.breadth_prior).softmax(-1)
                        law=model.observed(h.repeat_interleave(256,dim=0),states,depth).reshape(n,256).exp()*q[:,count]
                        assert (law.sum(1)-1).abs().max()<1e-5
                        actual=-law.gather(1,state_index(truth)[:,None]).log().flatten().cpu().numpy()
                        assert np.max(abs(actual-archived[s,start:start+n]))<.006
                        logits=cb.conditional(torch.cat([cb.body(x),x.new_zeros((n,25))],1))@bits.T
                        logz=torch.stack([logits[:,count==k].logsumexp(1) for k in range(9)],1)
                        reference=(logits-logz[:,count]).exp()*q[:,count]
                        law_pm.append(torch.cat([law@pairs,law@bits],1));law_cb.append(torch.cat([reference@pairs,reference@bits],1))
                    pm=torch.stack(law_pm).mean(0).cpu().numpy();ref=torch.stack(law_cb).mean(0).cpu().numpy()
                    true=(truth[:,i]*truth[:,j]).cpu().numpy()
                    for k,idx in enumerate(ix):
                        for n_pair,(a,b) in enumerate(zip(i.tolist(),j.tolist())):
                            writer.writerow([panel,int(d['date'][idx]),n_pair,a,b,pm[k,n_pair],ref[k,n_pair],int(true[k,n_pair]),pm[k,28+a],pm[k,28+b],ref[k,28+a],ref[k,28+b]])
                print(panel,year,len(sel),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);replay(p.parse_args().archive)
