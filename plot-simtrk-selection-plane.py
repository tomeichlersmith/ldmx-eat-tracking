import argparse
from pathlib import Path

from helpy import HistFile
from helpy.plot import plt, title_bar, annotate
import hist

parser = argparse.ArgumentParser()
parser.add_argument("hist_filepath", type=Path, help="ROOT file with TrackAnalyzer histograms")
parser.add_argument("output_filepath", type=Path, help="where the plot should be saved")
args = parser.parse_args()

f = HistFile(args.hist_filepath, "TrackAnalyzer")

h = f["leadtrk_reco_all_reqs_vs_Energy_Estimate_Beamspot"]
art = h.plot(flow="show", norm="log")
art.cbar.set_label("Events")

plt.plot(
    [0, 3000, 3000],
    [6000, 6000, 11000],
    color="tab:red"
)

dz = h[:3000j:sum,6000j::sum]
annotate(f"{dz:.0f}\nDanger\nEvents", loc="upper right")

title_bar("1e9 EoT")

plt.savefig(args.output_filepath, bbox_inches="tight")
