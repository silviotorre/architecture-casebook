# AC-005 · Copernicus feasibility

[Case](../AC-005.md) · [Protocol](protocol.md) · Product metadata review, December 23, 2026

## Naples has two relevant boundaries

Use the Metropolitan City of Naples as the proposed jurisdiction. Select the 2021 vintage from the [Istat boundary inventory](https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/) after confirming the [administrative schema](https://www.istat.it/wp-content/uploads/2024/04/Descrizione-dati-Confini-unita-amministrative-fini-statistici.pdf). Preserve the source polygon, date, archive identity and extraction predicate. Verify the islands and coastal cells explicitly.

[Eurostat's Italian metadata](https://ec.europa.eu/eurostat/cache/metadata/Annexes/urb_esms_it_an_3.pdf) describes the Naples functional urban area (FUA) crossing three provinces. That historical observation motivates a current geometry check. Compute the intersection and both directional differences in square meters. Report uncovered jurisdiction separately. Never silently shrink the jurisdiction to the FUA.

The [2021 Urban Atlas release notice](https://dataspace.copernicus.eu/news/2026-6-3-urban-atlas-2021-product-update-now-available) documents realignment of the 2018 status layer to revised boundaries. Use 2021 as the common land reference. For E02 seek both 2018 editions and compare their footprints before class changes. If the original is unavailable, exercise the change on synthetic geometries and label it accordingly.

## Source register

| Proposed input | Product evidence | Use and admission requirement |
| --- | --- | --- |
| Urban Atlas 2021 | [CDSE CLMS inventory](https://documentation.dataspace.copernicus.eu/Data/CopernicusServices/CLMS.html), collection `clms_ua_land-cover-land-use_europe_V025ha_3yearly_v1` | Vector land use. Resolve actual FUA item, class dictionary, edition and missing coverage. Minimum mapping unit is different from raster pixel size |
| Tree Cover Density 2021 | Same inventory, `clms_vlcc_tree-cover-density_europe_10m_yearly_v1` | Retrieve 10 m tiles, quality flags and valid range. Compute canopy fraction over valid land only |
| [Imperviousness Density 2021](https://land.copernicus.eu/en/products/high-resolution-layer-imperviousness/imperviousness-density-2021) | 10 m DOI `10.2909/34ef6334-d432-4041-a3da-67e156d6501d` | Use CLMS product download if CDSE listing cannot be resolved. Decode special values before area weighting |
| [ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land?tab=overview) | `reanalysis-era5-land`, DOI `10.24381/cds.e2161bac`, 0.1° distribution | Regional historical context. Request hourly 2 m temperature, summer 1991–2020. Check UTC day boundaries, completeness and coastal land mask |
| [C3S temperature statistics](https://cds.climate.copernicus.eu/datasets/sis-temperature-statistics?tab=overview) | `sis-temperature-statistics`, DOI `10.24381/cds.8be2c014`, 0.1°, NetCDF, 1986–2085 | Legacy benchmark only. Target summer daily maximum temperature statistics. Verify the exact statistic, scenario selector, ensemble spread and time bounds in the file before use |
| [Legacy UrbClim product](https://cds.climate.copernicus.eu/datasets/sis-urban-climate-cities?tab=overview) | `sis-urban-climate-cities`, 2008–2017, deprecated | E03 deprecation example only. No Naples availability or replacement equivalence assumed |

**Lifecycle gate.** The [CDS catalog](https://cds.climate.copernicus.eu/api/catalogue/v1/collections/sis-temperature-statistics) reports availability. The [provider notice dated January 29, 2025](https://cds.climate.copernicus.eu/api/catalogue/v1/collections/sis-temperature-statistics/messages) on the [download page](https://cds.climate.copernicus.eu/datasets/sis-temperature-statistics?tab=download) ends support and supplies the material as is. Pin any acquired legacy benchmark with its notice. For primary projections require an actively supported product and a documented comparison of variables, spatial support, windows, scenarios, bias adjustment and ensemble semantics. No equivalent successor has been established. Synthetic tests remain independent.

The C3S series uses smoothed 30-year statistics. Treat 2030, 2050 and 2080 as candidate labels, never single-year forecasts. Derive anomalies against a matching historical window in the same model product where supported. Keep reanalysis as an independent comparison. Do not mix different statistics or subtract a raw hourly value from a climatology. Ensemble means and standard deviations cannot reconstruct individual members or a probability distribution.

## Acquisition trial to run before real-data claims

1. **Discover.** Resolve collection IDs against the [CDSE STAC service](https://documentation.dataspace.copernicus.eu/APIs/STAC.html). Query the exploratory box `[14.10, 40.80, 14.40, 40.95]` in longitude/latitude order. Inspect provider reference-year metadata and all pages. This box tests access only. Repeat using the complete jurisdiction, including islands.
2. **Acquire.** Retrieve one sample per product before expanding. Export the exact request from each [CDS dataset form](https://cds.climate.copernicus.eu/how-to-api). Check account access and applicable terms. Record request time, redacted parameters, provider IDs, bytes, digest, version, terms and attribution. Exclude signed URLs and tokens.
3. **Validate.** Open samples, inspect units, coordinate order, calendar, grid transform, flags and physical range. For each required layer compute valid land area divided by eligible land area per unit. A zero denominator is ineligible. Require full valid coverage in the strict control. Flag gaps for review and suppress the full-jurisdiction result if any required unit is missing. Report area excluded and reasons.
4. **Align.** Use EPSG:3035 for area operations. Pin origin, boundary clipping and tie rules. Intersect polygons by area, aggregate fractions by valid area and preserve categories as class shares. Keep climate cells at their native support with explicit overlap weights. Finer grids provide land detail only. No street-level temperature inference.
5. **Preserve.** Store immutable receipts, source bytes or permitted extracts, masks, transformation versions and a separate restoration log. Apply [CLMS attribution instructions](https://land.copernicus.eu/en/faq/data-use-terms-and-conditions/how-do-i-cite-clms-data) by output type. CDS pages list CC-BY. Capture actual license text and required credits for each release before redistribution. Distribute synthetic fixtures by default.

## Evidence status

Catalog documentation reviewed. The sample STAC request was inaccessible from the review environment. No item list, sample bytes, complete footprint, quota, account entitlement or redistribution review was verified. The Istat inventory page could be located but not opened here. The schema alone does not establish a particular polygon. Neither access failure establishes absent coverage. Block real-data claims until the trial produces receipts. A synthetic run can proceed independently.
