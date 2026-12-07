# Changelog

## v0.14.0

### API Changes
* This release adds support for KVSHQ API in the AWS European Sovereign Cloud. Requests for key value stores in the aws-eusc partition are now routed to account-based endpoints under cloudfront-kvs.global.api.amazonwebservices.eu.

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `CloudFrontKeyValueStoreClient` and `AsyncCloudFrontKeyValueStoreClient` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_cloudfront_keyvaluestore.user_agent` and `aws_sdk_cloudfront_keyvaluestore.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Add a `paginate_<operation>` method for each paginated operation. It takes the same request as the operation and checks it right away, but sends nothing until iteration starts. Iterating it yields the output of each page, and for operations that name their items, `items()` yields the items of each page instead. Pagination ends at a page with no token or, unless `stop_on_same_token=False`, at a page whose token repeats the one its request sent.
* Errors raised by operations report the service's error code in `response_metadata.error_code`.

### Enhancements
* When running in AWS Lambda, send the invocation's `X-Amzn-Trace-Id` header, which lets services detect and stop runaway recursive workloads.
* Retry errors with a known throttling or transient error code, and errors with a 500, 502, 503 or 504 status code.

### Dependencies
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### Features
* Initial client release with support for current Amazon CloudFront KeyValueStore operations.
