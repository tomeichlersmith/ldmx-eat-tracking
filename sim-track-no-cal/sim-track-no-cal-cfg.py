from pathlib import Path
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('run_number', type=int, help='run number defining RNG seed')
parser.add_argument('--out-dir', type=Path, default=Path.cwd(), help='directory to put output files')
parser.add_argument('--nevents', type=int, default=1000000, help='number of single-electron events to sim')
parser.add_argument('--geometry', choices=['v14','v15','v16'], default='v16', help='ldmx-det geometry to use')
parser.add_argument('--no-skim', action='store_true', help='do NOT do the skimming')
args = parser.parse_args()

args.out_dir.mkdir(exist_ok = True, parents = True)

def string_counts(n):
    suffix, divisor = '', 1
    if n >= 1000 and n < 1e6:
        suffix, divisor = 'k', 1000
    elif n >= 1e6 and n < 1e9:
        suffix, divisor = 'M', 1000000
    return f'{n // divisor}{suffix}'

from LDMX.Framework import ldmxcfg
p = ldmxcfg.Process('simtrk')
p.run = args.run_number
p.max_events = args.nevents
p.log_performance = True
fileprefix = '_'.join([
            'category', 'inclusivenocals',
            'beam', '8gev',
            'nevents', string_counts(p.max_events),
            'geo', args.geometry,
            'run', f'{p.run:04d}'
        ])
p.histogram_file = str(args.out_dir / (fileprefix+'_histos.root'))
p.output_files = [str(args.out_dir / (fileprefix+'_events.root'))]

from LDMX.SimCore import simulator, generators, sensitive_detectors
sim = simulator.Simulator('sim')
sim.set_detector(f'ldmx-det-{args.geometry}-8gev-no-cals', True)
sim.generators = [
    generators.single_8gev_e_upstream_tagger()
]
sim.description = 'single electron 8gev beam, no calorimeters, no biasing or filtering'
sim.sensitive_detectors = [
    sensitive_detectors.TrackerSD.tagger(),
    sensitive_detectors.TrackerSD.recoil(),
    sensitive_detectors.TrigScintSD.target(),
    sensitive_detectors.TrigScintSD.pad1(),
    sensitive_detectors.TrigScintSD.pad2(),
    sensitive_detectors.TrigScintSD.pad3(),
    sensitive_detectors.ScoringPlaneSD.tracker(),
    sensitive_detectors.ScoringPlaneSD.target(),
    sensitive_detectors.ScoringPlaneSD.ecal()
]

from LDMX.Tracking.full_tracking_sequence import full_tracking_sequence

fts = full_tracking_sequence(detector=f"ldmx-det-{args.geometry}-8gev")

# dropping truth_tracking to avoid extrapolation error messages
# (and we don't need it, we want to see how the nominal setup works)
p.sequence = [
    sim,
    fts.digi_tagger,
    fts.seeder_tagger,
    fts.tracking_tagger,
    fts.greedy_solver_tagger,
    fts.gsf_tagger,
    fts.digi_recoil,
    fts.seeder_recoil,
    fts.tracking_recoil,
    fts.greedy_solver_recoil,
    fts.gsf_recoil,
    ldmxcfg.make_processor("TrackAnalyzer", "TrackAnalyzer", "TrackAnalyzer")
]

if not args.no_skim:
    p.skim_default_is_drop()
    p.skim_consider('TrackAnalyzer')
