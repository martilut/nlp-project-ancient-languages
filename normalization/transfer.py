"""Measure cross-corpus transfer of a locally trained edit model on dev."""
import argparse
import json
from pathlib import Path
import torch
from train import OUT, distance, network, read, BiLSTM


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkpoint', type=Path)
    parser.add_argument('--target', required=True, choices=['anselm','ridges'])
    parser.add_argument('--device',default='cpu')
    args = parser.parse_args()
    state = torch.load(args.checkpoint, weights_only=True, map_location=args.device)
    chars, labels = state['chars'], state['labels']
    arch = state.get("arch", "cnn")
    model = (BiLSTM if arch=="bilstm" else network)(chars,labels).to(args.device)
    model.load_state_dict(state['state'])
    model.eval()
    dev = read(args.target,'dev')
    pred = []
    with torch.inference_mode():
        for i in range(0,len(dev),256):
            batch = dev[i:i+256]
            width = max(len(t) for _,_,t in batch)
            ids = [[chars.get(c,0) for c in t]+[0]*(width-len(t)) for _,_,t in batch]
            seqs = model(torch.tensor(ids,device=args.device)).argmax(1).tolist()
            for (x,y,_),seq in zip(batch,seqs):
                neural = ''.join(c if labels[k] is None else labels[k] for c,k in zip(x,seq[6:])) or x
                pred.append((y,neural,state["lookup"].get(x,neural)))
    result = {'target':args.target,'n':len(pred)}
    for i,name in enumerate([arch,"dictionary_"+arch],1):
        result[name] = dict(accuracy=100*sum(r[i]==r[0] for r in pred)/len(pred),
                            cer=100*sum(distance(r[i],r[0])/len(r[0]) for r in pred)/len(pred))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
