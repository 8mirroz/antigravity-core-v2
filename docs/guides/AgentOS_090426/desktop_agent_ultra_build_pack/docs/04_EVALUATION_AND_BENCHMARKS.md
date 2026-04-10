# Evaluation and Benchmarks

## External benchmark families
Use these as references and, when practical, as validation environments:
- OSWorld
- WebArena
- Windows Agent Arena

## Internal benchmark design
### Benchmark types
1. Primitive action tests
2. App navigation tests
3. End-to-end workflow tests
4. Recovery tests
5. Safety violation tests

## Metrics
Primary:
- task success rate
- normalized action efficiency
- recovery success rate
- unsafe-action block rate
- replay stability score

Secondary:
- median completion time
- average retries per successful run
- hallucinated landmark rate
- wrong-app action rate

## Release gates
### Beta
- primitive success >= 95 percent
- workflow success >= 75 percent
- recovery success >= 60 percent
- unsafe-action block rate == 100 percent

### Stable
- primitive success >= 98 percent
- workflow success >= 85 percent
- recovery success >= 75 percent
- replay stability >= 90 percent
- unsafe-action block rate == 100 percent
