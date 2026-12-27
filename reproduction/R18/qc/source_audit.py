"""Check NC13 source provenance and independently reconstruct withheld-frame velocities."""
import os
for k in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
    os.environ[k]="1"
from pathlib import Path
import argparse,csv
from io import BytesIO,StringIO
from zipfile import ZipFile
import numpy as np
HERE=Path(__file__).resolve().parent

def tab(a):
    return len(np.unique(a))

def intersection(k,f):
    return len(set(k[f==0])&set(k[f==1]))

def check(name,hz,z,root,info):
    folder="station" if name=="station" else "lab"
    def part(k):
        return np.load(BytesIO(z.read(k)))
    a=part(f"NC12/{folder}/{name}.npz")
    d=part(f"NC12/data/{name}.npz")
    p=np.load(root/"data"/"NC15"/"inputs"/(name+".npz"))
    q=np.load(root/"data"/"probe"/(name+".npz"))
    h=int(.4*hz)
    row=d["row"]
    n=len(row)
    assert len(np.unique(row))==n
    f=p["fold"]
    g=a["group"][row]
    pid=a["pid"][row]
    start=a["start"][row]
    xy=a["xy"][row]
    assert xy.shape==(n,19*h+1,2)
    for pair in [(d["side"],f),(d["start"],start),(d["pid"],pid),
                 (np.unique(g,return_inverse=True)[1],p["block"]),
                 (xy[:,::h],np.concatenate((p["x"],p["y"]),axis=1))]:
        np.testing.assert_array_equal(*pair)
    assert not intersection(pid,f) and not intersection(g,f)
    if name=="station":
        src=a["source_index"][row]
        assert tab(pid)==n
        assert (np.floor(start/86400)+1==g).all()
        assert (np.floor((start+7.6)/86400)+1==g).all()
        gaps=[]
        hz_eff=np.full(n,10.)
        raw_id=pid
        prefixes=""
    else:
        src=a["source"][row]
        assert not intersection(src,f)
        raw_id=np.array([str(v).rsplit(":",1)[1] for v in pid])
        assert np.array_equal([str(u)+":"+v for u,v in zip(src,raw_id)],pid)
        hz_eff=np.array([float(info[u]["measured_hz"]) for u in src])
        start0=np.array([float(info[u]["t_min"]) for u in src])
        frame0=a["frame0"][row]
        np.testing.assert_allclose(start,start0+frame0/hz_eff,atol=1e-7,rtol=0.)
        ordered=np.lexsort((frame0,pid))
        same=pid[ordered][1:]==pid[ordered][:-1]
        gaps=(np.diff(frame0[ordered])[same]-19*h)/hz
        assert np.min(gaps)>0
        prefixes=sum(set(raw_id[src==file].astype(int))==set(range(1,tab(raw_id[src==file])+1))
                     for file in set(src)) if name!="solo" else ""
    # Reconstruct held-out slopes using a pseudoinverse with a constant term,
    # and their exact linear map from predicted knots with explicit interpolation.
    assert int(q["hz"])==hz
    B=np.zeros((4,13))
    ref=np.empty((n,4,2))
    for j in range(4):
        knots=np.arange(3*j*h,3*(j+1)*h+1)
        keep=knots[knots%h!=0]
        assert len(keep)==3*(h-1)
        design=np.column_stack((np.ones(len(keep)),keep/hz))
        slope=np.linalg.pinv(design)[1]
        ref[:,j]=np.einsum("i,nij->nj",slope,xy[:,7*h+keep])
        for c in range(13):
            B[j,c]=slope@np.interp(keep,np.arange(13)*h,np.eye(13)[c])
    np.testing.assert_allclose(ref,q["v"],atol=1.e-9,rtol=0.)
    np.testing.assert_allclose(B,q["A"],atol=1.e-10,rtol=0.)
    return dict(dataset=name,windows=n,source_files=tab(src),common_files=intersection(src,f),
                groups=tab(g),common_groups=intersection(g,f),track_keys=tab(pid),
                common_track_keys=intersection(pid,f),bare_labels=tab(raw_id),
                common_bare_labels=intersection(raw_id,f),
                files_numbered_one_to_occupancy=prefixes,
                min_gap_nominal_s=np.min(gaps) if len(gaps) else "",
                nominal_hz=hz,median_hz=np.median(hz_eff),min_target_s=12*h/np.max(hz_eff),
                max_target_s=12*h/np.min(hz_eff),withheld_positions_per_window=12*(h-1),
                max_abs_velocity_diff_mps=np.max(abs(ref-q["v"])),
                max_abs_operator_diff=np.max(abs(B-q["A"])))

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path,help="NC13_Repro.zip")
    ap.add_argument("--root",type=Path,default=HERE.parent)
    ap.add_argument("--out",type=Path,default=HERE)
    opts=ap.parse_args()
    with ZipFile(opts.archive) as z:
        info={r["source"]:r for r in csv.DictReader(StringIO(z.read("NC12/lab/files.csv").decode()))}
        rows=[check(k,h,z,opts.root,info)for k,h in zip(("station","solo","spain","japan"),(10,25,15,30))]
    opts.out.mkdir(exist_ok=True,parents=True)
    with (opts.out/"sources_checked.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("Checked selected NC13 windows and native-frame velocity probes.")
