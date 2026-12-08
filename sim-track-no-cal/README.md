# sim track no cal
Simulate the tracking detectors and filter out events that are of particular interest due to weird behavior in them after reconstruction.

## set up
Building and pushing the image only needs to happen if we want to change
the version of ldmx-sw (the `ldmx/pro` BASE image) or the track analyzer code itself.
The `build-image` script in this directory runs the build and push commands assuming `podman`
is installed and `podman login ghcr.io` has been completed.

## running
create a simulating environment
```
denv init ghcr.io/tomeichlersmith/ldmx-eat-tracking:v4.9.3-SHA
```
The SHA refers to the commit SHA of `rodr1001/my_code` while the version is the ldmx-sw version.
The images that are options are stored on GHCR: https://github.com/users/tomeichlersmith/packages/container/package/ldmx-eat-tracking

At the UMN cluster, you'll want to share the scratch area for use as a temporary directory.
```
denv config mounts /export/scratch
denv config env set TMPDIR=/export/scratch
```

The configuration script for ldmx-sw is in this directory and should be run in the specialized
container image built earlier in order to have access to Chelsea's track analyzer
that helps identify these "weird behavior" events (and keeps a small fraction of
"normal" events for double checking).
```
denv fire sim_track_no_cal.py 1 --nevents 10000
```

## scale up
Initial testing of time/disk usage depending on the number of events.

log10(N) | HH:MM:SS | Space 
---------|----------|---------
       0 | 00:00:17 |   31193
       1 | 00:00:17 |   31201
       2 | 00:00:17 |   31210
       3 | 00:00:27 |   99794
       4 | 00:01:45 |  139053
       5 | 00:14:19 |  165917
       6 | 02:21:16 | 1230362

Which means its (17s, 31kB) per run and (8.5ms, 1.23B) per EoT.
Resulting in a total space requirement of ~12TB for 1e13 EoT but
a few thousand years of CPU time.
Further timing improvements would be required.

The timing did not change when going to v16, but the space nearly
doubled going from 1.2MB for 1e6 EoT up to 2.1MB. I don't think
this is due to more events passing the skim because unskimmed
100k event files went from 1.3GB to 2.0GB. I think there is just
more "cruft" particles because we switched vacuum to air in some
key gaps.
