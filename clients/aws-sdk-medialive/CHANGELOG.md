# Changelog

## v0.16.0

### API Changes
* Adds support for switching set IDs for CMAF ingest Outputs and AC4 Encode.
* This release adds the AribDynamicAudioTrack setting to AWS Elemental MediaLive audio descriptions, which updates input audio channel selection and AAC settings dynamically based on the audio mode signaled in ARIB STD-B39 VANC.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Dependencies
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.

## v0.15.0

### Features
* Initial client release with support for current AWS Elemental MediaLive operations.
