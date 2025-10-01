# MinIO WARP XFS WAF Benchmark Results

This repository contains Write Amplification Factor (WAF) measurements from
MinIO WARP workloads running on XFS filesystems with different block sizes.

## Benchmark Configuration

The benchmark compares two XFS filesystem configurations:
- **XFS 4 KiB block size** - Standard block size
- **XFS 16 KiB block size** - Larger block size optimized for object storage

## Test Scenarios

### 1. Random Object Sizes
The first dataset (`xfs_4KB_randobj` vs `xfs_16KB_randobj`) measures WAF with
**random object sizes**, simulating real-world object storage patterns where
objects vary in size.

### 2. Fixed 1 MiB Object Size
The second dataset (`xfs_4KB_1MBobj` vs `128-bs16K-obj1M`) uses a **fixed 1 MiB
object size**, providing a controlled benchmark to measure performance with
uniform object sizes.

## Measurement Methodology

- **WAF measured every minute** over the duration of the workload
- WAF values closer to 1.0 indicate less write amplification (better performance)
- WAF values significantly above 1.0 indicate write amplification issues

## Results Summary

### Random Object Sizes
- **WAF benefit of XFS 16 KiB: 34.53%**
- XFS with 4 KiB blocks shows progressive WAF degradation (from ~1.01 to ~3.17)
- XFS with 16 KiB blocks maintains excellent WAF stability (stays near ~1.0, peaking at ~2.08)

### Fixed 1 MiB Objects
- **WAF benefit of XFS 16 KiB: 39.50%**
- XFS with 4 KiB blocks shows severe WAF degradation (from ~1.02 to ~4.96)
- XFS with 16 KiB blocks shows better control (from ~0.99 to ~2.81)

## Key Findings

The 16 KiB block size XFS configuration delivers **significant WAF improvements**:
- 34-40% reduction in write amplification
- More stable WAF over time
- Better suited for object storage workloads

This suggests that larger filesystem block sizes are better aligned with object
storage access patterns, reducing the amount of data that needs to be rewritten
during updates.

## Visualization

Run `python3 plot_waf.py` to generate visualization graphs showing the WAF
trends over time for both test scenarios.

### Random Object Sizes

![WAF Comparison - Random Objects](waf_random_objects.png)

### Fixed 1 MiB Object Size

![WAF Comparison - Fixed 1 MiB](waf_fixed_1mb.png)

### Combined View

![WAF Comparison - Both Scenarios](waf_comparison.png)
