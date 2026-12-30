# PISA geographic buffer units — compatibility investigation

2026-12-27 UTC, Humanity Loop applied-operations-research discovery. **SOURCE REVIEW / GEODESIC REPRODUCTION COMPLETE; exact geometry implementation and upstream delivery HOLD.** This is not a verified correction or public-benefit outcome, not a new G2 case or Scout cell completion.

- [Open issue #115](https://github.com/Analytics-for-a-Better-World/Public-Infrastructure-Service-Access/issues/115) (opened 2025-10-20, unassigned, no comments at review); [existing public project](https://analyticsbetterworld.org/research) is infrastructure-service accessibility planning, not clinical or siting advice.
- Pinned main [0560c32a06f95f6098c510f548a03551ae146cdd](https://github.com/Analytics-for-a-Better-World/Public-Infrastructure-Service-Access/commit/0560c32a06f95f6098c510f548a03551ae146cdd), MIT. Existing open PRs #124–126 concern Netherlands data/optimization heuristics, no overlapping buffer patch identified. The issue's [alternative branch](https://github.com/Analytics-for-a-Better-World/Public-Infrastructure-Service-Access/blob/catalina/add_osm_isopolygon_calculator_alternative/pisa_abw/isopolygons.py) already implements a different single-radius metre formulation; don't duplicate it.
- Exact public source [pisa/isopolygons.py](https://github.com/Analytics-for-a-Better-World/Public-Infrastructure-Service-Access/blob/0560c32a06f95f6098c510f548a03551ae146cdd/pisa/isopolygons.py), [tests/test_isopolygons_osm.py](https://github.com/Analytics-for-a-Better-World/Public-Infrastructure-Service-Access/blob/0560c32a06f95f6098c510f548a03551ae146cdd/tests/test_isopolygons_osm.py). Current original buffer operates in CRS-native units with 0.001/0.0005 defaults and explicit degree inputs in EPSG:4326 Oakland fixtures; geometry test asserts different included/excluded results. See exact lines 252–253, 367–376, tests 19–24 and 140–168.

## Reproducible compatibility note prepared for maintainers

I reviewed the current implementation at `0560c32a06f95f6098c510f548a03551ae146cdd` and the alternative linked above. There is a backward-compatibility concern with option 1: the original constructor defaults (`node_buffer=0.001`, `edge_buffer=0.0005`) and existing EPSG:4326 fixture use degree-sized numbers. Simply projecting to a metre CRS and passing those unchanged would turn those distances into millimetres.

Using WGS84 geodesic distances (pyproj 3.7.1), an east–west longitude difference of 0.001° is about 111.32 m at the equator, 88.11 m at the Oakland test latitude (37.7687576°), and 55.80 m at 60° latitude. The Oakland test’s 0.00005° is approximately 4.41 m east–west versus 5.55 m north–south. These are geodesic distance checks, not a geometry execution or a validated service-access outcome.

The linked `OsmIsopolygonCalculatorAlternative` already offers a useful distinct metre-based approach via `ox.utils_geo.buffer_geometry`, but it uses one radius on a union of the skeleton rather than retaining the original separate node and edge radii, so I would avoid treating it as an equivalent drop-in replacement.

If keeping the existing method, I’d suggest an explicit opt-in metre-valued buffer mode (or a versioned unit migration) with both node and edge geometries projected into the same appropriate metre CRS, then the resulting polygon transformed back to the original CRS. A useful regression would check that legacy explicit-degree fixture behavior stays unchanged, while equal metre buffers at two latitudes have the intended physical radius. I wasn’t able to execute the GeoPandas/OSMnx suite here, so this is a source-based compatibility finding, not a tested patch.

Ryan Lester  
Founder, Humanity Loop  
https://humanity-loop.vercel.app/  
Prepared with AI assistance.

## Status and next executable step

Native pyproj 3.7.1 WGS84 geodesic check reproduced the physical differences above using no real beneficiary data; the local runtimes lacked GeoPandas/Shapely/OSMnx/pytest, so no full geometry code/test run or new patch was made. Attempted one authorized routine issue reply to the existing #115; GitHub returned HTTP 403 Resource not accessible by integration. **Not sent.** No retry via another identity or access workaround. Preserve for future authorized maintainer review only; revisit on maintainer request or actual supported dependency/test availability. Do not assume the project accepts the proposed API or calculate new service-access outcomes.
