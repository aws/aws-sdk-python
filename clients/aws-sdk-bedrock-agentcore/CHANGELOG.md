# Changelog

## v0.16.0

### API Changes
* Deprecates the legacy Amazon Bedrock AgentCore Registry SearchRegistryRecords operation, which reached end of support on 2026-10-30. Use AWS Agent Registry instead.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Dependencies
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.

## v0.15.0

### API Changes
* Adds enableScopeDiscovery to the shared OAuth credential provider configuration. Scope discovery isn't supported for outbound authentication from a harness to a gateway.

### Breaking Changes
* Model members with a modeled default are now typed `T | None` and default to `None`. The client applies the modeled default when it serializes a nested structure and when it deserializes a response, and leaves unset top-level input members out of the request. Code that reads a defaulted member from a model it built must handle `None`.

### Features
* Add the `defaults_mode` config option, set in code, by `AWS_DEFAULTS_MODE`, or by the `defaults_mode` key in the shared AWS config file, and the `connect_timeout` config option. The default `standard` mode sets a 3.1 second connect timeout on the default transport. `legacy` keeps the transport's own default, and `auto` picks a mode from the environment the client runs in.
* Add the `ignore_configured_endpoint_urls` config option, set in code, by `AWS_IGNORE_CONFIGURED_ENDPOINT_URLS`, or by the `ignore_configured_endpoint_urls` key in the shared AWS config file. When it is set, the client ignores endpoint URLs configured in the environment and shared config files.
* Add the `auth_scheme_preference` config option, set in code, by `AWS_AUTH_SCHEME_PREFERENCE`, or by the `auth_scheme_preference` key in the shared AWS config file. The client tries the auth schemes it names first, in order, and ignores names the operation does not support.
* `BedrockAgentCoreClient` now has the `invoke_agent_runtime_command`, `invoke_code_interpreter`, and `invoke_harness` operations, which return an `OutputEventStream` that you read with a `for` loop.
* Codegen sync for [smithy-python c010236...5bbc59d](https://github.com/smithy-lang/smithy-python/compare/c0102363b952a390f7aca8f9201ae1e3ab5ab21c...5bbc59d5f6f31e904bac744dc9af2bf324afec5d): `BedrockAgentCoreClient` and `AsyncBedrockAgentCoreClient` accept config fields as keyword arguments, such as `BedrockAgentCoreClient(region="us-west-2")`, and resolve them when the client first needs its config. `BedrockAgentCoreConfigOverrides` and `AsyncBedrockAgentCoreConfigOverrides` type these arguments.

### Bug fixes
* The `retry_mode` set by `AWS_RETRY_MODE` or the shared AWS config file is now case-insensitive.

### Dependencies
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.

## v0.14.0

### API Changes
* Amazon Bedrock AgentCore payments now supports traditional commerce. Your shopping agent or app can take buyer-approved payments through your own Payment Service Provider, with AgentCore handling credentials, buyer approval, and the audit trail.
* Adds the optional userLocation parameter to InvokeWebSearch. Specify a two-letter ISO 3166-1 alpha-2 country code to refine web search results for that country. InvokeWebSearch also accepts search queries in languages other than English.
* Adds the AWS Billing x402 payment type to ProcessPayment. Agents can purchase x402-enabled AWS Marketplace products and have the charges billed to the AWS account, without a wallet. Requests use the service-managed payment instrument ID aws.agentcorepayments.awsbilling.v1.

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `BedrockAgentCoreClient` and `AsyncBedrockAgentCoreClient` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_bedrock_agentcore.user_agent` and `aws_sdk_bedrock_agentcore.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Add a `paginate_<operation>` method for each paginated operation. It takes the same request as the operation and checks it right away, but sends nothing until iteration starts. Iterating it yields the output of each page, and for operations that name their items, `items()` yields the items of each page instead. Pagination ends at a page with no token or, unless `stop_on_same_token=False`, at a page whose token repeats the one its request sent.
* Errors raised by operations report the service's error code in `response_metadata.error_code`.

### Enhancements
* When running in AWS Lambda, send the invocation's `X-Amzn-Trace-Id` header, which lets services detect and stop runaway recursive workloads.
* Retry errors with a known throttling or transient error code, and errors with a 500, 502, 503 or 504 status code.

### Dependencies
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.

## v0.13.2

### API Changes
* Adds support for continuous insights and automatic dataset generation

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### API Changes
* Adds the dimension name to evaluation results and batch evaluation summaries. For multi-dimensional LLM-as-a-Judge evaluators, each result and summary now identifies which dimension it corresponds to.
* Adds AgentCore Runtime session endpoint support, including sessionEndpointUrl on the InvokeAgentRuntime response
* Adds the Builtin.FailureAnalysis evaluator for batch evaluations. GetBatchEvaluation now returns insightResults that group session failures into insights with root causes and suggested fixes.
* Support SigV4 request signing (cryptographically signed) in the Bedrock AgentCore Harness MCP connector tool.
* AgentCore Memory now supports Long-Term Memory Time-to-Live on Batch APIs.
* Adds the InvokeWebSearch API, which searches the web using the AWS-managed web search and returns ranked results with a text extract from each page. Results can be filtered by domain and by publication time.

### Breaking Changes
* Codegen sync for [smithy-python b8ecead...d185e3b](https://github.com/smithy-lang/smithy-python/compare/b8eceadb0573bd0c757def9a2b26fe7bf938b239...d185e3b5b5ef2e24661a6256be721101631bdcb2): Add the synchronous `BedrockAgentCoreClient` and `BedrockAgentCoreConfig` in `aws_sdk_bedrock_agentcore.client` and `aws_sdk_bedrock_agentcore.config`. The async `AsyncBedrockAgentCoreClient` and `AsyncBedrockAgentCoreConfig` moved to `aws_sdk_bedrock_agentcore.aio.client` and `aws_sdk_bedrock_agentcore.aio.config`; update async imports to the `aio` paths. All four are also exported from `aws_sdk_bedrock_agentcore`. Event stream operations are only available on the async client.
* Operations take the members of their input as keyword arguments, or the whole request as a single positional-only input model or dictionary; the two can't be mixed in one call. `plugins` is keyword-only. Calls that pass the request as `input=` or pass `plugins` positionally must be updated. A request that leaves a required member unset, at any depth, raises a `TypeError` before it is sent.

### Features
* Resolve endpoints from the service's endpoint rules instead of the standard regional endpoint pattern. Add the `use_fips_endpoint` and `use_dualstack_endpoint` configuration options to select FIPS and dual-stack endpoints, also read from the `AWS_USE_FIPS_ENDPOINT` and `AWS_USE_DUALSTACK_ENDPOINT` environment variables and the `use_fips_endpoint` and `use_dualstack_endpoint` profile keys.
* Support the `adaptive` retry mode, set with `retry_mode="adaptive"`, the `AWS_RETRY_MODE` environment variable, or the `retry_mode` profile key. Previously `retry_mode="adaptive"` was rejected, and the environment variable and profile key fell back to `standard` with a warning.
* Nested structures and unions in a request may be written as dictionaries. A dictionary may contain models, but the members of a model must be models. Each structure and union reachable from an operation input has a dictionary form with a `Dict` suffix, declared in `models.pyi`.
* Generate an operation's idempotency token when it is omitted or `None`. It is generated once per call, so every retry sends the same token, and a token passed by the caller is sent unchanged.

### Enhancements
* Include a `py.typed` marker so type checkers use the types of the installed client, and expose the typed model surface, including member documentation, through `models.pyi`.
* Add support for Python 3.15.
* Load models, schemas, and operations lazily on first use.

### Dependencies
* Bump `smithy-core` from `~=0.9.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.12.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.6.0` to `~=0.10.0`.

## v0.12.0

### API Changes
* AgentCore Memory now supports direct ingestion into long-term memory via IngestData API.
* Batch evaluation now supports up to 10 CloudWatch log groups per CloudWatchLogsSource.
* Batch evaluation now supports evaluating specific traces within a session. Each session can specify up to 100 trace IDs to evaluate.
* Adds log group name prefix trace source selection, custom or source log group result destinations, and metrics namespace customization.
* Amazon Bedrock AgentCore Harness now supports lifecycle hooks for invocations and tool calls, with Lambda, SNS, and EventBridge targets. This release also adds apiBase for custom OpenAI-compatible endpoints.

### Enhancements
* Re-generated with smithy-python 0.6.0

### Dependencies
* Bump `smithy-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-aws-core` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-http` from `~=0.5.0` to `~=0.6.0`.

## v0.11.0

### API Changes
* Increase spans count from 1k to 20k
* AgentCore Memory now supports Flexible Namespaces and Non-Conversational Payloads in CreateEvent API
* Add support for the Machine Payments Protocol (MPP) and x402 upto scheme payments protocol in Amazon Bedrock AgentCore Payments. Customers can now pay for MPP-gated resources and also pay services which requires upto scheme in x402

### Enhancements
* Re-generated with smithy-python 0.5.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-http` from `~=0.4.0` to `~=0.5.0`.

## v0.10.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.9.0` to `~=0.10.0`.

## v0.9.0

### API Changes
* Adding online eval arn as input for recommendation API.
* Add support for capacity provider sessions in Amazon Bedrock AgentCore. Customers can now delete an active session running on a runtime instance launched through their capacity provider.

### Dependencies
* Bump `smithy-core` from `~=0.7.0` to `~=0.8.0`.
* Bump `smithy-aws-core` from `~=0.8.0` to `~=0.9.0`.

## v0.8.0

### Features
* Initial client release with support for current Amazon Bedrock AgentCore operations.

### Dependencies
* Bump `smithy-aws-core` from `~=0.7.0` to `~=0.8.0`.
* Bump `smithy-core` from `~=0.6.0` to `~=0.7.0`.
