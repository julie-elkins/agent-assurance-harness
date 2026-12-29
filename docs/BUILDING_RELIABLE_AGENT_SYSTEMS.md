# Building Reliable Agent Systems & Infrastructure

This is the hands-on infrastructure path for the Agent Assurance Harness. It connects
evaluation evidence to the AWS services that authenticate, evaluate, persist, and expose
that evidence.

The first deployment is intentionally synthetic. It uses real AWS infrastructure but does
not call a model or accept prompts, tool arguments, provider output, credentials, private
paths, or certification content.

## What you will practise

1. **Read the boundary** — identify the caller, API, Lambda evaluator, DynamoDB audit
   record, and CloudWatch execution record.
2. **Validate locally** — run the repository tests, boundary checks, SAM validation, build,
   and synthetic smoke test before touching AWS.
3. **Review a change set** — inspect CloudFormation's proposed resource changes before
   accepting the deployment.
4. **Authenticate a request** — use temporary AWS credentials and SigV4, AWS's request
   signing method, to call the IAM-protected API.
5. **Inspect the evidence** — verify that the service records only identifiers, statuses,
   digests, timestamps, and bounded usage metadata.
6. **Exercise failure paths** — test stale revisions, incomplete evidence, rejected
   callers, and unavailable records.
7. **Rehearse rollback** — return to a known-good template and rerun the synthetic smoke
   test.

## Architecture

```text
local synthetic harness
        |
        | signed metadata-only request
        v
API Gateway (IAM authentication)
        |
        v
Lambda evaluator
        |
        +--> DynamoDB audit record
        |
        +--> CloudWatch execution log
```

The **control plane** is the decision service that checks whether evidence is still valid.
It is separate from the **runtime plane**, which would execute an agent, call tools, or
reach a model. This project deploys the control plane only.

## Required boundaries

- Use the personal non-production account and the approved `us-east-2` region.
- Keep the first learning deployment under the agreed $10 total budget.
- Do not add Bedrock, another model provider, provider credentials, EC2, GPUs, EKS, a NAT
  Gateway, or an unauthenticated public route.
- Do not send prompts, tool arguments, model output, private paths, or certification
  content to AWS.
- Treat a successful deployment as infrastructure evidence, not proof of live agent safety
  or model quality.

## Local gate

Run these checks from the repository root before deployment:

```bash
git status --short --branch
uv sync --locked --extra dev
uv run python tools/check_repository_boundaries.py
uv run python tools/audit_dependencies.py
uv run pytest
sam validate --lint --template-file template.yaml
sam build --template-file template.yaml --build-dir /tmp/agent-assurance-sam-build
uv run python tools/hosted_control_plane_smoke_test.py
```

The smoke test is local and synthetic. It proves the evaluator contract and metadata
boundary; it does not prove AWS availability, IAM signing, or DynamoDB behavior.

## First deployment

Verify the active identity before creating resources:

```bash
aws sts get-caller-identity
aws configure list
```

The returned account must match the approved personal learning account. Deploy with the
review prompt enabled so the generated change set can be inspected:

```bash
sam deploy \
  --template-file /tmp/agent-assurance-sam-build/template.yaml \
  --stack-name building-reliable-agent-systems \
  --region us-east-2 \
  --capabilities CAPABILITY_IAM \
  --resolve-s3
```

The stack creates an IAM-authenticated API Gateway REST API, a Lambda evaluator, and an
encrypted DynamoDB audit table with point-in-time recovery and TTL. The Lambda role is
limited to the audit operations required by the handler.

## Live synthetic checks

After deployment, use the stack output for the API endpoint and run the existing signed
client with the checked-in synthetic manifest:

```bash
uv run python tools/hosted_control_plane_client.py \
  --endpoint <stack-api-endpoint> \
  --profile <approved-aws-profile> \
  --region us-east-2 \
  --manifest examples/run-manifest/manifest.json \
  --current-revisions examples/run-manifest/current-revisions.json \
  --provider all \
  --fail-on-non-reauthorized
```

Then verify each of these outcomes:

- the current synthetic revisions return `reauthorized`;
- a changed revision returns `reauthorization_required`;
- an unsigned request is rejected by API Gateway;
- the audit record contains metadata only;
- the DynamoDB TTL and encryption settings exist in AWS; and
- the Lambda execution record contains no raw request or response content.

## Rollback and teardown

Rollback means deploying a previous known-good template and rerunning the synthetic
checks. Deleting the stack is not a rollback operation. The audit table is retained by the
template so that an accidental stack deletion does not silently erase the audit boundary;
its retention and deletion require an explicit owner decision.

## What this proves

It proves that a small, authenticated AWS control plane can evaluate and retain bounded
synthetic evidence with explicit persistence and permission settings.

It does not prove that an agent is safe, that a model is accurate, that a live provider
will behave consistently, or that the service is ready for private or production data.
