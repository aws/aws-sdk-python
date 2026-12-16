# Changelog

## v0.15.0

### Features
* Initial client release with support for current Amazon Route 53 operations.

### Enhancements
* Strip the resource-type prefix from Route 53 IDs in requests, so an ID such as `/hostedzone/Z123` from one response can be passed to the next request.
