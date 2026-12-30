import argparse
parser = argparse.ArgumentParser()
parser.add_argument('input_file', nargs='+',help='input ROOT files to study')
args = parser.parse_args()

from LDMX.Framework import ldmxcfg
p = ldmxcfg.Process('z0skim')
p.sequence = [ ldmxcfg.processor_from_file('Zone0Skim.cxx', needs=["SimCore_Event", "Tracking_Event"]) ]
p.input_files = args.input_file
p.output_files = ['zone0_events.root']
p.skim_default_is_drop()
p.skim_consider('Zone0Skim')
