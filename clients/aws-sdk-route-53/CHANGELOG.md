# Changelog

## v0.16.0

### API Changes
* Amazon Route 53 now supports the South America (Chile) Region (sa-west-1) for latency records, geoproximity records, and private DNS for Amazon VPCs in that region.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Dependencies
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.

## v0.15.0

### Features
* Initial client release with support for current Amazon Route 53 operations.

### Enhancements
* Strip the resource-type prefix from Route 53 IDs in requests, so an ID such as `/hostedzone/Z123` from one response can be passed to the next request.
