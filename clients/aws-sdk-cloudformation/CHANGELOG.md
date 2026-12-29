# Changelog

## v0.16.0

### API Changes
* AWS CloudFormation ListStacks now returns AliasName in each StackSummary, so you can identify the alias associated with each stack directly from the list results.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Dependencies
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.

## v0.15.0

### API Changes
* Adds the PutTypePolicy, GetTypePolicy, and DeleteTypePolicy APIs. An AWS Organizations management account can use them to share a private CloudFormation resource type with accounts and organizational units in its organization.

### Features
* Add the `auth_scheme_preference` config option, set in code, by `AWS_AUTH_SCHEME_PREFERENCE`, or by the `auth_scheme_preference` key in the shared AWS config file. The client tries the auth schemes it names first, in order, and ignores names the operation does not support.
* Add the `ignore_configured_endpoint_urls` config option, set in code, by `AWS_IGNORE_CONFIGURED_ENDPOINT_URLS`, or by the `ignore_configured_endpoint_urls` key in the shared AWS config file. When it is set, the client ignores endpoint URLs configured in the environment and shared config files.
* Codegen sync for [smithy-python c010236...5bbc59d](https://github.com/smithy-lang/smithy-python/compare/c0102363b952a390f7aca8f9201ae1e3ab5ab21c...5bbc59d5f6f31e904bac744dc9af2bf324afec5d): `CloudFormationClient` and `AsyncCloudFormationClient` accept config fields as keyword arguments, such as `CloudFormationClient(region="us-west-2")`, and resolve them when the client first needs its config. `CloudFormationConfigOverrides` and `AsyncCloudFormationConfigOverrides` type these arguments.
* Add the `defaults_mode` config option, set in code, by `AWS_DEFAULTS_MODE`, or by the `defaults_mode` key in the shared AWS config file, and the `connect_timeout` config option. The default `standard` mode sets a 3.1 second connect timeout on the default transport. `legacy` keeps the transport's own default, and `auto` picks a mode from the environment the client runs in.

### Bug fixes
* The `retry_mode` set by `AWS_RETRY_MODE` or the shared AWS config file is now case-insensitive.

### Dependencies
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.

## v0.14.0

### API Changes
* Adds parameters to support custom execution roles for service-managed stack sets to CreateStackSet, UpdateStackSet, and DescribeStackSet, enabling the use of Macros, Transforms, and Nested Stacks.
* AWS CloudFormation ListHookResults adds a HookCategory filter. MANAGED for results from Hooks managed by AWS, CUSTOM for all other Hooks. ListTypes adds the AWS MANAGED category to list Hooks managed by Amazon (Type HOOK, Visibility PUBLIC).

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `CloudFormationClient` and `AsyncCloudFormationClient` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_cloudformation.user_agent` and `aws_sdk_cloudformation.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Add a `wait_until_<waiter>` method for each modeled waiter. It polls the waiter's operation until the waiter succeeds and returns the matching output, waiting at most `max_wait_time` seconds. A wait that reaches a failure state raises `WaiterFailureError`, and one that runs out of time raises `WaiterTimeoutError`.
* Errors raised by operations report the service's error code in `response_metadata.error_code`.
* Add a `paginate_<operation>` method for each paginated operation. It takes the same request as the operation and checks it right away, but sends nothing until iteration starts. Iterating it yields the output of each page, and for operations that name their items, `items()` yields the items of each page instead. Pagination ends at a page with no token or, unless `stop_on_same_token=False`, at a page whose token repeats the one its request sent.

### Enhancements
* When running in AWS Lambda, send the invocation's `X-Amzn-Trace-Id` header, which lets services detect and stop runaway recursive workloads.
* Retry errors with a known throttling or transient error code, and errors with a 500, 502, 503 or 504 status code.

### Dependencies
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.

## v0.13.2

### API Changes
* AWS CloudFormation StackSets now provides stage-by-stage progress for deployments that span thousands of accounts and AWS Regions, which enables you to see where each deployment stands while it runs

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### Features
* Initial client release with support for current AWS CloudFormation operations.
