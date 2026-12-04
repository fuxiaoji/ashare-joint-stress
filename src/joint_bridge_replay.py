"""Export the complete frozen laws and strictly lagged historical comparison."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]


@torch.no_grad()
def replay(archive):
    sys.path.insert(0, str(archive))
    from evaluate import data, restore, ConditionalBernoulli
    from interactions import ResidualMask
    from run_breadth import Model, SEEDS, state_index

    torch.set_num_threads(2)
    device = torch.device("cpu")
    lock = json.loads((archive / "interactions/validation_lock.json").read_text())
    kind = lock["primary"]
    depth = lock["selected_depth"][kind]
    for panel in ("original", "replacement"):
        samples = data(panel, device)
        train = samples["train"]
        args = (train["x"].shape[1],
                torch.bincount(state_index(train["y"]), minlength=256).float() + .5,
                torch.bincount(train["y"].sum(1).long(), minlength=9).float() + .5)
        args = (args[0], args[1] / args[1].sum(), args[2] / args[2].sum())
        folder = archive.parent / "run" if panel == "original" else archive / panel
        models = []
        for seed in SEEDS:
            base = restore(Model, "Mask", *args, seed, folder)
            model = ResidualMask(base, kind)
            model.load_state_dict(torch.load(archive / "interactions" / f"{panel}_{kind}_{seed}.pt", map_location=device, weights_only=True), strict=False)
            cb = restore(ConditionalBernoulli, "ConditionalBernoulli", *args, seed, archive / panel)
            models.append((model.eval(), cb))
        bits = base.bits
        count = bits.sum(1).long()
        history = []
        for key in ("train", "dev"):
            d = samples[key]
            ix = np.flatnonzero(np.asarray(d["origin"]) % 10000 == 1400)
            history.extend(zip(np.asarray(d["date"])[ix], state_index(d["y"][ix]).numpy()))
        history.sort()
        dates, truths, pm, cb, empirical = [], [], [], [], []
        for year in ("2024", "2025"):
            d = samples[year]
            sel = np.flatnonzero(np.asarray(d["origin"]) % 10000 == 1400)
            with np.load(archive / "monitoring" / f"{panel}_{year}.npz") as z:
                assert np.array_equal(z["origin"][sel], np.asarray(d["origin"])[sel])
                archived = z["PairMask"][:, sel, 2]
            for start in range(0, len(sel), 12):
                ix = sel[start:start + 12]
                x = d["x"][ix]
                truth = state_index(d["y"][ix])
                n = len(ix)
                laws, refs = [], []
                for s, (model, ref) in enumerate(models):
                    h = model.base.body(x)
                    q = (model.base.count(h) + model.base.breadth_prior).softmax(-1)
                    law = model.observed(h.repeat_interleave(256, dim=0), bits.repeat(n, 1), depth).reshape(n, 256).exp() * q[:, count]
                    actual = -law.gather(1, truth[:, None]).log().flatten().numpy()
                    assert np.max(abs(actual - archived[s, start:start+n])) < .006
                    logits = ref.conditional(torch.cat([ref.body(x), x.new_zeros((n, 25))], 1)) @ bits.T
                    logz = torch.stack([logits[:, count == k].logsumexp(1) for k in range(9)], 1)
                    laws.append(law.numpy()); refs.append(((logits-logz[:,count]).exp()*q[:,count]).numpy())
                pm.extend(np.mean(laws, axis=0)); cb.extend(np.mean(refs, axis=0))
                for day, label in zip(np.asarray(d["date"])[ix], truth.numpy()):
                    past = [y for date, y in history if date < day][-60:]
                    assert len(past) == 60
                    empirical.append(np.bincount(past, minlength=256)/60)
                    dates.append(day); truths.append(label); history.append((day,label))
            print(panel, year, len(sel), flush=True)
        np.savez_compressed(ROOT / "data" / f"joint_laws_{panel}.npz",
                            bits=bits.numpy(), dates=dates, truth=truths, pm=pm, cb=cb, historical=empirical)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    replay(parser.parse_args().archive)
