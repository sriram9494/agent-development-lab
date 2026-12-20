# Pipeline Troubleshooting Knowledge

## Permission denied

Permission denied errors usually indicate that the pipeline identity cannot
read, write, or execute a required resource. Check the configured service
account, role bindings, file-system permissions, secrets policy, and bucket
or database ACL. Make the smallest permission change possible and verify the
exact resource name, tenant, and environment.

## Connection refused or timeout

Connection refused normally means no process is listening at the destination,
a network policy blocks the connection, or the service name is wrong. Timeout
errors can indicate DNS, routing, firewall, proxy, or downstream latency
issues. Verify DNS, the destination port, network rules, health checks, and
retry behavior.

## Authentication failures

Authentication failures should be separated from authorization failures.
Confirm that credentials exist, are not expired, belong to the expected
tenant, and contain the required audience or scope. Avoid logging raw secrets
or credentials in pipeline output.

## Out of memory

For out-of-memory failures, inspect peak memory, requested memory limits,
input sizes, batch sizes, and data-frame or streaming behavior. Reproduce
with a smaller input before changing infrastructure. Consider bounded
batching or streaming if memory grows with input size.
