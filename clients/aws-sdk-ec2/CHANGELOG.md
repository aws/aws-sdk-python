# Changelog

## v0.14.0

### API Changes
* Amazon EBS now supports multi-AZ volumes that synchronously replicate writes across two AZs, with RPO 0 and sub-10-second failover. New Adaptive Volumes (gp3a, io2a) charge only for data stored, not provisioned size, so you can size for growth. Adds TRIM support for all volume types.
* This release adds documentation for the T9g instance family to the EC2 ModifyDefaultCreditSpecification and GetDefaultCreditSpecification APIs, adds the disable-complete state for IPAM routing policy registrations, and adds Network Firewall automated Internet firewall API changes.
* This release adds APIs to support Virtual Edge Network and Transit Gateway SSE connect attachment integration

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `EC2Client` and `AsyncEC2Client` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_ec2.user_agent` and `aws_sdk_ec2.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Errors raised by operations report the service's error code in `response_metadata.error_code`.
* Add a `wait_until_<waiter>` method for each modeled waiter. It polls the waiter's operation until the waiter succeeds and returns the matching output, waiting at most `max_wait_time` seconds. A wait that reaches a failure state raises `WaiterFailureError`, and one that runs out of time raises `WaiterTimeoutError`.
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
* Adds multipath resilience for inter-Region VPC peering connections and Transit Gateway peering attachments. Adds support for quantum-resistant key exchanges to Site-to-Site VPN. Allows querying multiple instance types in a single DescribeCapacityBlockOfferings request.
* Adds a new Transit Gateway Attachment type called Network Function. Launches associated KMS Keys for EBS Snapshots - associated KMS keys enable customers to share and copy snapshots encrypted with AWS Managed Keys across AWS accounts.

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### Features
* Initial client release with support for current Amazon Elastic Compute Cloud operations.
